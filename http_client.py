"""Низкоуровневый HTTP-клиент.

Единая точка входа для HTTP-запросов во всём проекте: и в api_client.py,
и в dog_client.py, и в tester.py. Содержит общую сессию ``requests``
с ретраями, единый таймаут и базовую проверку статуса ответа
(``raise_for_status``), чтобы не дублировать это в каждом модуле.

Сигнатура:
    get(url, params=None, timeout=10)  -> requests.Response
    post(url, json=None, timeout=10)   -> requests.Response

При ошибке 4xx/5xx бросает ``requests.HTTPError``.
При сетевой ошибке — ``requests.RequestException``.
"""
from typing import Any, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def _build_session() -> requests.Session:
    """Создаёт requests.Session с ретраями и общими заголовками."""
    session = requests.Session()
    session.headers.update(
        {
            "Accept": "application/json",
            "User-Agent": "HW100726-tester/1.0",
        }
    )
    retry = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET", "POST"]),
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


# Одна сессия на весь процесс — переиспользует TCP/TLS-соединения.
SESSION: requests.Session = _build_session()

DEFAULT_TIMEOUT = 10  # секунд


def get(
    url: str,
    params: Optional[dict] = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> requests.Response:
    """GET-запрос. Базовая проверка статуса встроена."""
    response = SESSION.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response


def post(
    url: str,
    json: Optional[dict] = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> requests.Response:
    """POST-запрос с JSON-телом. Базовая проверка статуса встроена."""
    response = SESSION.post(url, json=json, timeout=timeout)
    response.raise_for_status()
    return response
