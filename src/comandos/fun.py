import random
import re

from discord import Interaction, app_commands
from discord.ext.commands import Bot, Cog

from src.methods import split_lines


class FunCommands(Cog, name="Diversão"):
    """Brincadeiras e escolhas aleatórias."""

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
    await bot.add_cog(FunCommands())
