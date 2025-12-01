"""
Router de Conductores - Endpoints para gestión de conductores
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import Conductor as ConductorModel, Pedido as PedidoModel
from schemas import Conductor, ConductorCreate, ConductorUpdate, LoginRequest, LoginResponse

router = APIRouter(
    prefix="/conductores",
    tags=["Conductores"]
)


@router.post("/login", response_model=LoginResponse)
def login_conductor(credentials: LoginRequest, db: Session = Depends(get_db)):
    """Login de conductor"""
    # CORRECCIÓN: Usar ConductorModel
    conductor = db.query(ConductorModel).filter(
        ConductorModel.email == credentials.email
    ).first()
    
    if not conductor:
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")
    
    if not conductor.verify_password(credentials.password):
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")
    
    return {
        "success": True,
        "mensaje": "Login exitoso",
        "conductor": conductor
    }


@router.get("/", response_model=List[Conductor])
def listar_conductores(
    disponible: Optional[bool] = Query(None, description="Filtrar por disponibilidad"),
    db: Session = Depends(get_db)
):
    """
    Lista todos los conductores.
    """
    query = db.query(ConductorModel)
    
    if disponible is not None:
        query = query.filter(ConductorModel.disponible == disponible)
    
    conductores = query.all()
    return conductores


@router.get("/{conductor_id}", response_model=Conductor)
def obtener_conductor(conductor_id: int, db: Session = Depends(get_db)):
    """
    Obtiene un conductor específico por ID.
    """
    conductor = db.query(ConductorModel).filter(ConductorModel.id == conductor_id).first()
    
    if not conductor:
        raise HTTPException(status_code=404, detail="Conductor no encontrado")
    
    return conductor


@router.post("/", response_model=Conductor, status_code=201)
def crear_conductor(conductor: ConductorCreate, db: Session = Depends(get_db)):
    """
    Crea un nuevo conductor.
    """
    nuevo_conductor = ConductorModel(**conductor.dict())
    db.add(nuevo_conductor)
    db.commit()
    db.refresh(nuevo_conductor)
    return nuevo_conductor


@router.put("/{conductor_id}", response_model=Conductor)
def actualizar_conductor(
    conductor_id: int,
    conductor_update: ConductorUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualiza la información de un conductor.
    Usado principalmente para actualizar ubicación y disponibilidad.
    """
    conductor = db.query(ConductorModel).filter(ConductorModel.id == conductor_id).first()
    
    if not conductor:
        raise HTTPException(status_code=404, detail="Conductor no encontrado")
    
    for key, value in conductor_update.dict(exclude_unset=True).items():
        setattr(conductor, key, value)
    
    db.commit()
    db.refresh(conductor)
    return conductor


@router.get("/{conductor_id}/pedidos", response_model=List[dict])
def obtener_pedidos_conductor(
    conductor_id: int,
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    db: Session = Depends(get_db)
):
    """
    Obtiene los pedidos asignados a un conductor.
    """
    conductor = db.query(ConductorModel).filter(ConductorModel.id == conductor_id).first()
    
    if not conductor:
        raise HTTPException(status_code=404, detail="Conductor no encontrado")
    
    query = db.query(PedidoModel).filter(PedidoModel.conductor_id == conductor_id)
    
    if estado:
        query = query.filter(PedidoModel.estado == estado)
    
    pedidos = query.order_by(PedidoModel.fecha_creacion.desc()).all()
    
    return [
        {
            "id": p.id,
            "numero": p.numero,
            "estado": p.estado,
            "total": p.total,
            "direccion": p.direccion,
            "items": p.items,
            "fecha_creacion": p.fecha_creacion
        }
        for p in pedidos
    ]


@router.get("/{conductor_id}/estadisticas")
def obtener_estadisticas_conductor(conductor_id: int, db: Session = Depends(get_db)):
    """
    Obtiene estadísticas del conductor.
    """
    conductor = db.query(ConductorModel).filter(ConductorModel.id == conductor_id).first()
    
    if not conductor:
        raise HTTPException(status_code=404, detail="Conductor no encontrado")
    
    pedidos = db.query(PedidoModel).filter(PedidoModel.conductor_id == conductor_id).all()
    
    pedidos_completados = [p for p in pedidos if p.estado == "entregado"]
    total_entregas = len(pedidos_completados)
    total_ganancias = sum(p.total * 0.15 for p in pedidos_completados)  # 15% comisión
    
    calificaciones = [p.calificacion for p in pedidos if p.calificacion]
    calificacion_promedio = sum(calificaciones) / len(calificaciones) if calificaciones else conductor.calificacion
    
    return {
        "conductor_id": conductor_id,
        "nombre": conductor.nombre,
        "total_entregas": total_entregas,
        "total_ganancias": round(total_ganancias, 2),
        "calificacion_promedio": round(calificacion_promedio, 2),
        "pedidos_activos": len([p for p in pedidos if p.estado not in ["entregado", "cancelado"]])
    }