
import os
import asyncio
import discord
from datetime import timedelta, datetime
from zoneinfo import ZoneInfo

TOKEN = os.environ["DISCORD_TOKEN"]
CHANNEL_ID = int(os.environ["CHANNEL_ID"])


async def publier_sondage(channel, date_du_jour):
    print("ETAPE 1 : Publication du sondage")

    poll = discord.Poll(
        question=f"Qui joue ce soir ? – {date_du_jour}",
        duration=timedelta(hours=24),
        multiple=False
    )

    poll.add_answer(text="Présent", emoji="⚽")
    poll.add_answer(text="Absent", emoji="❌")
    poll.add_answer(
        text="Je vais arriver plus tard",
        emoji="🕒"
    )

    await channel.send(poll=poll)
    print("SONDAGE PUBLIE AVEC SUCCES")


async def rappeler_non_votants(channel, guild, date_du_jour, client):
    print("ETAPE 1 : Recherche du dernier sondage")

    sondage = None

    async for message in channel.history(limit=100):
        if (
            message.author.id == client.user.id
            and message.poll is not None
        ):
            sondage = message
            break

    if sondage is None:
        print("ERREUR : Aucun sondage trouve")
        await channel.send("⚠️ Tapi n'a retrouvé aucun sondage.")
        return

    print("ETAPE 2 : Sondage trouve :", sondage.poll.question)

    votants_ids = set()

    print("ETAPE 3 : Lecture des votes")

    for reponse in sondage.poll.answers:
        async for votant in reponse.voters():
            votants_ids.add(votant.id)

    print("Nombre de votants :", len(votants_ids))

    print("ETAPE 4 : Recuperation des membres")

    non_votants = []

    async for membre in guild.fetch_members(limit=None):
        if not membre.bot and membre.id not in votants_ids:
            non_votants.append(membre)

    print("Nombre de non-votants :", len(non_votants))

    if not non_votants:
        await channel.send(
            "👏 Tout le monde a voté ! "
            "La direction vous remercie pour votre sérieux. 😂"
        )
        print("Tout le monde a vote.")
        return

    mentions = "\n".join(
        membre.mention for membre in non_votants
    )

    message = (
        "🚨 **AVIS DE LA DIRECTION – RC GONASSILIA** 🚨\n\n"
        "Alors les artistes, on fait les morts ? 👀\n\n"
        "Vous n'avez toujours pas répondu au sondage !\n\n"
        f"{mentions}\n\n"
        "⚠️ Petit rappel du règlement intérieur : "
        "**celui qui ne vote pas paie le restaurant à toute l'équipe !** 🍕🍔\n\n"
        "Je répète : pas de vote, pas de dessert gratuit pour vous ! 😂\n\n"
        "Allez, on se bouge et on vote !\n\n"
        "*Votre président.*"
    )

    print("ETAPE 5 : Envoi du rappel")

    await channel.send(
        message,
        allowed_mentions=discord.AllowedMentions(
            users=non_votants,
            everyone=False,
            roles=False
        )
    )

    print("RAPPEL ENVOYE AVEC SUCCES")


async def main():
    maintenant = datetime.now(ZoneInfo("Europe/Paris"))
    date_du_jour = maintenant.strftime("%d/%m/%Y")
    evenement = os.getenv("GITHUB_EVENT_NAME", "")

    print("DEMARRAGE DE TAPI")
    print("Date :", date_du_jour)
    print("Heure :", maintenant.strftime("%H:%M"))
    print("Evenement :", evenement)

    intents = discord.Intents.none()
    intents.guilds = True
    intents.members = True

    client = discord.Client(intents=intents)

    @client.event
    async def on_ready():
        print("ETAPE : Connexion Discord réussie")

        try:
            channel = await client.fetch_channel(CHANNEL_ID)
            guild = channel.guild

            print("Canal trouve :", channel.name)

            if evenement == "workflow_dispatch":
                print("MODE MANUEL : Rappel")
                await rappeler_non_votants(
                    channel, guild, date_du_jour, client
                )

            elif maintenant.hour == 0:
                await publier_sondage(channel, date_du_jour)

            elif maintenant.hour == 16:
                await rappeler_non_votants(
                    channel, guild, date_du_jour, client
                )

            else:
                print("Execution ignoree : horaire non prevu")

        except Exception as error:
            print("ERREUR :", repr(error))
            raise

        finally:
            await client.close()

    await client.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
