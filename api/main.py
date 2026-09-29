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
        log_resp = await client.get(f"{LOG_SERVICE_URL}/")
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


@app.get("/blocklist")
async def get_blocklist():
    try:
        resp = await client.get(f"{BLOCKLIST_SERVICE_URL}/blocklist")
        resp.raise_for_status()
    except httpx.HTTPError:
        return Response(content="Bad Gateway", status_code=502)
 
    return Response(
        content=resp.text,
        media_type=resp.headers.get("content-type", "text/plain"),
        status_code=resp.status_code,
    )
 
 
@app.get("/clear")
async def clear_all():
    try:
        log_resp = await client.post(f"{LOG_SERVICE_URL}/clear")
        log_resp.raise_for_status()
        blocklist_resp = await client.post(f"{BLOCKLIST_SERVICE_URL}/clear")
        blocklist_resp.raise_for_status()
    except httpx.HTTPError:
        return Response(content="Bad Gateway", status_code=502)
 
    return Response(content="complete", media_type="text/plain", status_code=200)
 
 
# Catch-all defined last: FastAPI matches routes in declaration
# order, so the explicit GET routes above always win first.
@app.api_route("/{full_path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"])
async def catch_all(full_path: str, request: Request):
    ip = get_client_ip(request)
    body = f"{ip},/{full_path}"
 
    try:
        resp = await client.post(
            f"{BLOCKLIST_SERVICE_URL}/blocklist",
            content=body,
            headers={"content-type": "text/plain"},
        )
        resp.raise_for_status()
    except httpx.HTTPError:
        return Response(content="Bad Gateway", status_code=502)
 
    if resp.text.strip() == "true":
        return Response(status_code=404)
    return Response(status_code=401)