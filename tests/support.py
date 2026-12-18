from fastapi.testclient import TestClient

from bookoverflow.app import create_app

CLASSIC_BOOKS_URL = "http://classicbooks:8080"

BOOK = {
    "name": "Refactoring",
    "edition": "1st",
    "format": "paperback",
    "authors": ["Fowler Martin", "Beck Kent"],
}

READER_EMAIL = "test@deployagram.com"


def bookoverflow_client(publish):
    """Given BookOverflow is running: each suggestion goes to `publish`, as the Kafka publisher or a list's append."""
    return TestClient(create_app(classic_books_url=CLASSIC_BOOKS_URL, publish=publish))
