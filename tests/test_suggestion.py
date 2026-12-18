import pytest
import respx
from deployagram_kafka_python import RecordingProducer
from kafka import KafkaProducer

from bookoverflow.kafka import EmailKeySerializer, JsonValueSerializer, KafkaSuggestionPublisher
from deployagram_respx import RecordingRespx
from tests.kafka_stack import read_first_message
from tests.support import (
    BOOK, CALLEE, CLASSIC_BOOKS_URL, READER_EMAIL, ask_bookoverflow, bookoverflow_client,
)


@pytest.fixture
def classic_books(logger):
    """ClassicBooks, stubbed with respx. Each call BookOverflow makes to it is recorded as BookOverflow -> ClassicBooks."""
    with respx.mock(assert_all_called=False) as router:
        yield RecordingRespx(router, logger, caller=CALLEE, callee="ClassicBooks")


@pytest.fixture
def kafka_publisher(kafka_stack, logger):
    """The Kafka publisher, with its producer recorded as BookOverflow -> the topic."""
    producer = KafkaProducer(
        bootstrap_servers=kafka_stack.bootstrap_servers,
        key_serializer=EmailKeySerializer(),
        value_serializer=JsonValueSerializer(),
    )
    return KafkaSuggestionPublisher(kafka_stack.bootstrap_servers, producer=RecordingProducer(producer, logger, CALLEE))


def test_a_reader_gets_a_book_and_the_suggestion_is_published(classic_books, kafka_publisher, kafka_stack, logger):
    given_classic_books_has_a_book(classic_books)

    response = when_a_reader_asks_for_a_suggestion(kafka_publisher, logger)

    then_the_reader_gets_the_book(response)
    then_the_suggestion_is_published(kafka_stack)


def test_a_request_without_an_email_is_rejected(logger):
    published = []

    response = when_a_reader_asks_without_an_email(published, logger)

    then_the_request_is_bad_request(response)
    then_nothing_is_published(published)


def test_a_classic_books_error_is_reported_and_nothing_is_published(classic_books, logger):
    published = []
    given_classic_books_fails(classic_books)

    response = when_a_reader_asks_for_a_suggestion(published.append, logger)

    then_the_server_reports_an_error(response)
    then_nothing_is_published(published)


def given_classic_books_has_a_book(classic_books):
    classic_books.add("GET", CLASSIC_BOOKS_URL + "/ClassicBooks/random", json_body=BOOK,
                      request_headers={"Accept": "application/json"})


def given_classic_books_fails(classic_books):
    classic_books.add("GET", CLASSIC_BOOKS_URL + "/ClassicBooks/random", status=503)


def when_a_reader_asks_for_a_suggestion(publish, logger):
    return ask_bookoverflow(bookoverflow_client(publish), logger,
                            query={"email": READER_EMAIL}, headers={"Accept": "application/json"})


def when_a_reader_asks_without_an_email(published, logger):
    return ask_bookoverflow(bookoverflow_client(published.append), logger, headers={"Accept": "application/json"})


def then_the_reader_gets_the_book(response):
    assert response.status_code == 200
    assert response.json() == BOOK


def then_the_suggestion_is_published(kafka_stack):
    assert read_first_message(kafka_stack) == {"email": READER_EMAIL, "suggestion": BOOK}


def then_the_request_is_bad_request(response):
    assert response.status_code == 400


def then_the_server_reports_an_error(response):
    assert response.status_code == 500


def then_nothing_is_published(published):
    assert published == []
