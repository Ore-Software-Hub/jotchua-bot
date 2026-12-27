import logging

import discord
from discord import app_commands

logger = logging.getLogger(__name__)


class CommandTree(app_commands.CommandTree):
    async def on_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ):
        cause = (
            error.original
            if isinstance(error, app_commands.CommandInvokeError)
            else error
        )
        command_name = (
            interaction.command.qualified_name
            if interaction.command
            else "desconhecido"
        )
        logger.error(
            "Erro ao executar /%s",
            command_name,
            exc_info=(type(cause), cause, cause.__traceback__),
        )
        message = (
            "Este comando só pode ser usado em um servidor."
            if isinstance(error, app_commands.NoPrivateMessage)
            else "Não consegui executar este comando agora. Tente novamente em instantes."
        )
        try:
            if interaction.response.is_done():
                await interaction.edit_original_response(content=message, embed=None)
            else:
                await interaction.response.send_message(message, ephemeral=True)
        except discord.HTTPException:
            logger.exception(
                "Não foi possível enviar a resposta de erro de /%s", command_name
            )
