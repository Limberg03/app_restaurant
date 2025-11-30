"""
Seeder de Productos - Carga datos iniciales en la tabla de productos
Ejecutar: python seeders/productos_seeder.py
"""

import sys
import os

# Agregar el directorio padre al path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models import Producto


def seed_productos():
    """Carga productos iniciales en la base de datos"""
    
    db = SessionLocal()
    
    # Verificar si ya hay productos
    count = db.query(Producto).count()
    if count > 0:
        print(f"⚠️  Ya existen {count} productos en la base de datos.")
        respuesta = input("¿Deseas eliminarlos y cargar nuevos? (s/n): ")
        if respuesta.lower() != 's':
            print("❌ Operación cancelada.")
            return
        
        # Eliminar productos existentes
        db.query(Producto).delete()
        db.commit()
        print("✅ Productos anteriores eliminados.")
    
    # Lista de productos a cargar
    productos = [
        Producto(
            nombre="Hamburguesa Clásica",
            precio=35.0,
            emoji="🍔",
            categoria="comidas",
            descripcion="Carne de res, lechuga, tomate, queso cheddar y salsa especial",
            disponible=True
        ),
        Producto(
            nombre="Pizza Margarita",
            precio=45.0,
            emoji="🍕",
            categoria="comidas",
            descripcion="Salsa de tomate, mozzarella fresca y albahaca",
            disponible=True
        ),
        Producto(
            nombre="Ensalada César",
            precio=30.0,
            emoji="🥗",
            categoria="comidas",
            descripcion="Lechuga romana, pollo a la parrilla, crutones, queso parmesano",
            disponible=True
        ),
        Producto(
            nombre="Pasta Alfredo",
            precio=40.0,
            emoji="🍝",
            categoria="comidas",
            descripcion="Pasta fresca con salsa cremosa de queso y especias",
            disponible=True
        ),
        Producto(
            nombre="Papas Fritas",
            precio=20.0,
            emoji="🍟",
            categoria="acompañamientos",
            descripcion="Papas fritas crujientes con sal marina",
            disponible=True
        ),
        Producto(
            nombre="Alitas de Pollo",
            precio=38.0,
            emoji="🍗",
            categoria="comidas",
            descripcion="8 piezas de alitas con salsa BBQ o picante",
            disponible=True
        ),
        Producto(
            nombre="Refresco",
            precio=10.0,
            emoji="🥤",
            categoria="bebidas",
            descripcion="Bebida gaseosa 500ml (Coca-Cola, Sprite, Fanta)",
            disponible=True
        ),
        Producto(
            nombre="Agua Mineral",
            precio=8.0,
            emoji="💧",
            categoria="bebidas",
            descripcion="Agua mineral natural 500ml",
            disponible=True
        ),
        Producto(
            nombre="Jugo Natural",
            precio=12.0,
            emoji="🧃",
            categoria="bebidas",
            descripcion="Jugo natural de frutas (naranja, papaya, piña)",
            disponible=True
        ),
        Producto(
            nombre="Helado",
            precio=15.0,
            emoji="🍨",
            categoria="postres",
            descripcion="Helado cremoso de vainilla, chocolate o fresa",
            disponible=True
        ),
    ]
    
    # Agregar productos a la sesión
    for producto in productos:
        db.add(producto)
    
    # Guardar en la base de datos
    try:
        db.commit()
        print(f"\n✅ ¡Productos cargados exitosamente!")
        print(f"📊 Total de productos: {len(productos)}")
        print("\n📋 PRODUCTOS CARGADOS:\n")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        
        for prod in productos:
            print(f"{prod.emoji} {prod.nombre:<25} | Bs. {prod.precio:>6.2f} | {prod.categoria}")
        
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error al cargar productos: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🌱 SEEDER DE PRODUCTOS - RESTAURANTE")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
    
    seed_productos()
    
    print("✅ Proceso completado.")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")