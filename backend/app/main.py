"""Punto de entrada de la API FastAPI."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.routers import router
from app.adapters.in_memory_repo import InMemoryRepository

app = FastAPI(title="PULSO 2030 API", version="0.1.0")

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

# Inicializacion del repositorio (Singleton para toda la app)
app.state.repo = InMemoryRepository()

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "pulso2030-api"}

app.include_router(router, prefix="/v1")
