import random
import re
from datetime import datetime

from discord import Interaction, Member, app_commands
from discord.ext.commands import Bot, Cog

from src.methods import embed_msg, split_lines


class BasicComands(Cog, name="Comandos Básicos"):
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

    @app_commands.command()
    async def decida(self, interaction: Interaction, choices: str):
        """Pede ao cão para decidir entre várias opções

        uso: decida <arg1> ou <arg2> ou ... ou <argN>

        Argumentos:
            - args: as opções a qual o Jotchua deve escolher
        """

        choices_list = [
            " ".join(choice.split()) for choice in re.split(r"(?<!\S)ou(?!\S)", choices)
        ]
        if not all(choices_list):
            await interaction.response.send_message(
                "Que?!? :confused:\nNão dá pra decidir entre nada e nada, temq colocar algo ne"
            )
            return

        result = "Eu escolho acho que\n"
        result += f"**{random.choice(choices_list)}**"
        if len(result) > 2000:
            await interaction.response.send_message(
                "As opções são muito longas. Use opções menores."
            )
            return
        await interaction.response.send_message(result)

    @app_commands.command()
    async def dado(self, interaction: Interaction, dice: str = None):
        """Joga um dado dY, x vezes

        uso: dado <x>d<Y>
        ex: dado 2d10
            resultado: 2, 6

        Argumentos:
            - x: quantidade de dados
            - Y: valor do dado
        """

        rolls: int = 1
        size: int = 6
        result = "Eu lancei um dado"
        if dice is not None:
            if not re.fullmatch(r"[0-9]{1,3}d[0-9]{1,9}", dice):
                await interaction.response.send_message(
                    "Dado inválido :game_die:\nUse `XdY`, com 1 a 100 dados e 1 a 100000000 lados. Ex: `2d10`."
                )
                return
            rolls, size = map(int, dice.split("d"))
            if not 1 <= rolls <= 100 or not 1 <= size <= 100000000:
                await interaction.response.send_message(
                    "Dado inválido :game_die:\nUse `XdY`, com 1 a 100 dados e 1 a 100000000 lados. Ex: `2d10`."
                )
                return
            result = f"{result} {rolls}d{size} :game_die:\n"
        else:
            result = f"{result} 1d6 :game_die:\n"

        for i in range(rolls):
            result += f"Lançamento {i + 1}: **{str(random.randint(1, size))}**.\n"
        if len(result) <= 2000:
            await interaction.response.send_message(result)
            return
        pages = split_lines(result.splitlines(), 2000)
        await interaction.response.send_message(pages[0])
        for page in pages[1:]:
            await interaction.followup.send(page)


async def setup(bot: Bot):
    # Every extension should have this function
    await bot.add_cog(BasicComands(bot))
