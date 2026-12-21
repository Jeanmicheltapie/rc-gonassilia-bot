
import os
import asyncio
import discord
from datetime import timedelta, datetime
from zoneinfo import ZoneInfo

TOKEN = os.environ["DISCORD_TOKEN"]
CHANNEL_ID = int(os.environ["CHANNEL_ID"])


async def main():
    now = datetime.now(ZoneInfo("Europe/Paris"))
    event = os.getenv("GITHUB_EVENT_NAME", "")

    client = discord.Client(intents=discord.Intents.none())

    @client.event
    async def on_ready():
        try:
            channel = await client.fetch_channel(CHANNEL_ID)

            date_du_jour = now.strftime("%d/%m/%Y")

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
            print("Sondage publié avec succès !")

        except Exception as error:
            print("ERREUR :", repr(error))
            raise

        finally:
            await client.close()

    await client.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())


