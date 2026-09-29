from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse


app = FastAPI()

LOG_FILE = Path("/app/data/log.txt")

counter = 0

@app.get("/", response_class=PlainTextResponse)
def root():
    global counter

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    counter += 1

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
    global counter
    counter = 0
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    LOG_FILE.write_text("")

    return "cleared"