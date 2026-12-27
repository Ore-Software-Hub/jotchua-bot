import asyncio

from discord import Interaction, app_commands
from discord.ext.commands import Bot, Cog

from src.methods import embed_msg, split_lines


class RankingCommands(Cog, name="Ranking"):
    """Classificação dos membros pela participação e pelo XP."""

    def __init__(self, client: Bot):
        self.client = client  # sets the client variable so we can use it in cogs

    @app_commands.command()
    @app_commands.guild_only()
    async def rank(self, interaction: Interaction):
        """Exibe a lista de usuários no servidor e a pontuação de cada um."""

        await interaction.response.defer(thinking=True)
        users = await asyncio.to_thread(
            self.client.database.ranked_users, interaction.guild.id
        )

        title_header = interaction.guild.name
        icon_header = interaction.guild.icon
        title_content = ":crown: Placar de Líderes :crown:"
        desc_content = "Estes são os usuários que mais contribuíram para o servidor."
        footer = f"Perguntado por {interaction.user.name}"

        medals = (":first_place:", ":second_place:", ":third_place:")
        lines = [desc_content]
        for pos, user in enumerate(users):
            prefix = f"{medals[pos]} " if pos < len(medals) else ""
            lines.append(
                f"{prefix}{user['username']} - {user['xp']} pontos - lvl {user['level']}"
            )
        for index, page in enumerate(split_lines(lines, 4096)):
            embed = embed_msg(
                icon_header=icon_header,
                title_header=title_header,
                title_content=title_content,
                desc_content=page,
                footer=footer,
            )
            if index == 0:
                await interaction.edit_original_response(embed=embed)
            else:
                await interaction.followup.send(embed=embed)


async def setup(bot: Bot):
    await bot.add_cog(RankingCommands(bot))
