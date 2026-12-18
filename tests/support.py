from urllib.parse import urlencode

from fastapi.testclient import TestClient

from bookoverflow.app import create_app
from deployagram_core import Response, record_request, record_response

CLASSIC_BOOKS_URL = "http://classicbooks:8080"

BOOK = {
    "name": "Refactoring",
    "edition": "1st",
    "format": "paperback",
    "authors": ["Fowler Martin", "Beck Kent"],
}

READER_EMAIL = "test@deployagram.com"

# The reader's caller name is namespaced, as DEMOS/AGENTS.md asks for BookOverflow's tests. BookOverflow is the callee.
CALLER = "ORG_ctm_01m1q5r0gwedsnynkkgtwywrxj:AliceA"
CALLEE = "BookOverflow"


def bookoverflow_client(publish):
    """Given BookOverflow is running: each suggestion goes to `publish`, as the Kafka publisher or a list's append."""
    return TestClient(create_app(classic_books_url=CLASSIC_BOOKS_URL, publish=publish))


def ask_bookoverflow(client, logger, *, query=None, headers=None):
    """When a reader asks BookOverflow for a suggestion. The request and its response are recorded on the Collector.

    The test client does not use urllib, so deployagram-core's call() cannot send it. The test records the request before it
    is made, and the response after it returns.
    """
    url = "http://bookoverflow/BookOverflow/suggestion" + ("?" + urlencode(query) if query else "")
    record_request(logger, caller=CALLER, callee=CALLEE, url=url, method="GET", headers=headers)
    response = client.get("/BookOverflow/suggestion", params=query, headers=headers)
    record_response(logger, caller=CALLER, callee=CALLEE, method="GET",
                    response=Response(response.status_code, dict(response.headers), response.text))
    return response
