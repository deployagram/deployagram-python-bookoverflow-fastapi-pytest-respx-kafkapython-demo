import httpx
import pytest
import respx

from tests.support import BOOK, CLASSIC_BOOKS_URL, READER_EMAIL, bookoverflow_client


@pytest.fixture
def classic_books():
    """ClassicBooks, stubbed with respx: the application's httpx client calls it, and the stub answers."""
    with respx.mock(assert_all_called=False) as router:
        yield router


def test_a_reader_gets_a_book_and_the_suggestion_is_published(classic_books):
    published = []
    given_classic_books_has_a_book(classic_books)

    response = when_a_reader_asks_for_a_suggestion(published)

    then_the_reader_gets_the_book(response)
    then_the_suggestion_is_published(published)


def test_a_request_without_an_email_is_rejected():
    published = []

    response = when_a_reader_asks_without_an_email(published)

    then_the_request_is_bad_request(response)
    then_nothing_is_published(published)


def test_a_classic_books_error_is_reported_and_nothing_is_published(classic_books):
    published = []
    given_classic_books_fails(classic_books)

    response = when_a_reader_asks_for_a_suggestion(published)

    then_the_server_reports_an_error(response)
    then_nothing_is_published(published)


def given_classic_books_has_a_book(classic_books):
    classic_books.get(
        CLASSIC_BOOKS_URL + "/ClassicBooks/random",
        headers={"Accept": "application/json"},
    ).mock(return_value=httpx.Response(200, json=BOOK))


def given_classic_books_fails(classic_books):
    classic_books.get(CLASSIC_BOOKS_URL + "/ClassicBooks/random").mock(return_value=httpx.Response(503))


def when_a_reader_asks_for_a_suggestion(published):
    return bookoverflow_client(published.append).get(
        "/BookOverflow/suggestion", params={"email": READER_EMAIL}, headers={"Accept": "application/json"}
    )


def when_a_reader_asks_without_an_email(published):
    return bookoverflow_client(published.append).get("/BookOverflow/suggestion", headers={"Accept": "application/json"})


def then_the_reader_gets_the_book(response):
    assert response.status_code == 200
    assert response.json() == BOOK


def then_the_suggestion_is_published(published):
    assert published == [{"email": READER_EMAIL, "suggestion": BOOK}]


def then_the_request_is_bad_request(response):
    assert response.status_code == 400


def then_the_server_reports_an_error(response):
    assert response.status_code == 500


def then_nothing_is_published(published):
    assert published == []
