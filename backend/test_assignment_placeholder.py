import requests
import random

API_URL = "http://localhost:8000"

def test_assignment():
    print("--- INICIANDO PRUEBA DE ASIGNACIÓN ---")
    
    # 1. Crear 2 Conductores
    # Conductor A: Muy cerca de la Catedral (-17.3938, -66.1570)
    # Conductor B: Lejos
    
    c1_data = {
        "nombre": "Conductor Cerca",
        "vehiculo": "Moto Roja",
        "placa": "111-AAA",
        "email": f"cerca{random.randint(1,1000)}@test.com",
        "password": "123",
        "latitud_actual": -17.3940, # Muy cerca
        "longitud_actual": -66.1572
    }
    
    c2_data = {
        "nombre": "Conductor Lejos",
        "vehiculo": "Moto Azul",
        "placa": "222-BBB",
        "email": f"lejos{random.randint(1,1000)}@test.com",
        "password": "123",
        "latitud_actual": -17.4500, # Lejos
        "longitud_actual": -66.2000
    }
    
    # Registrar conductores (Asumimos que existe endpoint o lo hacemos directo en DB si no hay endpoint publico)
    # Por simplicidad, asumiremos que ya existen o usamos un endpoint de registro si existiera.
    # Al no haber endpoint de registro en el router 'conductores' visible, 
    # vamos a asumir que la prueba debe hacerse con datos existentes o crear un script que inserte en DB.
    # PERO, como soy el desarrollador, voy a crear un pequeño script que use la session de DB directamente para insertar.
    pass

if __name__ == "__main__":
    # Para probar esto necesitamos que el servidor esté corriendo.
    # Mejor creo un script que importe las funciones y pruebe la lógica directamente sin HTTP.
    pass
