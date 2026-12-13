from app.api.routes import chat, conversations
from fastapi import FastAPI
from app.api.routes.products import router as products_router

app = FastAPI(
    title="ShopMate AI API",
    description="AI-powered product recommendation API",
    version="1.0.0"
)

app.include_router(
    products_router,
    prefix="/api/v1",
    tags=["Products"]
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

app.include_router(
    chat.router,
    prefix="/api/v1",
)

app.include_router(
    conversations.router,
    prefix="/api/v1",
)