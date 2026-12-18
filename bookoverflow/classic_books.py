import httpx

TIMEOUT_SECONDS = 10


def fetch_random_book(classic_books_url: str) -> dict:
    """Asks ClassicBooks for a random book, as JSON. Raises httpx.HTTPError when ClassicBooks does not answer with 2xx."""
    response = httpx.get(
        classic_books_url.rstrip("/") + "/ClassicBooks/random",
        headers={"Accept": "application/json"},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()
