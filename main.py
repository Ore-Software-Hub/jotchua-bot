import asyncio
import logging
from collections import defaultdict

import aiohttp
import discord
from discord import Guild, Message
from discord.ext import commands
from pymongo.errors import PyMongoError

from config import get_settings
from src.command_tree import CommandTree
from src.db.database import db_instance
from src.services.images import HTTP_TIMEOUT, ImageService

logger = logging.getLogger(__name__)
cogs = [
    "src.comandos.information",
    "src.comandos.fun",
    "src.comandos.social",
    "src.comandos.ranking",
]


class MyClient(commands.Bot):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("tree_cls", CommandTree)
        super().__init__(*args, **kwargs)
        self.database = db_instance
        self.image_session: aiohttp.ClientSession | None = None
        self.image_service: ImageService | None = None
        # Serializa atualizações de XP e cadastro de membros de cada servidor.
        self._guild_locks = defaultdict(asyncio.Lock)

    async def setup_hook(self):
        self.image_session = aiohttp.ClientSession(timeout=HTTP_TIMEOUT)
        try:
            self.image_service = ImageService(
                self.image_session, fallback_url=get_settings().IMAGE_FALLBACK_URL
            )
            await asyncio.to_thread(self.database.connect)
            for extension in cogs:
                await self.load_extension(extension)
            synced = await self.tree.sync()
            logger.info("Synced %s command(s)", len(synced))
            for command in synced:
                logger.info("Command: %s", command)
        except (
            PyMongoError,
            commands.ExtensionError,
            discord.HTTPException,
            discord.app_commands.AppCommandError,
            ValueError,
        ):
            logger.exception("Erro ao inicializar o bot")
            await self.close()
            raise

    async def close(self):
        try:
            await super().close()
        finally:
            try:
                if self.image_session is not None and not self.image_session.closed:
                    await self.image_session.close()
            finally:
                await asyncio.to_thread(self.database.close)

    async def _register_guild(self, guild: Guild):
        members = [
            (member.name, str(member.id)) for member in guild.members if not member.bot
        ]
        try:
            async with self._guild_locks[guild.id]:
                await asyncio.to_thread(
                    self.database.register_members, guild.id, members
                )
        except PyMongoError:
            logger.exception("Erro ao cadastrar membros do servidor %s", guild.id)

    async def on_ready(self):
        logger.info("Logged in as %s (ID: %s)", self.user, self.user.id)
        for guild in self.guilds:
            await self._register_guild(guild)
            logger.info("%s: %s membros", guild.name, len(guild.members))
        logger.info("--- Ready ---")

    async def on_guild_join(self, guild: Guild):
        await self._register_guild(guild)
        if guild.me is None:
            logger.warning(
                "O próprio membro do bot não está disponível no servidor %s", guild.id
            )
            return
        for channel in guild.text_channels:
            if not channel.permissions_for(guild.me).send_messages:
                continue
            try:
                await channel.send(f"Olá, {guild.name}, eu sou Jotchua!")
            except discord.HTTPException:
                logger.exception("Erro ao enviar saudação no canal %s", channel.id)
                continue
            break

    async def on_message(self, message: Message):
        author = message.author
        if not author.bot and message.guild is not None:
            try:
                async with self._guild_locks[message.guild.id]:
                    await asyncio.to_thread(
                        self.database.record_message,
                        message.guild.id,
                        author.name,
                        str(author.id),
                    )
            except PyMongoError:
                logger.exception(
                    "Erro ao atualizar XP no servidor %s", message.guild.id
                )
        await self.process_commands(message)

    async def on_guild_remove(self, guild: Guild):
        self._guild_locks.pop(guild.id, None)


def main():
    settings = get_settings()
    if not settings.BOT_TOKEN:
        raise ValueError(
            "Configure BOT_TOKEN_DEV (DEBUG=true) ou BOT_TOKEN (DEBUG=false)"
        )
    discord.utils.setup_logging(root=True)
    logger.info("Serving in: %s mode", "DEBUG" if settings.DEBUG else "PRODUCTION")
    intents = discord.Intents.default()
    intents.members = True
    intents.message_content = True
    client = MyClient(intents=intents, command_prefix=["jot!", "j!"])
    client.run(settings.BOT_TOKEN, log_handler=None)


if __name__ == "__main__":
    main()
