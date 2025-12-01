"""
Seeder de Conductores - Carga conductores iniciales
Ejecutar: python seeders/conductores_seeder.py
"""

import sys
import os

# Agregar el directorio padre al path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models import Conductor


def seed_conductores():
    """Carga conductores iniciales en la base de datos"""
    
    db = SessionLocal()
    
    # Verificar si ya hay conductores
    count = db.query(Conductor).count()
    if count > 0:
        print(f"⚠️  Ya existen {count} conductores en la base de datos.")
        respuesta = input("¿Deseas eliminarlos y cargar nuevos? (s/n): ")
        if respuesta.lower() != 's':
            print("❌ Operación cancelada.")
            return
        
        # Eliminar conductores existentes
        db.query(Conductor).delete()
        db.commit()
        print("✅ Conductores anteriores eliminados.")
    
    # Lista de conductores a cargar
    # NOTA: Todos deben tener email y password_hash obligatorios
    conductores = [
        Conductor(
            email="carlos@conductor.com",
            password_hash=Conductor.hash_password("password123"),
            nombre="Carlos Rodríguez",
            vehiculo="Moto Honda 🏍️",
            placa="ABC-123",
            telefono="+591 7654-3210",
            calificacion=4.9,
            total_entregas=156,
            disponible=True,
            latitud_actual=-17.3935,
            longitud_actual=-66.1570
        ),
        Conductor(
            email="maria@conductor.com",
            password_hash=Conductor.hash_password("password123"),
            nombre="María García",
            vehiculo="Auto Toyota 🚗",
            placa="XYZ-789",
            telefono="+591 7123-4567",
            calificacion=4.8,
            total_entregas=203,
            disponible=True,
            latitud_actual=-17.3850,
            longitud_actual=-66.1560
        ),
        Conductor(
            email="juan@conductor.com",
            password_hash=Conductor.hash_password("password123"),
            nombre="Juan Pérez",
            vehiculo="Moto Yamaha 🏍️",
            placa="DEF-456",
            telefono="+591 7890-1234",
            calificacion=4.7,
            total_entregas=178,
            disponible=True,
            latitud_actual=-17.3920,
            longitud_actual=-66.1590
        ),
        Conductor(
            email="ana@conductor.com",
            password_hash=Conductor.hash_password("password123"),
            nombre="Ana López",
            vehiculo="Bicicleta 🚴",
            placa="N/A",
            telefono="+591 7234-5678",
            calificacion=5.0,
            total_entregas=89,
            disponible=True,
            latitud_actual=-17.3900,
            longitud_actual=-66.1580
        ),
        Conductor(
            email="pedro@conductor.com",
            password_hash=Conductor.hash_password("password123"),
            nombre="Pedro Martínez",
            vehiculo="Moto Suzuki 🏍️",
            placa="GHI-789",
            telefono="+591 7345-6789",
            calificacion=4.6,
            total_entregas=142,
            disponible=True,
            latitud_actual=-17.3880,
            longitud_actual=-66.1550
        ),
    ]
    
    # Agregar conductores a la sesión
    for conductor in conductores:
        db.add(conductor)
    
    # Guardar en la base de datos
    try:
        db.commit()
        print(f"\n✅ ¡Conductores cargados exitosamente!")
        print(f"🚗 Total de conductores: {len(conductores)}")
        print("\n👥 CONDUCTORES CARGADOS:\n")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        
        for cond in conductores:
            disponibilidad = "✅ Disponible" if cond.disponible else "❌ No disponible"
            print(f"{cond.nombre:<20} | {cond.email:<25} | ⭐ {cond.calificacion}")
        
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error al cargar conductores: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🌱 SEEDER DE CONDUCTORES - RESTAURANTE")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
    
    seed_conductores()
    
    print("✅ Proceso completado.")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")