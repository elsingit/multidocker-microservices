from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "API service"}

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