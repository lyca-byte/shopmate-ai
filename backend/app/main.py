
from fastapi import FastAPI

app = FastAPI(
    title="ShopMate AI API",
    description="AI-powered product recommendation API",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "ShopMate AI API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
