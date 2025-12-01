from database import engine, Base
from sqlalchemy import text
from models import Conductor

def fix_schema():
    print("--- ARREGLANDO ESQUEMA DE BASE DE DATOS ---")
    print("Eliminando tabla 'conductores' antigua (CASCADE)...")
    
    with engine.connect() as connection:
        connection.execute(text("DROP TABLE IF EXISTS conductores CASCADE"))
        connection.commit()
    
    print("Creando tabla 'conductores' nueva...")
    Base.metadata.create_all(bind=engine)
    
    print("¡Esquema actualizado correctamente!")

if __name__ == "__main__":
    fix_schema()
