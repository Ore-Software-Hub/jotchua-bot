import logging

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.errors import PyMongoError

from config import get_settings
from src.models.user_model import UserModel

settings = get_settings()
logger = logging.getLogger(__name__)


class DB:
    def __init__(self):
        self.client = None
        self.database = None

    def connect(self) -> None:
        if self.client is None:
            client = self._connect()
            try:
                self.database = client[settings.DB_NAME]
            except (PyMongoError, ValueError, TypeError):
                client.close()
                logger.exception("Nome de banco de dados inválido")
                raise
            self.client = client

    def _connect(self) -> MongoClient:
        client = MongoClient(
            host=settings.DB_SERVER,
            username=settings.DB_USER,
            password=settings.DB_PASS,
            authSource=settings.DB_AUTH_SOURCE,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
            socketTimeoutMS=5000,
            timeoutMS=10000,
        )

        try:
            client.admin.command("ping")
            logger.info("MongoDB conectado com sucesso")
            return client

        except PyMongoError:
            client.close()
            logger.exception("Erro ao conectar ao MongoDB")
            raise

    def get_collection(self, collection_name: str) -> Collection:
        if self.database is None:
            raise RuntimeError("O banco de dados ainda não foi conectado")
        return self.database[collection_name]

    def register_members(self, guild_id: int, members: list[tuple[str, str]]) -> None:
        collection = self.get_collection(str(guild_id))
        for name, member_id in members:
            user = UserModel(name, member_id)
            collection.update_one(
                {"id": member_id}, {"$setOnInsert": user.__dict__}, upsert=True
            )

    def record_message(self, guild_id: int, name: str, member_id: str) -> None:
        collection = self.get_collection(str(guild_id))
        user = collection.find_one({"id": member_id}, {"_id": 0})
        if user is None:
            model = UserModel(name, member_id)
            collection.update_one(
                {"id": member_id}, {"$setOnInsert": model.__dict__}, upsert=True
            )
        else:
            model = UserModel(**user)
            model.add_xp(5)
            collection.update_one({"id": member_id}, {"$set": model.__dict__})

    def ranked_users(self, guild_id: int) -> list[dict]:
        collection = self.get_collection(str(guild_id))
        return list(collection.find({}, {"_id": 0}).sort("xp", -1))

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None
            self.database = None


db_instance = DB()
