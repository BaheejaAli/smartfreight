from fastapi import FastAPI

app = FastAPI(title="SmartFreight Identity", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}