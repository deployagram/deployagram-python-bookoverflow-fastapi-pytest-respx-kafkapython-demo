from deployagram_kafka_python import RecordingProducer
from kafka import KafkaProducer

from bookoverflow.kafka import EmailKeySerializer, JsonValueSerializer, KafkaSuggestionPublisher
from tests.kafka_stack import read_first_message
from tests.support import BOOK, CALLEE, READER_EMAIL


def test_a_suggestion_is_published_to_kafka_as_json(kafka_stack, logger):
    producer = KafkaProducer(
        bootstrap_servers=kafka_stack.bootstrap_servers,
        key_serializer=EmailKeySerializer(),
        value_serializer=JsonValueSerializer(),
    )
    publisher = KafkaSuggestionPublisher(kafka_stack.bootstrap_servers, producer=RecordingProducer(producer, logger, CALLEE))

    when_the_suggestion_is_published(publisher, {"email": READER_EMAIL, "suggestion": BOOK})

    then_the_topic_holds_the_suggestion(kafka_stack)


def when_the_suggestion_is_published(publisher, message):
    publisher(message)


def then_the_topic_holds_the_suggestion(kafka_stack):
    assert read_first_message(kafka_stack) == {"email": READER_EMAIL, "suggestion": BOOK}
