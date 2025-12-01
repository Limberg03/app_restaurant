from database import engine, Base
from sqlalchemy import text
# Importar todos los modelos para que SQLAlchemy los reconozca en el create_all
from models import Producto, Usuario, Conductor, Pedido, Calificacion

def reset_database():
    print("--- REINICIANDO BASE DE DATOS COMPLETA ---")
    
    print("1. Eliminando todas las tablas (CASCADE)...")
    with engine.connect() as connection:
        # Deshabilitar triggers o checks si fuera necesario, pero CASCADE suele ser suficiente
        connection.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public;"))
        connection.commit()
    
    print("2. Creando todas las tablas desde cero...")
    Base.metadata.create_all(bind=engine)
    
    print("¡Base de datos reiniciada correctamente!")

if __name__ == "__main__":
    reset_database()
