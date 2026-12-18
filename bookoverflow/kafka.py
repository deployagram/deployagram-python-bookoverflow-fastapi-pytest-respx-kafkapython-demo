import json

from kafka import KafkaProducer
from kafka.errors import KafkaError
from kafka.serializer import Deserializer, Serializer

TOPIC = "SuppliedSuggestionsTopic"


class EmailKeySerializer(Serializer):
    def serialize(self, topic, headers, data):
        return data.encode("utf-8")


class JsonValueSerializer(Serializer):
    def serialize(self, topic, headers, data):
        return json.dumps(data).encode("utf-8")


class JsonValueDeserializer(Deserializer):
    def deserialize(self, topic, headers, data):
        return json.loads(data.decode("utf-8"))


class PublishError(Exception):
    """Raised when Kafka does not confirm the message."""


class KafkaSuggestionPublisher:
    """Publishes each suggestion to the topic as JSON, keyed by the reader's email.

    Calling the publisher waits for Kafka to confirm the message, so a failed publish is an error in the request.
    The producer can be given, so a test can wrap it. Otherwise the publisher makes its own.
    """

    def __init__(self, bootstrap_servers: str, topic: str = TOPIC, timeout: float = 10, producer=None):
        self._producer = producer if producer is not None else KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            key_serializer=EmailKeySerializer(),
            value_serializer=JsonValueSerializer(),
        )
        self._topic = topic
        self._timeout = timeout

    def __call__(self, message: dict) -> None:
        future = self._producer.send(self._topic, key=message["email"], value=message)
        try:
            future.get(timeout=self._timeout)
        except KafkaError as error:
            raise PublishError(f"Kafka did not confirm the message on {self._topic}") from error
