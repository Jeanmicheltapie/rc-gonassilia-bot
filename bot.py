
async def rappeler_non_votants(channel, guild, date_du_jour, client):
    sondage = None

    # Recherche du dernier sondage publié par Tapi
    async for message in channel.history(limit=100):
        if (
            message.author.id == client.user.id
            and message.poll is not None
        ):
            sondage = message
            break

    if sondage is None:
        await channel.send(
            "⚠️ Tapi n'a retrouvé aucun sondage."
        )
        print("Aucun sondage retrouvé.")
        return

    print(f"Dernier sondage retrouvé : {sondage.poll.question}")

    votants_ids = set()

    for reponse in sondage.poll.answers:
        async for votant in reponse.voters():
            votants_ids.add(votant.id)

    non_votants = []

    async for membre in guild.fetch_members(limit=None):
        if not membre.bot and membre.id not in votants_ids:
            non_votants.append(membre)

    if not non_votants:
        await channel.send(
            "👏 Tout le monde a voté ! "
            "La direction vous remercie pour votre sérieux. 😂"
        )
        print("Tout le monde a voté.")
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

    await channel.send(
        message,
        allowed_mentions=discord.AllowedMentions(
            users=non_votants,
            everyone=False,
            roles=False
        )
    )

    print(f"Rappel envoyé à {len(non_votants)} non-votant(s).")
