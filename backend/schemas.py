"""
Schemas Pydantic para validación de datos en la API
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime






# ========== SCHEMAS DE PRODUCTO ==========

class ProductoBase(BaseModel):
    nombre: str
    precio: float
    emoji: Optional[str] = None
    categoria: Optional[str] = None
    descripcion: Optional[str] = None
    disponible: bool = True
    imagen_url: Optional[str] = None


class ProductoCreate(ProductoBase):
    pass


class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    precio: Optional[float] = None
    emoji: Optional[str] = None
    categoria: Optional[str] = None
    descripcion: Optional[str] = None
    disponible: Optional[bool] = None
    imagen_url: Optional[str] = None


class Producto(ProductoBase):
    id: int
    
    class Config:
        from_attributes = True


# ========== SCHEMAS DE USUARIO ==========

class UsuarioBase(BaseModel):
    telegram_id: str
    nombre: Optional[str] = None
    username: Optional[str] = None
    telefono: Optional[str] = None


class UsuarioCreate(UsuarioBase):
    pass


class Usuario(UsuarioBase):
    id: int
    fecha_registro: datetime
    
    class Config:
        from_attributes = True


# ========== SCHEMAS DE CONDUCTOR ==========

class ConductorBase(BaseModel):
    nombre: str
    vehiculo: str
    placa: str
    telefono: Optional[str] = None
    calificacion: float = 5.0
    total_entregas: int = 0
    disponible: bool = True
    latitud_actual: Optional[float] = None
    longitud_actual: Optional[float] = None


class ConductorCreate(ConductorBase):
    pass


class ConductorUpdate(BaseModel):
    disponible: Optional[bool] = None
    latitud_actual: Optional[float] = None
    longitud_actual: Optional[float] = None


class Conductor(ConductorBase):
    id: int
    
    class Config:
        from_attributes = True


# ========== SCHEMAS DE PEDIDO ==========

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    success: bool
    mensaje: str
    conductor: Conductor


class ItemPedido(BaseModel):
    """Item individual del pedido"""
    producto: str
    emoji: str
    precio_unitario: float
    cantidad: int
    subtotal: float
    observaciones: Optional[str] = "Sin observaciones"


class PedidoBase(BaseModel):
    items: List[ItemPedido]
    total: float
    metodo_pago: Optional[str] = None
    direccion: Optional[str] = None
    latitud: Optional[float] = None
    longitud: Optional[float] = None
    observaciones: Optional[str] = None


class PedidoCreate(PedidoBase):
    telegram_id: str  # Para identificar al usuario


class PedidoUpdate(BaseModel):
    estado: Optional[str] = None
    estado_delivery: Optional[str] = None
    conductor_id: Optional[int] = None
    pago_verificado: Optional[bool] = None
    calificacion: Optional[int] = None
    comentario_calificacion: Optional[str] = None


class PedidoResponse(BaseModel):
    id: int
    numero: str
    items: List[ItemPedido]
    total: float
    estado: str
    metodo_pago: Optional[str]
    direccion: Optional[str]
    fecha_creacion: datetime
    usuario_id: int
    conductor_id: Optional[int]
    conductor: Optional[Conductor] = None
    
    class Config:
        from_attributes = True


# ========== SCHEMAS DE CALIFICACION ==========

class CalificacionCreate(BaseModel):
    pedido_numero: str
    calificacion: int = Field(..., ge=1, le=5)
    comentario: Optional[str] = None


class CalificacionResponse(BaseModel):
    id: int
    pedido_id: int
    calificacion: int
    comentario: Optional[str]
    fecha: datetime
    
    class Config:
        from_attributes = True


# ========== SCHEMAS DE RESPUESTA ==========

class MensajeResponse(BaseModel):
    """Respuesta genérica con mensaje"""
    mensaje: str
    datos: Optional[dict] = None


class EstadisticasUsuario(BaseModel):
    """Estadísticas del usuario"""
    total_pedidos: int
    total_gastado: float
    pedidos_activos: int
    calificacion_promedio: Optional[float]