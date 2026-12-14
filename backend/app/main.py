from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import chat, conversations
from app.api.routes.products import router as products_router

app = FastAPI(
    title="ShopMate AI API",
    description="AI-powered product recommendation API",
    version="1.0.0"
)

# CORS configuration for local frontend development.
origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Product routes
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

# Chat routes
app.include_router(
    chat.router,
    prefix="/api/v1",
)

# Conversation routes
app.include_router(
    conversations.router,
    prefix="/api/v1",
)