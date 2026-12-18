from typing import Callable, Optional

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse

from bookoverflow.classic_books import fetch_random_book

# The publish delegate receives {"email": ..., "suggestion": {...}} and sends it to the topic. Production code passes
# the Kafka publisher; the tests pass a list's append, so no broker is needed to run them.
Publish = Callable[[dict], object]


def create_app(*, classic_books_url: str, publish: Publish) -> FastAPI:
    app = FastAPI()

    @app.get("/BookOverflow/suggestion")
    def suggestion(email: Optional[str] = Query(default=None)):
        if not email:
            return JSONResponse({"message": "The email parameter is required"}, status_code=400)
        try:
            book = fetch_random_book(classic_books_url)
        except Exception as error:  # reported to the caller, as the .NET service does
            return JSONResponse({"message": str(error)}, status_code=500)
        publish({"email": email, "suggestion": book})
        return book

    return app
