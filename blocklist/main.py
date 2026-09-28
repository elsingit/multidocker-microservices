from datetime import datetime, timezone
import os

import psycopg
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse


app = FastAPI()

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_DB = os.getenv("POSTGRES_DB", "blocklist")
POSTGRES_USER = os.getenv("POSTGRES_USER", "blocklist")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "blocklist-password")


def get_connection():
    return psycopg.connect(
        host=POSTGRES_HOST,
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
    )

#Database in SQL
def initialize_database():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS blocklist (
                    id SERIAL PRIMARY KEY,
                    ip_address TEXT NOT NULL,
                    path TEXT NOT NULL,
                    timestamp TIMESTAMPTZ NOT NULL
                )
                """
            )

        conn.commit()


@app.on_event("startup")
def startup():
    initialize_database()


@app.get("/")
def root():
    return {"message": "Blocklist service"}


@app.post("/blocklist", response_class=PlainTextResponse)
async def add_to_blocklist(request: Request):
    body = (await request.body()).decode("utf-8")

    try:
        ip_address, path = body.split(",", 1)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Expected body in format: ip_address,path",
        )

    ip_address = ip_address.strip()
    path = path.strip()

    if not ip_address or not path:
        raise HTTPException(
            status_code=400,
            detail="IP address and path must not be empty",
        )

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT COUNT(*)
                FROM blocklist
                WHERE ip_address = %s
                """,
                (ip_address,),
            )

            existing_count = cur.fetchone()[0]

            if existing_count < 2:
                timestamp = datetime.now(timezone.utc)

                cur.execute(
                    """
                    INSERT INTO blocklist
                        (ip_address, path, timestamp)
                    VALUES
                        (%s, %s, %s)
                    """,
                    (ip_address, path, timestamp),
                )

            cur.execute(
                """
                SELECT COUNT(*)
                FROM blocklist
                WHERE ip_address = %s
                """,
                (ip_address,),
            )

            new_count = cur.fetchone()[0]

        conn.commit()

    return "true" if new_count >= 2 else "false"


@app.get("/blocklist", response_class=PlainTextResponse)
def get_blocklist():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT ip_address, path, timestamp
                FROM blocklist
                WHERE ip_address IN (
                    SELECT ip_address
                    FROM blocklist
                    GROUP BY ip_address
                    HAVING COUNT(*) >= 2
                )
                ORDER BY ip_address ASC, timestamp ASC
                """
            )

            rows = cur.fetchall()

    lines = []

    for ip_address, path, timestamp in rows:
        timestamp_string = (
            timestamp.astimezone(timezone.utc)
            .isoformat()
            .replace("+00:00", "Z")
        )

        lines.append(
            f"{ip_address},{path},{timestamp_string}"
        )

    return "\n".join(lines)


@app.get("/isBlocked", response_class=PlainTextResponse)
def is_blocked(ip: str = Query(...)):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*)
                FROM blocklist
                WHERE ip_address = %s
                """,
                (ip,),
            )

            count = cur.fetchone()[0]

    return "true" if count >= 2 else "false"


@app.post("/clear", response_class=PlainTextResponse)
def clear_blocklist():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM blocklist")

        conn.commit()

    return "cleared"