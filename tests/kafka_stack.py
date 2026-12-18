"""Starts Kafka in Docker, through Testcontainers. Once per test run."""

from testcontainers.community.kafka import KafkaContainer

KAFKA_IMAGE = "confluentinc/cp-kafka:7.6.1"


class KafkaStack:
    def __init__(self):
        self.kafka = KafkaContainer(image=KAFKA_IMAGE)

    def __enter__(self):
        self.kafka.start()
        self._bootstrap_servers = self.kafka.get_bootstrap_server()
        return self

    def __exit__(self, *exc_info):
        self.kafka.stop()

    @property
    def bootstrap_servers(self) -> str:
        return self._bootstrap_servers
