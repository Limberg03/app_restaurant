"""
Modelos de la base de datos (SQLAlchemy ORM)
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from passlib.context import CryptContext
from datetime import datetime
from database import Base


class Producto(Base):
    """Modelo de Producto del menú"""
    __tablename__ = "productos"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    precio = Column(Float, nullable=False)
    emoji = Column(String(10), nullable=True)
    categoria = Column(String(50), nullable=True)  # comidas, bebidas, postres
    descripcion = Column(String(255), nullable=True)
    disponible = Column(Boolean, default=True)
    imagen_url = Column(String(255), nullable=True)
    
    def __repr__(self):
        return f"<Producto {self.nombre}>"


class Usuario(Base):
    """Modelo de Usuario/Cliente"""
    __tablename__ = "usuarios"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(String(50), unique=True, nullable=False, index=True)
    nombre = Column(String(100), nullable=True)
    username = Column(String(100), nullable=True)
    telefono = Column(String(20), nullable=True)
    fecha_registro = Column(DateTime, default=datetime.utcnow)
    
    # Relación con pedidos
    pedidos = relationship("Pedido", back_populates="usuario")
    
    def __repr__(self):
        return f"<Usuario {self.telegram_id}>"


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Conductor(Base):
    __tablename__ = "conductores"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # ✅ Autenticación
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Datos del conductor
    nombre = Column(String(100), nullable=False)
    vehiculo = Column(String(100), nullable=False)
    placa = Column(String(20), nullable=False)
    telefono = Column(String(20), nullable=True)
    calificacion = Column(Float, default=5.0)
    total_entregas = Column(Integer, default=0)
    disponible = Column(Boolean, default=True)
    latitud_actual = Column(Float, nullable=True)
    longitud_actual = Column(Float, nullable=True)
    
    def verify_password(self, password: str) -> bool:
        """Verifica la contraseña"""
        return pwd_context.verify(password, self.password_hash)
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hashea la contraseña"""
        return pwd_context.hash(password)
    
    # Relación con pedidos
    pedidos = relationship("Pedido", back_populates="conductor")
    
    def __repr__(self):
        return f"<Conductor {self.nombre}>"


class Pedido(Base):
    """Modelo de Pedido"""
    __tablename__ = "pedidos"
    
    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(20), unique=True, nullable=False, index=True)
    
    # Foreign Keys
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    conductor_id = Column(Integer, ForeignKey("conductores.id"), nullable=True)
    
    # Información del pedido
    items = Column(JSON, nullable=False)  # Lista de productos con cantidades
    total = Column(Float, nullable=False)
    
    # Estado del pedido
    estado = Column(String(50), default="nuevo")  
    # Estados: nuevo, confirmado, preparando, listo, en_camino, cerca, entregado, cancelado
    
    # Lógica de asignación
    conductores_rechazados = Column(JSON, default=list)  # Lista de IDs de conductores que rechazaron
    
    # Pago
    metodo_pago = Column(String(50), nullable=True)  # qr, efectivo, tarjeta
    pago_verificado = Column(Boolean, default=False)
    
    # Ubicación de entrega
    direccion = Column(Text, nullable=True)
    latitud = Column(Float, nullable=True)
    longitud = Column(Float, nullable=True)
    
    # Observaciones generales
    observaciones = Column(Text, nullable=True)
    
    # Calificación
    calificacion = Column(Integer, nullable=True)  # 1-5 estrellas
    comentario_calificacion = Column(Text, nullable=True)
    
    # Fechas
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    fecha_confirmacion = Column(DateTime, nullable=True)
    fecha_entrega = Column(DateTime, nullable=True)
    
    # Relaciones
    usuario = relationship("Usuario", back_populates="pedidos")
    conductor = relationship("Conductor", back_populates="pedidos")
    
    def __repr__(self):
        return f"<Pedido {self.numero}>"


class Calificacion(Base):
    """Modelo de Calificación (opcional, puede estar en Pedido)"""
    __tablename__ = "calificaciones"
    
    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    conductor_id = Column(Integer, ForeignKey("conductores.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    
    calificacion = Column(Integer, nullable=False)  # 1-5
    comentario = Column(Text, nullable=True)
    fecha = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Calificacion {self.calificacion}/5>"