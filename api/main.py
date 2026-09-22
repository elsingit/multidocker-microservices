from fastapi import FastAPI, Request, Response
import httpx

app = FastAPI()

LOG_SERVICE_URL = "http://log:8000"
BLOCKLIST_SERVICE_URL = "http://blocklist:8000"

client = httpx.AsyncClient(timeout=5.0)

def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host

@app.get("/")
async def root(request: Request):
    ip = get_client_ip(request)

    try:
        blocklist_resp = await client.get(
            f"{BLOCKLIST_SERVICE_URL}/isBlocked", params={"ip": ip}
        )
        blocklist_resp.raise_for_status()
    except httpx.HTTPError:
        return Response(content="Bad Gateway", status_code=502)

    if blocklist_resp.text.strip() == "true":
        return Response(status_code=404)

    try:
        log_resp = await client.get("f{LOG_SERVICIE_URL}/")
        log_resp.raise_for_status()
    except httpx.HTTPError:
        return Response(content="Bad Gateway", status_code=502)

    return Response(
        content=log_resp.text,
        media_type=log_resp.headers.get("content-type", "text/plain"),
        status_code=log_resp.status_code,
    )

@app.get("/log")
async def get_log():
    try:
        resp = await client.get(f"{LOG_SERVICE_URL}/log")
        resp.raise_for_status()
    except httpx.HTTPError:
        return Response(content="Bad Gateway", status_code=502)

    return Response(
        content=resp.text,
        media_type=resp.headers.get("content-type", "text/plain"),
        status_code=resp.status_code,
    )

@app.post("/log")
def send_log(message: str):

    response = httpx.post(
        "http://log:8000/logs",
        json={
            "message": message,
            "level": "INFO"
        }
    )

    return {
        "status": "sent",
        "log_response": response.json()
        }