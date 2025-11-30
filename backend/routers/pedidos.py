"""
Router de Pedidos - Endpoints para gestión de pedidos
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import random
from database import get_db
from models import Pedido as PedidoModel, Usuario as UsuarioModel, Conductor as ConductorModel
from schemas import (
    PedidoCreate, PedidoUpdate, PedidoResponse, 
    MensajeResponse, EstadisticasUsuario
)

router = APIRouter(
    prefix="/pedidos",
    tags=["Pedidos"]
)


def generar_numero_pedido(db: Session) -> str:
    """Genera un número único de pedido"""
    while True:
        numero = f"PED-{random.randint(100000, 999999)}"
        existe = db.query(PedidoModel).filter(PedidoModel.numero == numero).first()
        if not existe:
            return numero


import math

RESTAURANTE_LAT = -17.3938  # Catedral/Plaza Principal (Ejemplo Cochabamba)
RESTAURANTE_LNG = -66.1570

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calcula distancia en km entre dos puntos"""
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return float('inf')
        
    R = 6371  # Radio de la Tierra en km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2) * math.sin(dlat/2) + \
        math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * \
        math.sin(dlon/2) * math.sin(dlon/2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def asignar_conductor_cercano(db: Session, rechazados_ids: List[int] = []) -> Optional[ConductorModel]:
    """
    Asigna el conductor disponible más cercano al Restaurante.
    Ignora conductores en la lista de rechazados.
    """
    # 1. Obtener conductores disponibles
    conductores = db.query(ConductorModel).filter(
        ConductorModel.disponible == True,
        ConductorModel.latitud_actual.isnot(None),
        ConductorModel.longitud_actual.isnot(None)
    ).all()
    
    # 2. Filtrar los que ya rechazaron
    candidatos = [c for c in conductores if c.id not in rechazados_ids]
    
    if not candidatos:
        return None
    
    # 3. Calcular distancias al Restaurante
    candidatos_con_distancia = []
    for conductor in candidatos:
        dist = haversine_distance(
            RESTAURANTE_LAT, RESTAURANTE_LNG,
            conductor.latitud_actual, conductor.longitud_actual
        )
        candidatos_con_distancia.append((conductor, dist))
    
    # 4. Ordenar por cercanía (menor distancia primero)
    candidatos_con_distancia.sort(key=lambda x: x[1])
    
    # 5. Retornar el más cercano
    if candidatos_con_distancia:
        return candidatos_con_distancia[0][0]
    
    return None


def obtener_o_crear_usuario(db: Session, telegram_id: str, nombre: str = None, username: str = None) -> UsuarioModel:
    """Obtiene un usuario existente o crea uno nuevo"""
    usuario = db.query(UsuarioModel).filter(UsuarioModel.telegram_id == telegram_id).first()
    
    if not usuario:
        usuario = UsuarioModel(
            telegram_id=telegram_id,
            nombre=nombre,
            username=username
        )
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
    
    return usuario


@router.post("/", response_model=PedidoResponse, status_code=201)
def crear_pedido(pedido: PedidoCreate, db: Session = Depends(get_db)):
    """
    Crea un nuevo pedido.
    
    - Genera número de pedido único
    - Asigna conductor automáticamente
    - Guarda en base de datos
    """
    # Obtener o crear usuario
    usuario = obtener_o_crear_usuario(db, pedido.telegram_id)
    
    # Generar número de pedido
    numero_pedido = generar_numero_pedido(db)
    
    # Asignar conductor
    conductor = asignar_conductor_cercano(db, rechazados_ids=[])
    
    # Convertir items a dict para JSON
    items_dict = [item.dict() for item in pedido.items]
    
    # Crear pedido
    nuevo_pedido = PedidoModel(
        numero=numero_pedido,
        usuario_id=usuario.id,
        conductor_id=conductor.id if conductor else None,
        items=items_dict,
        total=pedido.total,
        estado="confirmado",
        metodo_pago=pedido.metodo_pago,
        direccion=pedido.direccion,
        latitud=pedido.latitud,
        longitud=pedido.longitud,
        observaciones=pedido.observaciones,
        fecha_confirmacion=datetime.utcnow()
    )
    
    db.add(nuevo_pedido)
    db.commit()
    db.refresh(nuevo_pedido)
    
    # Cargar relaciones
    db.refresh(nuevo_pedido, ['conductor'])
    
    return nuevo_pedido


@router.get("/", response_model=List[PedidoResponse])
def listar_pedidos(
    telegram_id: Optional[str] = Query(None, description="Filtrar por usuario"),
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Lista pedidos con filtros opcionales.
    """
    query = db.query(PedidoModel)
    
    if telegram_id:
        usuario = db.query(UsuarioModel).filter(UsuarioModel.telegram_id == telegram_id).first()
        if usuario:
            query = query.filter(PedidoModel.usuario_id == usuario.id)
    
    if estado:
        query = query.filter(PedidoModel.estado == estado)
    
    pedidos = query.order_by(PedidoModel.fecha_creacion.desc()).offset(skip).limit(limit).all()
    
    # Cargar relaciones
    for pedido in pedidos:
        db.refresh(pedido, ['conductor'])
    
    return pedidos


@router.get("/{numero_pedido}", response_model=PedidoResponse)
def obtener_pedido(numero_pedido: str, db: Session = Depends(get_db)):
    """
    Obtiene un pedido específico por su número.
    """
    pedido = db.query(PedidoModel).filter(PedidoModel.numero == numero_pedido).first()
    
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    
    # Cargar relaciones
    db.refresh(pedido, ['conductor'])
    
    return pedido


@router.put("/{numero_pedido}", response_model=PedidoResponse)
def actualizar_pedido(
    numero_pedido: str,
    pedido_update: PedidoUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualiza el estado u otros campos de un pedido.
    Usado principalmente por la app del conductor.
    """
    pedido = db.query(PedidoModel).filter(PedidoModel.numero == numero_pedido).first()
    
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    
    # Actualizar campos
    for key, value in pedido_update.dict(exclude_unset=True).items():
        setattr(pedido, key, value)
    
    # Si el estado cambió a entregado, actualizar fecha
    if pedido_update.estado == "entregado":
        pedido.fecha_entrega = datetime.utcnow()
    
    db.commit()
    db.refresh(pedido)
    db.refresh(pedido, ['conductor'])
    
    return pedido


@router.delete("/{numero_pedido}")
def cancelar_pedido(numero_pedido: str, db: Session = Depends(get_db)):
    """
    Cancela un pedido (solo si no está en camino o entregado).
    """
    pedido = db.query(PedidoModel).filter(PedidoModel.numero == numero_pedido).first()
    
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    
    if pedido.estado in ["en_camino", "cerca", "entregado"]:
        raise HTTPException(
            status_code=400, 
            detail="No se puede cancelar un pedido en camino o entregado"
        )
    
    pedido.estado = "cancelado"
    db.commit()
    
    return {"mensaje": "Pedido cancelado exitosamente"}


@router.get("/usuario/{telegram_id}/estadisticas", response_model=EstadisticasUsuario)
def obtener_estadisticas_usuario(telegram_id: str, db: Session = Depends(get_db)):
    """
    Obtiene estadísticas del usuario.
    """
    usuario = db.query(UsuarioModel).filter(UsuarioModel.telegram_id == telegram_id).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    pedidos = db.query(PedidoModel).filter(PedidoModel.usuario_id == usuario.id).all()
    
    total_pedidos = len(pedidos)
    total_gastado = sum(p.total for p in pedidos)
    pedidos_activos = len([p for p in pedidos if p.estado not in ["entregado", "cancelado"]])
    
    calificaciones = [p.calificacion for p in pedidos if p.calificacion]
    calificacion_promedio = sum(calificaciones) / len(calificaciones) if calificaciones else None
    
    return EstadisticasUsuario(
        total_pedidos=total_pedidos,
        total_gastado=total_gastado,
        pedidos_activos=pedidos_activos,
        calificacion_promedio=calificacion_promedio
    )


@router.get("/usuario/{telegram_id}/activos", response_model=List[PedidoResponse])
def obtener_pedidos_activos(telegram_id: str, db: Session = Depends(get_db)):
    """
    Obtiene los pedidos activos de un usuario.
    """
    usuario = db.query(UsuarioModel).filter(UsuarioModel.telegram_id == telegram_id).first()
    
    if not usuario:
        return []
    
    pedidos = db.query(PedidoModel).filter(
        PedidoModel.usuario_id == usuario.id,
        PedidoModel.estado.notin_(["entregado", "cancelado"])
    ).order_by(PedidoModel.fecha_creacion.desc()).all()
    
    for pedido in pedidos:
        db.refresh(pedido, ['conductor'])
    
    return pedidos


@router.post("/{numero_pedido}/rechazar")
def rechazar_pedido(numero_pedido: str, conductor_id: int, db: Session = Depends(get_db)):
    """
    El conductor rechaza el pedido.
    Se busca inmediatamente otro conductor cercano.
    """
    pedido = db.query(PedidoModel).filter(PedidoModel.numero == numero_pedido).first()
    
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
        
    # 1. Agregar a lista de rechazados
    rechazados = list(pedido.conductores_rechazados) if pedido.conductores_rechazados else []
    if conductor_id not in rechazados:
        rechazados.append(conductor_id)
        pedido.conductores_rechazados = rechazados
    
    # 2. Desasignar conductor actual
    pedido.conductor_id = None
    pedido.estado = "buscando_conductor"
    
    # 3. Buscar nuevo conductor
    nuevo_conductor = asignar_conductor_cercano(db, rechazados_ids=rechazados)
    
    if nuevo_conductor:
        pedido.conductor_id = nuevo_conductor.id
        pedido.estado = "confirmado" # O "asignado"
        mensaje = f"Reasignado a {nuevo_conductor.nombre}"
    else:
        mensaje = "No hay más conductores disponibles"
    
    db.commit()
    db.refresh(pedido)
    
    return {"mensaje": "Pedido rechazado", "reasignacion": mensaje}