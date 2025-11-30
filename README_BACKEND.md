# 🍽️ Sistema de Restaurante - Backend + Bot de Telegram

Sistema completo de pedidos y entregas con Bot de Telegram y Backend FastAPI conectado a PostgreSQL.

---

## 📋 CONTENIDO

- [Características](#características)
- [Tecnologías](#tecnologías)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Uso](#uso)
- [API Endpoints](#api-endpoints)
- [Bot - 8 Pantallas](#bot---8-pantallas)

---

## ✨ CARACTERÍSTICAS

### Backend (FastAPI)
- ✅ API REST completa
- ✅ PostgreSQL con SQLAlchemy ORM
- ✅ CRUD de productos, pedidos y conductores
- ✅ Asignación automática de conductores
- ✅ Documentación automática (Swagger)
- ✅ Validación de datos con Pydantic

### Bot de Telegram
- ✅ 8 pantallas completas
- ✅ Menú dinámico desde base de datos
- ✅ Carrito de compras
- ✅ 3 métodos de pago (QR, Efectivo, Tarjeta)
- ✅ Ubicación GPS o dirección de texto
- ✅ Confirmación con conductor asignado
- ✅ Conectado al backend en tiempo real

---

## 🛠️ TECNOLOGÍAS

- **Backend:** FastAPI 0.109
- **Base de Datos:** PostgreSQL
- **ORM:** SQLAlchemy 2.0
- **Bot:** python-telegram-bot 20.7
- **Validación:** Pydantic 2.5
- **Python:** 3.9+

---

## 📁 ESTRUCTURA DEL PROYECTO

```
proyecto/
├── backend/
│   ├── main.py                 # Aplicación FastAPI principal
│   ├── database.py             # Configuración de PostgreSQL
│   ├── models.py               # Modelos SQLAlchemy
│   ├── schemas.py              # Schemas Pydantic
│   ├── requirements.txt        # Dependencias backend
│   ├── routers/
│   │   ├── productos.py        # Endpoints de productos
│   │   ├── pedidos.py          # Endpoints de pedidos
│   │   └── conductores.py      # Endpoints de conductores
│   └── seeders/
│       ├── productos_seeder.py # Cargar productos iniciales
│       └── conductores_seeder.py # Cargar conductores iniciales
│
└── bot/
    ├── bot_restaurante_backend.py  # Bot conectado al backend
    └── requirements.txt            # Dependencias bot
```

---

## 🚀 INSTALACIÓN

### 1. Clonar o descargar el proyecto

```bash
cd tu-directorio-proyecto
```

### 2. Crear base de datos PostgreSQL

Abre PostgreSQL y crea la base de datos:

```sql
CREATE DATABASE restaurante_db;
```

### 3. Configurar credenciales de PostgreSQL

Edita el archivo `backend/database.py` y ajusta la conexión:

```python
SQLALCHEMY_DATABASE_URL = "postgresql://usuario:contraseña@localhost:5432/restaurante_db"
```

Ejemplo:
```python
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/restaurante_db"
```

### 4. Instalar dependencias del Backend

```bash
cd backend
pip install -r requirements.txt
```

### 5. Crear las tablas en la base de datos

Las tablas se crean automáticamente al iniciar el backend, pero también puedes hacerlo manualmente:

```bash
python
>>> from database import engine, Base
>>> from models import *
>>> Base.metadata.create_all(bind=engine)
>>> exit()
```

### 6. Cargar datos iniciales (Seeders)

**Cargar productos:**
```bash
python seeders/productos_seeder.py
```

**Cargar conductores:**
```bash
python seeders/conductores_seeder.py
```

### 7. Instalar dependencias del Bot

```bash
cd ../bot
pip install -r requirements.txt
```

### 8. Configurar token del bot

Edita el archivo `bot/bot_restaurante_backend.py` y reemplaza el token:

```python
TOKEN = "TU_TOKEN_DE_TELEGRAM_AQUI"
```

Para obtener un token:
1. Habla con @BotFather en Telegram
2. Envía `/newbot`
3. Sigue las instrucciones
4. Copia el token que te da

---

## ⚙️ CONFIGURACIÓN

### Verificar que PostgreSQL esté corriendo

```bash
# En Linux/Mac
sudo service postgresql status

# En Windows
# Verificar en "Servicios" que PostgreSQL esté activo
```

---

## ▶️ USO

### 1. Iniciar el Backend

```bash
cd backend
uvicorn main:app --reload
```

El backend estará disponible en:
- **API:** http://localhost:8000
- **Documentación:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### 2. Verificar que el backend funcione

Abre en tu navegador: http://localhost:8000

Deberías ver:
```json
{
  "mensaje": "API Restaurante - Sistema de Pedidos y Entregas",
  "version": "1.0.0",
  ...
}
```

### 3. Iniciar el Bot de Telegram

En otra terminal:

```bash
cd bot
python bot_restaurante_backend.py
```

Deberías ver:
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🤖 BOT RESTAURANTE - CONECTADO AL BACKEND
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Backend API: http://localhost:8000
✅ 8 Pantallas implementadas
✅ Métodos de pago: QR, Efectivo, Tarjeta
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 4. Usar el bot en Telegram

1. Abre Telegram
2. Busca tu bot por su username
3. Envía `/start`
4. Envía `/menu` para hacer un pedido

---

## 📡 API ENDPOINTS

### Productos

- `GET /productos` - Listar productos
- `GET /productos/{id}` - Obtener producto
- `POST /productos` - Crear producto (opcional)
- `PUT /productos/{id}` - Actualizar producto (opcional)
- `DELETE /productos/{id}` - Eliminar producto (opcional)

### Pedidos

- `GET /pedidos` - Listar pedidos
- `POST /pedidos` - Crear pedido
- `GET /pedidos/{numero}` - Obtener pedido
- `PUT /pedidos/{numero}` - Actualizar pedido
- `DELETE /pedidos/{numero}` - Cancelar pedido
- `GET /pedidos/usuario/{telegram_id}/activos` - Pedidos activos
- `GET /pedidos/usuario/{telegram_id}/estadisticas` - Estadísticas

### Conductores

- `GET /conductores` - Listar conductores
- `GET /conductores/{id}` - Obtener conductor
- `POST /conductores` - Crear conductor
- `PUT /conductores/{id}` - Actualizar conductor
- `GET /conductores/{id}/pedidos` - Pedidos del conductor
- `GET /conductores/{id}/estadisticas` - Estadísticas

### Documentación Interactiva

Accede a http://localhost:8000/docs para:
- Ver todos los endpoints
- Probar las APIs directamente
- Ver ejemplos de request/response

---

## 📱 BOT - 8 PANTALLAS

### Pantalla 1: Bienvenida
- Mensaje de bienvenida
- Botones principales

### Pantalla 2: Menú de Productos
- Lista de productos desde BD
- Agrupados por categoría
- Con emoji, nombre, precio, descripción

### Pantalla 3: Cantidad y Observaciones
- Selección de cantidad
- Botones rápidos (1-5)
- Campo de observaciones

### Pantalla 4: Carrito
- Resumen de productos
- Subtotal por producto
- Total general
- Opciones: agregar más o continuar

### Pantalla 5: Método de Pago
- 💳 Pago con QR
- 💵 Pago Contra Entrega
- 💳 Tarjeta de Crédito

### Pantalla 6: Procesamiento de Pago
- **QR:** Muestra código QR simulado
- **Efectivo:** Instrucciones para pago
- **Tarjeta:** Confirmación de pago

### Pantalla 7: Ubicación
- Compartir ubicación GPS (botón nativo)
- O escribir dirección manualmente

### Pantalla 8: Confirmación
- Número de pedido
- Detalles completos
- Conductor asignado
- Tiempo estimado
- Estado del pedido

---

## 🔧 SOLUCIÓN DE PROBLEMAS

### Error: "Connection refused" en el backend

**Solución:** Verifica que PostgreSQL esté corriendo
```bash
sudo service postgresql start
```

### Error: "No module named 'fastapi'"

**Solución:** Instala las dependencias
```bash
pip install -r backend/requirements.txt
```

### Error: "Database does not exist"

**Solución:** Crea la base de datos
```sql
CREATE DATABASE restaurante_db;
```

### El bot no responde

**Solución:**
1. Verifica que el token sea correcto
2. Verifica que el backend esté corriendo
3. Verifica la conexión a internet

### Error: "Cannot connect to backend"

**Solución:**
1. Verifica que el backend esté corriendo en http://localhost:8000
2. Verifica que la URL en el bot sea correcta (`API_URL`)

---

## 📊 BASE DE DATOS

### Tablas creadas automáticamente:

- `productos` - Menú del restaurante
- `usuarios` - Clientes del bot
- `conductores` - Drivers/Repartidores
- `pedidos` - Órdenes de los clientes
- `calificaciones` - Ratings de pedidos

### Diagrama simplificado:

```
usuarios (telegram_id, nombre)
    ↓
pedidos (numero, usuario_id, conductor_id, items, total, estado)
    ↓
conductores (nombre, vehiculo, calificacion)
```

---

## 🎯 FLUJO COMPLETO

```
1. Usuario: /start en Telegram
2. Usuario: /menu
3. Bot obtiene productos desde Backend API
4. Usuario selecciona productos
5. Bot muestra carrito
6. Usuario selecciona método de pago
7. Usuario envía ubicación
8. Bot crea pedido en Backend
9. Backend asigna conductor automáticamente
10. Bot muestra confirmación con conductor
```

---

## 🚀 PRÓXIMOS PASOS (Fase 5)

- [ ] App del Conductor en Flutter
- [ ] Google Maps integración completa
- [ ] Tracking en tiempo real
- [ ] Notificaciones push
- [ ] Panel admin web

---

## 📝 NOTAS IMPORTANTES

1. **Datos simulados:** Los métodos de pago son simulados (QR, tarjeta)
2. **Asignación de conductor:** Actualmente aleatoria, en producción usar Google Maps para calcular distancia
3. **Ubicación:** El bot acepta GPS o texto, pero no valida direcciones reales
4. **Seeders:** Ejecutar los seeders solo una vez

---

## 👨‍💻 DESARROLLO

### Para desarrollo:

```bash
# Terminal 1: Backend con auto-reload
cd backend
uvicorn main:app --reload

# Terminal 2: Bot
cd bot
python bot_restaurante_backend.py
```

### Para ver logs:

Los logs del bot aparecen en la terminal.
Para logs del backend: revisa la terminal de uvicorn.

---

## 📧 CONTACTO

Para dudas o problemas:
- Revisa la documentación en `/docs`
- Verifica los logs en las terminales
- Asegúrate de que PostgreSQL esté corriendo

---

## ✅ CHECKLIST DE INSTALACIÓN

- [ ] PostgreSQL instalado y corriendo
- [ ] Base de datos `restaurante_db` creada
- [ ] Dependencias del backend instaladas
- [ ] Tablas creadas en BD
- [ ] Seeders ejecutados (productos y conductores)
- [ ] Backend corriendo en http://localhost:8000
- [ ] Dependencias del bot instaladas
- [ ] Token del bot configurado
- [ ] Bot corriendo y respondiendo en Telegram

---

¡Listo! Tu sistema de restaurante está funcionando. 🎉