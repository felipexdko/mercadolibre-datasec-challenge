# Python 3.11+
"""
REST API: Best TV Show in Genre.
Secure by Design: sanitización de input, timeouts, validación de respuesta, sin confiar en la API.

Response JSON Schema (según el documento del challenge): cada elemento en "data" tiene:
  name (str), runtime_of_series (str), certificate (str), runtime_of_episodes (str),
  genre (str, comma-separated), imdb_rating (float), overview (str), no_of_votes (int), id (int).
Esta solución usa name, genre e imdb_rating para devolver el nombre de la serie con mayor rating.

Concurrencia: desactivada por defecto (prevalece seguridad). Activar CONCURRENT_FETCH=True como FF si se requiere mejor tiempo.
Cache: no implementado por defecto; mejora futura cache por género con TTL.
"""

import requests
from requests.exceptions import ConnectionError, Timeout, HTTPError
from json import JSONDecodeError
from concurrent.futures import ThreadPoolExecutor, as_completed

# Constantes de seguridad y límites
BASE_URL = "https://jsonmock.hackerrank.com/api/tvseries"
REQUEST_TIMEOUT_SEC = 30
MAX_PAGES = 1000  # Límite anti-DoS por paginación infinita

# Concurrencia desactivada por defecto (prevalece la seguridad). Activar como FF cuando se requiera mejor tiempo.
CONCURRENT_FETCH = False
MAX_CONCURRENT_REQUESTS = 5


def bestInGenre(genre: str) -> str:
    """
    Finds the highest-rated TV series in the given genre.

    Parameters:
        genre (str): The genre to search for (e.g., 'Action', 'Comedy', 'Drama')

    Returns:
        str: The name of the highest-rated show in the genre. If there is a tie,
            returns the alphabetically lower name. Returns the name as a string.

    Notes:
        - Ties are broken by alphabetical order of the show name
        - Genre matching is case-insensitive
        - Shows can have multiple genres (comma-separated)
    """
    if not isinstance(genre, str):
        raise ValueError("genre must be a string")
    genre_normalized = _sanitize_genre(genre)
    if not genre_normalized:
        raise ValueError("genre cannot be empty after normalization")

    if CONCURRENT_FETCH:
        return _best_in_genre_concurrent(genre_normalized)
    return _best_in_genre_sequential(genre_normalized)


def _best_from_pages(genre_normalized: str, pages_data: list) -> str:
    """Calcula el mejor show en el género a partir de una lista (page_num, data)."""
    best_name = None
    best_rating = -1.0
    for _page_num, data in pages_data:
        if data is None:
            continue
        for item in _safe_get_list(data, "data"):
            if not _show_matches_genre(item, genre_normalized):
                continue
            name = _safe_get_str(item, "name")
            rating = _safe_get_rating(item)
            if name is None or rating is None:
                continue
            if rating > best_rating or (
                rating == best_rating and (best_name is None or name < best_name)
            ):
                best_rating = rating
                best_name = name
    return best_name if best_name is not None else ""


def _best_in_genre_sequential(genre_normalized: str) -> str:
    """Secuencial: loop de paginación seguro (alineado con Challenge.md)."""
    best_name = None
    best_rating = -1.0
    page = 1
    pages_fetched = 0
    while pages_fetched < MAX_PAGES:
        data = _fetch_page(page)
        if data is None:
            break
        total_pages = data.get("total_pages")
        if total_pages is None:
            break
        try:
            total_pages = int(total_pages)
        except (TypeError, ValueError):
            break
        for item in _safe_get_list(data, "data"):
            if not _show_matches_genre(item, genre_normalized):
                continue
            name = _safe_get_str(item, "name")
            rating = _safe_get_rating(item)
            if name is None or rating is None:
                continue
            if rating > best_rating or (
                rating == best_rating and (best_name is None or name < best_name)
            ):
                best_rating = rating
                best_name = name
        pages_fetched += 1
        if page >= total_pages:
            break
        page += 1
    return best_name if best_name is not None else ""


def _best_in_genre_concurrent(genre_normalized: str) -> str:
    """Variante con concurrencia acotada: página 1 primero, luego 2..N en paralelo."""
    data1 = _fetch_page(1)
    if data1 is None:
        return ""
    total_pages = data1.get("total_pages")
    if total_pages is None:
        return _best_from_pages(genre_normalized, [(1, data1)])
    try:
        total_pages = int(total_pages)
    except (TypeError, ValueError):
        return _best_from_pages(genre_normalized, [(1, data1)])
    pages_data = [(1, data1)]
    last_page = min(total_pages, MAX_PAGES)
    if last_page <= 1:
        return _best_from_pages(genre_normalized, pages_data)
    workers = min(MAX_CONCURRENT_REQUESTS, last_page - 1)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_page = {executor.submit(_fetch_page, p): p for p in range(2, last_page + 1)}
        for future in as_completed(future_to_page):
            try:
                data = future.result()
                page = future_to_page[future]
                pages_data.append((page, data))
            except Exception:
                raise RuntimeError("Request to TV series API failed during concurrent fetch")
    return _best_from_pages(genre_normalized, pages_data)


def _sanitize_genre(genre: str) -> str:
    """Normaliza el género: strip y case-insensitive para comparación."""
    if not isinstance(genre, str):
        return ""
    return genre.strip()


def _fetch_page(page: int) -> dict | None:
    """
    Obtiene una página de la API. Timeout explícito y manejo de errores.
    No expone detalles internos en excepciones.
    """
    try:
        resp = requests.get(
            BASE_URL,
            params={"page": page},
            timeout=REQUEST_TIMEOUT_SEC,
        )
        resp.raise_for_status()
    except ConnectionError:
        raise RuntimeError("Unable to connect to TV series API")
    except Timeout:
        raise RuntimeError("Request to TV series API timed out")
    except HTTPError:
        raise RuntimeError("TV series API returned an error")
    try:
        return resp.json()
    except JSONDecodeError:
        raise RuntimeError("Invalid response from TV series API")


def _safe_get_list(data: dict, key: str) -> list:
    """Obtiene una lista del JSON; devuelve lista vacía si falta o no es lista."""
    val = data.get(key)
    if not isinstance(val, list):
        return []
    return val


def _safe_get_str(obj: dict, key: str) -> str | None:
    """Obtiene un string; None si falta o no es string."""
    val = obj.get(key)
    if val is None:
        return None
    if isinstance(val, str):
        return val.strip() or None
    return str(val).strip() or None


def _safe_get_rating(obj: dict) -> float | None:
    """
    Obtiene imdb_rating según el Response JSON Schema (número 0-10).
    Acepta int o float; devuelve None si falta o está fuera de rango.
    """
    val = obj.get("imdb_rating")
    if val is None:
        return None
    try:
        r = float(val)
        if 0 <= r <= 10:
            return r
    except (TypeError, ValueError):
        pass
    return None


def _show_matches_genre(show: dict, genre_normalized: str) -> bool:
    """
    Comprueba si el show tiene el género (schema: "genre" es string comma-separated, ej. "Action, Adventure, Drama").
    Comparación case-insensitive.
    """
    genre_str = _safe_get_str(show, "genre")
    if not genre_str:
        return False
    genres = [g.strip().lower() for g in genre_str.split(",") if g.strip()]
    return genre_normalized.lower() in genres
