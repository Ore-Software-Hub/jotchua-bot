import random
from datetime import datetime

from discord import Interaction, Member, app_commands
from discord.ext.commands import Bot, Cog

from src.methods import embed_msg
from src.services.images import ImageService


class SocialCommands(Cog, name="Social"):
    """Interações entre membros do servidor."""

    def __init__(self, client: Bot):
        self.client = client  # sets the client variable so we can use it in cogs
        self.images: ImageService = client.image_service

    @app_commands.command()
    @app_commands.guild_only()
    async def abracar(self, interaction: Interaction, user: Member = None):
        """Você abraça o usuário. Que Fofo <3."""

        if not user:
            response = "Ei!!!! :angry: \nNão dá pra abraçar fanstasma :ghost: ! Você precisa informar o usuário.\n\n `ex: abracar fulano`"
            await interaction.response.send_message(response)
            return

        await interaction.response.defer(thinking=True)

        _guild = interaction.guild
        title_header = _guild.name
        icon_header = _guild.icon
        frases = [
            "acaba de dar um abraço em",
            "fez cosplay de urso e deu um abraço apertado em",
            "não se aguentou e teve que abraçar",
        ]

        title_content = "Temporada de Abraços!"

        desc_content = f"<@{interaction.user.id}> {random.choice(frases)} <@{user.id}>"
        footer = f"Abraçou em {datetime.now().strftime('%d-%m-%Y')}"

        img_url = await self.images.get_image("https://api.waifu.pics/sfw/hug")

        embed = embed_msg(
            icon_header=icon_header,
            title_header=title_header,
            title_content=title_content,
            desc_content=desc_content,
            footer=footer,
            img_content=img_url,
        )

        await interaction.edit_original_response(embed=embed)

    @app_commands.command()
    @app_commands.guild_only()
    async def tapa(self, interaction: Interaction, user: Member = None):
        """Você dá um tapa no usuário. Chama pra porrada."""

        if not user:
            response = "Ei!!!! :angry: \nPra quê bater no fantasma :ghost:, cara!? Você precisa informar o usuário.\n\n `ex: tapa fulano`"
            await interaction.response.send_message(response)
            return

        await interaction.response.defer(thinking=True)

        _guild = interaction.guild
        title_header = _guild.name
        icon_header = _guild.icon
        frases = [
            "estapeou com vontade",
            "tirou as luvas e bateu com elas na cara de",
            "tomou distância e sentou o tapão em",
        ]

        title_content = "CAI NA PORRADA!"

        desc_content = f"<@{interaction.user.id}> {random.choice(frases)} <@{user.id}>"
        footer = f"Porrada em {datetime.now().strftime('%d-%m-%Y')}"

        img_url = await self.images.get_image("https://ivoid.web.id/api/slap")

        embed = embed_msg(
            icon_header=icon_header,
            title_header=title_header,
            title_content=title_content,
            desc_content=desc_content,
            footer=footer,
            img_content=img_url,
        )

        await interaction.edit_original_response(embed=embed)


async def setup(bot: Bot):
    await bot.add_cog(SocialCommands(bot))
