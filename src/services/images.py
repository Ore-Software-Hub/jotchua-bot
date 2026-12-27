import asyncio
import logging
from json import JSONDecodeError
from urllib.parse import urlsplit

import aiohttp

logger = logging.getLogger(__name__)

DEFAULT_FALLBACK = "https://placehold.co/400"
HTTP_TIMEOUT = aiohttp.ClientTimeout(total=10, connect=3, sock_read=5)


class InvalidImageResponse(ValueError):
    """A API não retornou uma URL de imagem utilizável pelo Discord."""


def validate_image_url(value: object) -> str:
    if not isinstance(value, str) or not value or len(value) > 2048:
        raise InvalidImageResponse("URL de imagem ausente ou inválida")
    if any(
        character.isspace() or ord(character) < 32 or ord(character) == 127
        for character in value
    ):
        raise InvalidImageResponse(
            "URL de imagem contém espaços ou caracteres de controle"
        )
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        port = parsed.port
    except ValueError as error:
        raise InvalidImageResponse("URL de imagem malformada") from error
    if (
        parsed.scheme not in ("http", "https")
        or not host
        or parsed.username is not None
        or parsed.password is not None
        or "\\" in value
        or (port is not None and port == 0)
    ):
        raise InvalidImageResponse("URL de imagem deve ser HTTP(S), com host válido")
    return value


class ImageService:
    def __init__(
        self,
        session: aiohttp.ClientSession,
        fallback_url: str = DEFAULT_FALLBACK,
        timeout: aiohttp.ClientTimeout = HTTP_TIMEOUT,
    ):
        self.session = session
        self.fallback_url = validate_image_url(fallback_url)
        self.timeout = timeout

    async def get_image(self, endpoint: str, *, fallback_url: str | None = None) -> str:
        fallback = (
            self.fallback_url
            if fallback_url is None
            else validate_image_url(fallback_url)
        )
        try:
            async with self.session.get(endpoint, timeout=self.timeout) as response:
                response.raise_for_status()
                # Algumas APIs retornam a imagem diretamente, inclusive após redirects.
                # Usa a URL final sem ler o corpo binário nem tentar decodificá-lo como JSON.
                if response.content_type.startswith("image/"):
                    return validate_image_url(str(response.url))
                payload = await response.json()
            if not isinstance(payload, dict):
                raise InvalidImageResponse("A resposta da API deve ser um objeto JSON")
            return validate_image_url(payload.get("url"))
        except asyncio.TimeoutError:
            logger.warning(
                "Timeout ao obter imagem de %s; usando imagem alternativa", endpoint
            )
        except aiohttp.ClientError:
            logger.warning(
                "Erro HTTP ao obter imagem de %s; usando imagem alternativa",
                endpoint,
                exc_info=True,
            )
        except (JSONDecodeError, UnicodeDecodeError, InvalidImageResponse):
            logger.warning(
                "Resposta inválida de %s; usando imagem alternativa",
                endpoint,
                exc_info=True,
            )
        # O fallback já é uma URL de imagem, não um endpoint JSON.
        return fallback
