from kafka import KafkaConsumer

from bookoverflow.kafka import TOPIC, JsonValueDeserializer, KafkaSuggestionPublisher
from tests.support import BOOK, READER_EMAIL


def test_a_suggestion_is_published_to_kafka_as_json(kafka_stack):
    publisher = KafkaSuggestionPublisher(kafka_stack.bootstrap_servers)

    when_the_suggestion_is_published(publisher, {"email": READER_EMAIL, "suggestion": BOOK})

    then_the_topic_holds_the_suggestion(kafka_stack)


def when_the_suggestion_is_published(publisher, message):
    publisher(message)


def then_the_topic_holds_the_suggestion(kafka_stack):
    assert read_first_message(kafka_stack) == {"email": READER_EMAIL, "suggestion": BOOK}


def read_first_message(kafka_stack):
    """Reads the first suggestion for READER_EMAIL from the topic, from the beginning."""
    import uuid

    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=kafka_stack.bootstrap_servers,
        group_id="bookoverflow-test-" + uuid.uuid4().hex,
        auto_offset_reset="earliest",
        value_deserializer=JsonValueDeserializer(),
        consumer_timeout_ms=30000,
    )
    try:
        for record in consumer:
            if record.value["email"] == READER_EMAIL:
                return record.value
        raise AssertionError("no message was published")
    finally:
        consumer.close()
