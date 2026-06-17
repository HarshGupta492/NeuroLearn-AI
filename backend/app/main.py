# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.auth import router as auth_router
from app.routers.sessions import router as session_router
from app.websocket.router import router as ws_router

app = FastAPI(
    title="NeuroLearn AI",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"],
)

app.include_router(
    session_router,
    prefix="/sessions",
    tags=["Sessions"],
)

app.include_router(ws_router)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "NeuroLearn AI",
    }


@app.get("/")
async def root():
    return {
        "message":
        "NeuroLearn AI Backend Running"
    }