# Deployagram Python BookOverflow Demo (FastAPI, pytest, respx, kafka-python)

A minimal Python HTTP service built with FastAPI, and a pytest service test suite. BookOverflow asks ClassicBooks for a book
over HTTP, publishes the suggestion for the reader to Kafka as a JSON message, and returns the book to the caller.

## What it does

```
GET /BookOverflow/suggestion?email=test@deployagram.com
Accept: application/json
```

* It calls `GET /ClassicBooks/random` (the HTTP client), with `Accept: application/json`. It uses httpx.
* It publishes `{ "email": ..., "suggestion": {...} }` to `SuppliedSuggestionsTopic` as JSON, keyed by the email, with kafka-python.
* It responds with the book (`200`). A missing `email` gets `400`. A ClassicBooks error gets `500`, and nothing is published.

The application takes the publish delegate, so most tests pass a recording list and need no broker. One test starts Kafka in
Docker, through Testcontainers, and reads the message back from the topic.

## Tech

* Python 3.13
* FastAPI for the server, httpx to call ClassicBooks, respx to stub ClassicBooks in the tests, pytest as the runner
* kafka-python for the producer and the test's consumer, Testcontainers for Kafka (`cp-kafka:7.6.1`) in the tests. Docker must be running

## Project layout

```
bookoverflow/
    app.py            the HTTP endpoint, and the publish delegate it calls
    classic_books.py  calls ClassicBooks for a random book
    kafka.py          publishes each suggestion to Kafka as JSON, and the serializers
    main.py           the application as it runs, with its settings from the environment
tests/
    conftest.py              starts Kafka once for the run, and the Deployagram Collector
    kafka_stack.py           the Testcontainers set-up for Kafka, on a network of its own
    support.py               the client for the application, and the book and address the tests use
    test_suggestion.py       service tests: the book, the publish, and the 400 and 500 responses
    test_kafka_publish.py    the suggestion is read back from the topic as JSON
```

## Run the application

It needs Kafka, and a ClassicBooks service to call. The settings come from the environment: `KAFKA_BROKERS` (default
`localhost:9092`) and `CLASSIC_BOOKS_URL` (default `http://localhost:9050`).

```bash
.venv/bin/uvicorn bookoverflow.main:build_app --factory --host 127.0.0.1 --port 8081
```

## Run the tests

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
```

## Deployagram

The tests are instrumented with Deployagram. The calls are recorded on the Collector:

| Call | How it is recorded |
|---|---|
| AliceA to BookOverflow (the HTTP call) | The test records it, through `ask_bookoverflow` in `tests/support.py` |
| BookOverflow to ClassicBooks (the HTTP client) | `deployagram-respx` records each call to the stub, as httpx makes it |
| BookOverflow to `SuppliedSuggestionsTopic` (the produced message) | `deployagram-kafka-python` records each message once the broker acknowledges it |

There is no Proxy, so the run does not start one. The Collector is started (or the shared one is reused) in Kafka runtime
mode. The tests start Kafka in Docker on a network of their own, attach the Collector to that network, and detach it at the end.

To run the tests with Deployagram, copy the `.env` and `.deployagram` files into this folder. Neither is checked in.

The `deployagram-*` packages (`deployagram-environment`, `deployagram-kafka`, `deployagram-kafka-python`, `deployagram-respx`, `deployagram-core`, `deployagram-logger-client`) are pinned in `requirements.txt`, so `pip install -r requirements.txt` installs them from PyPI.

## License Files

You will need to obtain a license to be able to use Deployagram. This can be done through the deployagram.com site.
