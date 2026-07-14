"""Модуль подключения к API стран (источник: https://api.first.org/data/v1/countries).

restcountries.com (v3.1) сейчас возвращает success:false с пометкой
"This API version has been deprecated", поэтому в качестве провайдера
используем FIRST. Этот источник не требует API-ключа и стабильно отвечает.

Формат ответа /data/v1/countries:
{
  "status": "OK",
  "total": 249,
  "data": {
    "RU": {"country": "Russian Federation (the)", "region": "Europe"},
    ...
  }
}

Все HTTP-запросы идут через ``http_client.get`` (единая сессия,
ретраи, ``raise_for_status``).
"""
from typing import Any, Optional

import pycountry
import requests

import http_client

BASE_URL = "https://api.first.org/data/v1/countries"
# API дефолтно отдаёт только 100 стран, поэтому явно просим все.
DEFAULT_LIMIT = 300


def get_all_countries(region: Optional[str] = None) -> requests.Response:
    """GET / — список всех стран. Можно фильтровать по региону (?region=)."""
    params: dict = {"limit": DEFAULT_LIMIT}
    if region:
        params["region"] = region
    return http_client.get(BASE_URL, params=params)


def search_country_by_name(name: str) -> requests.Response:
    """GET /?q={name} — поиск стран по подстроке имени."""
    return http_client.get(
        BASE_URL, params={"q": name, "limit": DEFAULT_LIMIT}
    )


def find_country_by_code(code: str) -> requests.Response:
    """Ищет страну по ISO-коду (alpha-2 или alpha-3).

    API FIRST использует только alpha-2 ("US", "RU", "DE").
    Если пользователь ввёл alpha-3 ("USA", "RUS", "DEU"),
    код приводится к alpha-2 через библиотеку ``pycountry``.
    """
    original = (code or "").strip()
    if not original:
        raise ValueError("ISO-код страны не может быть пустым")
    requested = original.upper()
    resolved = _resolve_iso_code(requested)

    response = http_client.get(BASE_URL, params={"limit": DEFAULT_LIMIT})
    payload = response.json()
    countries = payload.get("data") if isinstance(payload, dict) else None
    if isinstance(countries, dict):
        match = (
            {k: v for k, v in countries.items() if k.upper() == resolved}
            if resolved
            else {}
        )
        payload["data"] = match
        payload["total"] = len(match)
        payload["_requested_code"] = requested
        payload["_resolved_code"] = resolved
    response._content = _encode_json(payload)
    return response


def _resolve_iso_code(code: str) -> str:
    """Принимает alpha-2 / alpha-3 ISO-код и возвращает alpha-2.
    Возвращает пустую строку, если код не найден.
    """
    if len(code) == 2:
        return code  # уже alpha-2
    if len(code) == 3:
        country = pycountry.countries.get(alpha_3=code)
        if country and getattr(country, "alpha_2", None):
            return country.alpha_2
    return ""


def _encode_json(payload: Any) -> bytes:
    import json

    return json.dumps(payload, ensure_ascii=False).encode("utf-8")
