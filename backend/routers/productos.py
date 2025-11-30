"""
Router de Productos - Endpoints para gestión de productos del menú
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import Producto as ProductoModel
from schemas import Producto, ProductoCreate, ProductoUpdate

router = APIRouter(
    prefix="/productos",
    tags=["Productos"]
)


@router.get("/", response_model=List[Producto])
def listar_productos(
    categoria: Optional[str] = Query(None, description="Filtrar por categoría"),
    disponible: bool = Query(True, description="Solo productos disponibles"),
    db: Session = Depends(get_db)
):
    """
    Obtiene la lista de productos del menú.
    
    - **categoria**: Filtrar por categoría (comidas, bebidas, postres)
    - **disponible**: Solo productos disponibles (default: True)
    """
    query = db.query(ProductoModel)
    
    if categoria:
        query = query.filter(ProductoModel.categoria == categoria)
    
    if disponible:
        query = query.filter(ProductoModel.disponible == True)
    
    productos = query.all()
    return productos


@router.get("/{producto_id}", response_model=Producto)
def obtener_producto(producto_id: int, db: Session = Depends(get_db)):
    """
    Obtiene un producto específico por su ID.
    """
    producto = db.query(ProductoModel).filter(ProductoModel.id == producto_id).first()
    
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    return producto


@router.post("/", response_model=Producto, status_code=201)
def crear_producto(producto: ProductoCreate, db: Session = Depends(get_db)):
    """
    Crea un nuevo producto en el menú.
    (Opcional - para panel admin futuro)
    """
    nuevo_producto = ProductoModel(**producto.dict())
    db.add(nuevo_producto)
    db.commit()
    db.refresh(nuevo_producto)
    return nuevo_producto


@router.put("/{producto_id}", response_model=Producto)
def actualizar_producto(
    producto_id: int,
    producto: ProductoUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualiza un producto existente.
    (Opcional - para panel admin futuro)
    """
    db_producto = db.query(ProductoModel).filter(ProductoModel.id == producto_id).first()
    
    if not db_producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    # Actualizar solo los campos que vienen en el request
    for key, value in producto.dict(exclude_unset=True).items():
        setattr(db_producto, key, value)
    
    db.commit()
    db.refresh(db_producto)
    return db_producto


@router.delete("/{producto_id}")
def eliminar_producto(producto_id: int, db: Session = Depends(get_db)):
    """
    Elimina (soft delete) un producto.
    En realidad solo lo marca como no disponible.
    """
    db_producto = db.query(ProductoModel).filter(ProductoModel.id == producto_id).first()
    
    if not db_producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    # Soft delete - solo marcar como no disponible
    db_producto.disponible = False
    db.commit()
    
    return {"mensaje": "Producto eliminado (marcado como no disponible)"}


@router.get("/categorias/listar")
def listar_categorias(db: Session = Depends(get_db)):
    """
    Obtiene la lista de categorías disponibles.
    """
    categorias = db.query(ProductoModel.categoria).distinct().all()
    return {"categorias": [cat[0] for cat in categorias if cat[0]]}