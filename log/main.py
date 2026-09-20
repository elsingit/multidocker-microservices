from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Log service"}

@app.post("/logs")
def create_log(message: str):
    print(f"LOG: {message}")
    return {"status": "logged"}