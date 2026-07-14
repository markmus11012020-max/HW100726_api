"""Клиент к https://dog.ceo/ — API случайных картинок собак.

Эндпоинт /api/breeds/image/random возвращает:
    {
        "message": "https://images.dog.ceo/breeds/.../...jpg",
        "status": "success"
    }
"""
from typing import Any, Optional

import requests

import http_client

DOG_RANDOM_URL = "https://dog.ceo/api/breeds/image/random"


def get_random_dog_image() -> requests.Response:
    """GET случайной картинки собаки. Базовая проверка статуса встроена
    (см. ``http_client.get``).
    """
    return http_client.get(DOG_RANDOM_URL)


def extract_image_url(payload: Any) -> Optional[str]:
    """Достаёт ссылку на картинку из JSON-ответа dog.ceo. Возвращает
    ``None``, если ссылка не найдена.
    """
    if isinstance(payload, dict):
        message = payload.get("message") or payload.get("url")
        if isinstance(message, str):
            return message
    return None
