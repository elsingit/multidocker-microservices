from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse


app = FastAPI()

LOG_FILE = Path("/app/data/log.txt")


def get_next_counter() -> int:
    if not LOG_FILE.exists():
        return 1

    lines = LOG_FILE.read_text().splitlines()

    return len(lines) + 1


@app.get("/", response_class=PlainTextResponse)
def root():
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    counter = get_next_counter()

    timestamp = (
        datetime.now(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z")
    )

    log_entry = f"{counter},{timestamp}"

    with LOG_FILE.open("a") as file:
        file.write(log_entry + "\n")

    return log_entry


@app.get("/log", response_class=PlainTextResponse)
def get_log():
    if not LOG_FILE.exists():
        return ""

    return LOG_FILE.read_text()


@app.post("/clear", response_class=PlainTextResponse)
def clear_log():
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    LOG_FILE.write_text("")

    return "cleared"