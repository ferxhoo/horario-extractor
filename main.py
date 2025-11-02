from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.database.connection import init_db
from app.api.endpoints import estudiantes, horarios


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    # Startup
    await init_db()
    
    # Crear directorio de uploads si no existe
    os.makedirs("uploads", exist_ok=True)
    
    print("✅ Base de datos inicializada")
    print("✅ Directorio de uploads creado")
    
    yield
    
    # Shutdown
    print("👋 Apagando aplicación...")


app = FastAPI(
    title=settings.APP_NAME,
    description=settings.API_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(estudiantes.router, prefix=settings.API_V1_PREFIX)
app.include_router(horarios.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    """Endpoint raíz de la API"""
    return {
        "mensaje": "API de Gestión de Horarios Estudiantiles",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """Verificación de salud de la API"""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD
    )