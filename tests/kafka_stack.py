"""Starts Kafka in Docker, through Testcontainers, on a network of its own. Once per test run."""

import uuid

from kafka import KafkaConsumer
from testcontainers.community.kafka import KafkaContainer
from testcontainers.core.network import Network

from bookoverflow.kafka import TOPIC, JsonValueDeserializer
from tests.support import READER_EMAIL

KAFKA_IMAGE = "confluentinc/cp-kafka:7.6.1"


class KafkaStack:
    def __init__(self):
        self.network = Network()
        self.kafka = KafkaContainer(image=KAFKA_IMAGE).with_network(self.network).with_network_aliases("kafka")

    def __enter__(self):
        self.network.create()
        try:
            self.kafka.start()
            # Read the address while the stack starts. Later, a respx mock may be active.
            self._bootstrap_servers = self.kafka.get_bootstrap_server()
        except BaseException:
            self.close()
            raise
        return self

    def __exit__(self, *exc_info):
        self.close()

    def close(self):
        self.kafka.stop()
        self.network.remove()

    @property
    def bootstrap_servers(self) -> str:
        return self._bootstrap_servers


def read_first_message(kafka_stack):
    """Reads the first suggestion for READER_EMAIL from the topic, from the beginning."""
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
