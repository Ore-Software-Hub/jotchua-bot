from datetime import datetime

from discord import Interaction, Member, app_commands
from discord.ext.commands import Bot, Cog

from src.methods import embed_msg, split_lines


class InformationCommands(Cog, name="Informações"):
    """Consultas sobre o bot, o servidor e seus membros."""

    def __init__(self, client: Bot):
        self.client = client  # sets the client variable so we can use it in cogs

    @app_commands.command()
    async def ping(self, interaction: Interaction):
        await interaction.response.send_message(
            f"Pong! In {round(self.client.latency * 1000)}ms"
        )

    @app_commands.command()
    @app_commands.guild_only()
    async def membros(self, interaction: Interaction):
        """Exibe uma listagem dos membros deste servidor."""

        await interaction.response.defer(thinking=True)
        guild = interaction.guild
        footer = f"Perguntado por {interaction.user.name}"
        pages = split_lines([str(member) for member in guild.members], 4096) or [""]
        for index, page in enumerate(pages):
            embed = embed_msg(
                icon_header=guild.icon,
                title_header=guild.name,
                title_content="Membros deste servidor: ",
                desc_content=f"\n{page}" if len(page) < 4096 else page,
                footer=footer,
            )
            if index == 0:
                await interaction.edit_original_response(embed=embed)
            else:
                await interaction.followup.send(embed=embed)

    @app_commands.command()
    @app_commands.guild_only()
    async def info(self, interaction: Interaction, user: Member = None):
        """Exibe informações sobre você ou sobre um usuário especificado

        uso: info <nada | apelido>

        Argumentos:
            - nada: Exibe informações sobre o seu usuário
            - apelido: Exibe informações sobre o usuário com aquele apelido
        """

        if user is None:
            user = interaction.user

        title_header = f"Informações sobre {user.name}"
        title_content = user.nick
        avatar = user.display_avatar.url
        if user.joined_at is None:
            desc = "Não foi possível determinar quando entrou no servidor."
        else:
            diff = datetime.now(user.joined_at.tzinfo) - user.joined_at
            desc = f"Entrou no servidor há {diff.days} dias!"
        footer = f"Perguntado por {interaction.user.name}"
        await interaction.response.send_message(
            embed=embed_msg(
                title_header=title_header,
                title_content=title_content,
                desc_content=desc,
                img_content=avatar,
                footer=footer,
            )
        )


async def setup(bot: Bot):
    await bot.add_cog(InformationCommands(bot))
