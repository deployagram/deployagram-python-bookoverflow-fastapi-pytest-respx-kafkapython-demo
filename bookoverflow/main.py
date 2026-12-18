import os

from bookoverflow.app import create_app
from bookoverflow.kafka import KafkaSuggestionPublisher


def build_app():
    """The application as it runs: ClassicBooks at CLASSIC_BOOKS_URL, suggestions to Kafka at KAFKA_BROKERS."""
    return create_app(
        classic_books_url=os.environ.get("CLASSIC_BOOKS_URL", "http://localhost:9050"),
        publish=KafkaSuggestionPublisher(os.environ.get("KAFKA_BROKERS", "localhost:9092")),
    )
