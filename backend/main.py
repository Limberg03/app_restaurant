"""
Aplicación principal de FastAPI - Backend del Sistema de Restaurante
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import productos, pedidos, conductores

# Crear las tablas en la base de datos
Base.metadata.create_all(bind=engine)

# Crear la aplicación FastAPI
app = FastAPI(
    title="API Restaurante - Sistema de Pedidos",
    description="Backend para bot de Telegram y app de conductores",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS (permitir peticiones desde cualquier origen)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(productos.router)
app.include_router(pedidos.router)
app.include_router(conductores.router)


@app.get("/")
def root():
    """Endpoint raíz - Información de la API"""
    return {
        "mensaje": "API Restaurante - Sistema de Pedidos y Entregas",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "productos": "/productos",
            "pedidos": "/pedidos",
            "conductores": "/conductores"
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "mensaje": "API funcionando correctamente"}


@app.get("/info")
def info():
    """Información general del sistema"""
    return {
        "nombre": "Sistema de Restaurante",
        "version": "1.0.0",
        "componentes": {
            "backend": "FastAPI",
            "base_datos": "PostgreSQL",
            "bot": "python-telegram-bot",
            "app_conductor": "Flutter (próximamente)"
        },
        "características": [
            "Gestión de productos",
            "Creación y seguimiento de pedidos",
            "Asignación automática de conductores",
            "Sistema de calificaciones",
            "Tracking en tiempo real"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)