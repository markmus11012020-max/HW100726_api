"""Тестовый модуль: консольное CLI-меню для ручных HTTP-запросов.

Пункты меню (простые):
  1 — GET по произвольному URL
  2 — Страна: подменю для API стран (api.first.org)
  3 — Случайная собака (dog.ceo)
  0 — Выход

Все HTTP-функции вынесены в модуль ``http_client.py``, поэтому здесь
только логика CLI и форматирование вывода.
"""
import json
import sys

import requests

import api_client
import dog_client
import http_client

# Переключаем stdout/stderr в UTF-8, чтобы вывод с не-ASCII (é, ü и т. п.)
# не падал на Windows-консолях в cp1251.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except (AttributeError, ValueError):
        pass
del _stream


def _safe_print(value) -> None:
    """Печатает значение так, чтобы Unicode-символы не ломали cp1251-консоль."""
    text = "" if value is None else (value if isinstance(value, str) else str(value))
    try:
        sys.stdout.write(text)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "utf-8"
        text = text.encode(encoding, errors="replace").decode(encoding, errors="replace")
        sys.stdout.write(text)
    sys.stdout.write("\n")
    sys.stdout.flush()


def _print_response(label: str, response: requests.Response) -> None:
    """Унифицированный вывод HTTP-ответа в консоль."""
    _safe_print("=" * 60)
    _safe_print(f"{label} {response.url}")
    _safe_print(f"Status code: {response.status_code}")
    _safe_print("Headers:")
    for key, value in response.headers.items():
        _safe_print(f"  {key}: {value}")
    _safe_print("Body:")
    try:
        _safe_print(response.json())
    except ValueError:
        _safe_print(response.text)
    _safe_print("=" * 60)


# ----------------------------------------------------------------------------
# Пункт 1: GET по произвольному URL
# ----------------------------------------------------------------------------

def action_get() -> None:
    """GET-запрос на произвольный URL через http_client.get."""
    url = input("Введите URL: ").strip()
    if not url:
        _safe_print("URL не указан. Возврат в меню.")
        return
    try:
        response = http_client.get(url)
        _print_response("GET", response)
    except requests.RequestException as e:
        _safe_print(f"[ОШИБКА] GET не выполнен: {e}")


# ----------------------------------------------------------------------------
# Пункт 2: Страна (подменю)
# ----------------------------------------------------------------------------

def _show_country_submenu() -> None:
    _safe_print("  --- Страна (api.first.org/data/v1/countries) ---")
    _safe_print("  1 — Найти по ISO-коду (например, US / USA / RUS)")
    _safe_print("  2 — Поиск по имени (например, Russ / United)")
    _safe_print("  3 — Список всех стран (первые 5)")
    _safe_print("  0 — Назад в главное меню")


def action_country() -> None:
    """Подменю «Страна»: код / имя / список."""
    while True:
        _show_country_submenu()
        try:
            choice = input("  Выбор (1/2/3/0): ").strip()
        except EOFError:
            _safe_print("Ввод недоступен (EOF). Назад в меню.")
            return

        if choice == "1":
            code = input("  Введите ISO-код: ").strip()
            if not code:
                _safe_print("Код не указан.")
                continue
            try:
                response = api_client.find_country_by_code(code)
                _print_response("GET", response)
            except (ValueError, requests.RequestException) as e:
                _safe_print(f"[ОШИБКА] Поиск по коду не выполнен: {e}")
        elif choice == "2":
            query = input("  Введите подстроку имени: ").strip()
            if not query:
                _safe_print("Запрос не указан.")
                continue
            try:
                response = api_client.search_country_by_name(query)
                _print_response("GET", response)
            except requests.RequestException as e:
                _safe_print(f"[ОШИБКА] Поиск не выполнен: {e}")
        elif choice == "3":
            try:
                response = api_client.get_all_countries()
                data = response.json()
                _safe_print("=" * 60)
                _safe_print(f"GET {response.url}")
                _safe_print(f"Status code: {response.status_code}")
                if isinstance(data, dict) and isinstance(data.get("data"), dict):
                    countries = data["data"]
                    _safe_print(f"Всего стран: {data.get('total', len(countries))}")
                    _safe_print("Первые 5:")
                    for i, (code, item) in enumerate(countries.items()):
                        if i >= 5:
                            break
                        _safe_print(
                            f"  - {code}: {item.get('country', '?')} | "
                            f"region: {item.get('region', '?')}"
                        )
                else:
                    _safe_print("Body:")
                    _safe_print(data)
                _safe_print("=" * 60)
            except requests.RequestException as e:
                _safe_print(f"[ОШИБКА] Список стран не получен: {e}")
        elif choice == "0":
            return
        else:
            _safe_print("Неверный выбор. Попробуйте снова.")


# ----------------------------------------------------------------------------
# Пункт 3: Случайная собака
# ----------------------------------------------------------------------------

def action_random_dog() -> None:
    """GET случайной картинки собаки с dog.ceo."""
    try:
        response = dog_client.get_random_dog_image()
        payload = response.json()
        image_url = dog_client.extract_image_url(payload)
        _safe_print("=" * 60)
        _safe_print(f"GET {response.url}")
        _safe_print(f"Status code: {response.status_code}")
        if image_url:
            _safe_print("Ссылка на изображение:")
            _safe_print(f"  {image_url}")
        else:
            _safe_print("Body:")
            _safe_print(payload)
        _safe_print("=" * 60)
    except requests.RequestException as e:
        _safe_print(f"[ОШИБКА] Запрос к dog.ceo не выполнен: {e}")


# ----------------------------------------------------------------------------
# Главное меню
# ----------------------------------------------------------------------------

def _show_main_menu() -> None:
    """Главное меню тестового модуля (локализация: ru)."""
    _safe_print("=" * 60)
    _safe_print("=== Тестовый модуль HTTP-запросов ===")
    _safe_print("1 — GET по URL")
    _safe_print("2 — Страна (api.first.org/data/v1/countries)")
    _safe_print("3 — Случайная собака (dog.ceo)")
    _safe_print("0 — Выход")


def main() -> None:
    """Точка входа: пользователь выбирает пункт главного меню."""
    while True:
        _show_main_menu()
        try:
            choice = input("Ваш выбор (1/2/3/0): ").strip()
        except EOFError:
            _safe_print("Ввод недоступен (EOF). Выход.")
            break

        if choice == "1":
            action_get()
        elif choice == "2":
            action_country()
        elif choice == "3":
            action_random_dog()
        elif choice == "0":
            _safe_print("Выход. До свидания!")
            break
        else:
            _safe_print("Неверный выбор. Попробуйте снова.")


if __name__ == "__main__":
    main()
