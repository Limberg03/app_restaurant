#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Bot de Telegram para Restaurante - Conectado al Backend
Con 8 pantallas completas incluyendo métodos de pago
"""

import logging
logging.getLogger("httpx").setLevel(logging.WARNING)


import requests
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# URL del backend
API_URL = "http://localhost:8000"

# Estados de la conversación
(MENU, SELECCION, CANTIDAD, OBSERVACIONES, CONFIRMAR, 
 METODO_PAGO, PAGO_QR, UBICACION, CONFIRMACION) = range(9)


# ========== FUNCIONES DE AYUDA ==========

def obtener_productos_backend():
    """Obtiene los productos desde el backend"""
    try:
        response = requests.get(f"{API_URL}/productos", params={"disponible": True})
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        logger.error(f"Error obteniendo productos: {e}")
        return []


def crear_pedido_backend(telegram_id, items, total, metodo_pago, direccion, lat=None, lon=None):
    """Crea un pedido en el backend"""
    try:
        payload = {
            "telegram_id": telegram_id,
            "items": items,
            "total": total,
            "metodo_pago": metodo_pago,
            "direccion": direccion,
            "latitud": lat,
            "longitud": lon
        }
        response = requests.post(f"{API_URL}/pedidos/", json=payload)
        if response.status_code == 201:
            return response.json()
        return None
    except Exception as e:
        logger.error(f"Error creando pedido: {e}")
        return None


# ========== PANTALLA 1: BIENVENIDA ==========

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Pantalla 1: Mensaje de bienvenida"""
    usuario = update.effective_user.first_name
    telegram_id = str(update.effective_user.id)
    
    # Guardar telegram_id en context
    context.user_data['telegram_id'] = telegram_id
    context.user_data['nombre'] = usuario
    
    mensaje_bienvenida = f"""
🍽️ **¡Bienvenido a Restaurante Bot!** 🍽️

Hola {usuario}, estamos listos para recibir tu pedido 😊

━━━━━━━━━━━━━━━━━━━━
📋 **¿QUÉ DESEAS HACER?**
━━━━━━━━━━━━━━━━━━━━

Usa los comandos:

• /menu - 🛒 Iniciar Pedido
• /mispedidos - 📦 Ver Mis Pedidos
• /ayuda - ℹ️ Ayuda

━━━━━━━━━━━━━━━━━━━━

¡Ordenar es muy fácil! 🚀
"""
    
    await update.message.reply_text(mensaje_bienvenida, parse_mode='Markdown')
    return ConversationHandler.END


# ========== PANTALLA 2: MENÚ DE PRODUCTOS ==========

async def mostrar_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Pantalla 2: Muestra el menú de productos desde el backend"""
    
    # Obtener productos desde el backend
    productos = obtener_productos_backend()
    
    if not productos:
        await update.message.reply_text(
            "❌ No se pudieron cargar los productos.\n"
            "Por favor, verifica que el backend esté funcionando."
        )
        return ConversationHandler.END
    
    # Guardar productos en context
    context.user_data['productos'] = {str(p['id']): p for p in productos}
    context.user_data['carrito'] = []
    
    # Construir mensaje del menú
    mensaje = "📋 **MENÚ DEL RESTAURANTE** 📋\n\n"
    
    # Agrupar por categoría
    categorias = {}
    for producto in productos:
        cat = producto.get('categoria', 'general')
        if cat not in categorias:
            categorias[cat] = []
        categorias[cat].append(producto)
    
    # Mostrar productos por categoría
    for categoria, items in categorias.items():
        mensaje += f"\n{categoria.upper()} 🍽️:\n"
        for prod in items:
            mensaje += f"{prod['id']}. {prod['emoji']} {prod['nombre']}\n"
            mensaje += f"   💰 Bs. {prod['precio']:.2f}\n"
            if prod.get('descripcion'):
                mensaje += f"   📝 {prod['descripcion']}\n"
            mensaje += "\n"
    
    mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
    mensaje += "💡 Escribe el **número** del producto que deseas ordenar\n"
    mensaje += "📝 Ejemplo: 1\n\n"
    mensaje += "🛒 Carrito: 0 productos"
    
    await update.message.reply_text(mensaje, parse_mode='Markdown')
    return SELECCION


# ========== PANTALLA 3: CANTIDAD Y OBSERVACIONES (Parte 1 - Cantidad) ==========

async def seleccionar_producto(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Procesa la selección del producto"""
    seleccion = update.message.text.strip()
    productos = context.user_data.get('productos', {})
    
    if seleccion not in productos:
        await update.message.reply_text(
            "❌ Opción no válida. Escribe el número del producto.\n"
            "Usa /menu para ver el menú nuevamente."
        )
        return SELECCION
    
    # Guardar producto seleccionado
    context.user_data['producto_actual'] = seleccion
    producto = productos[seleccion]
    
    # Botones de cantidad rápida
    keyboard = [
        ['1', '2', '3'],
        ['4', '5', 'Otra cantidad']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    mensaje = f"""
✅ **Has seleccionado:**

{producto['emoji']} **{producto['nombre']}**
💰 Precio: Bs. {producto['precio']:.2f}
📝 {producto.get('descripcion', 'Sin descripción')}

━━━━━━━━━━━━━━━━━━━━

¿Cuántas unidades deseas?
"""
    
    await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=reply_markup)
    return CANTIDAD


async def ingresar_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Procesa la cantidad del producto"""
    texto = update.message.text.strip()
    
    if texto.lower() == 'otra cantidad':
        await update.message.reply_text(
            "✏️ Escribe la cantidad que deseas (1-20):",
            reply_markup=ReplyKeyboardRemove()
        )
        return CANTIDAD
    
    try:
        cantidad = int(texto)
        
        if cantidad <= 0 or cantidad > 20:
            await update.message.reply_text(
                "❌ La cantidad debe estar entre 1 y 20. Intenta nuevamente:"
            )
            return CANTIDAD
        
        context.user_data['cantidad_actual'] = cantidad
        
        # Calcular subtotal
        producto_id = context.user_data['producto_actual']
        producto = context.user_data['productos'][producto_id]
        subtotal = producto['precio'] * cantidad
        
        # Botones para observaciones
        keyboard = [
            ['Sin observaciones'],
            ['✏️ Agregar observaciones']
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        
        mensaje = f"""
📝 **RESUMEN PARCIAL:**

{producto['emoji']} {producto['nombre']} x{cantidad}
💰 Subtotal: Bs. {subtotal:.2f}

━━━━━━━━━━━━━━━━━━━━

¿Deseas agregar observaciones?
(Ej: sin cebolla, extra queso, etc.)
"""
        
        await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=reply_markup)
        return OBSERVACIONES
        
    except ValueError:
        await update.message.reply_text(
            "❌ Por favor, ingresa un número válido (1-20):"
        )
        return CANTIDAD


# ========== PANTALLA 3: CANTIDAD Y OBSERVACIONES (Parte 2 - Observaciones) ==========

async def agregar_observaciones(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Procesa las observaciones del producto"""
    texto = update.message.text.strip()
    
    if texto.lower() == '✏️ agregar observaciones':
        await update.message.reply_text(
            "✏️ Escribe tus observaciones:\n"
            "(Ej: sin cebolla, extra queso, bien cocido)",
            reply_markup=ReplyKeyboardRemove()
        )
        return OBSERVACIONES
    elif texto.lower() == 'sin observaciones':
        observaciones = "Sin observaciones"
    else:
        observaciones = texto
    
    # Agregar producto al carrito
    producto_id = context.user_data['producto_actual']
    producto = context.user_data['productos'][producto_id]
    cantidad = context.user_data['cantidad_actual']
    
    item_carrito = {
        'producto': producto['nombre'],
        'emoji': producto['emoji'],
        'precio_unitario': producto['precio'],
        'cantidad': cantidad,
        'subtotal': producto['precio'] * cantidad,
        'observaciones': observaciones
    }
    
    context.user_data['carrito'].append(item_carrito)
    
    # Botones de confirmación
    keyboard = [
        ['➕ Agregar más productos'],
        ['✅ Ver carrito y confirmar']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    mensaje = f"""
✅ **¡Producto agregado al carrito!**

{producto['emoji']} {producto['nombre']} x{cantidad}
💰 Subtotal: Bs. {item_carrito['subtotal']:.2f}

━━━━━━━━━━━━━━━━━━━━

📦 **Carrito:** {len(context.user_data['carrito'])} producto(s)

¿Qué deseas hacer?
"""
    
    await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=reply_markup)
    return CONFIRMAR


async def confirmar_accion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Decide si agregar más productos o mostrar carrito"""
    texto = update.message.text.strip().lower()
    
    if 'agregar' in texto or '➕' in texto:
        return await mostrar_menu(update, context)
    else:
        return await mostrar_carrito(update, context)


# ========== PANTALLA 4: RESUMEN DEL CARRITO ==========

async def mostrar_carrito(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Pantalla 4: Muestra el resumen del carrito"""
    carrito = context.user_data.get('carrito', [])
    
    if not carrito:
        await update.message.reply_text(
            "❌ Tu carrito está vacío.\n"
            "Usa /menu para hacer un pedido.",
            reply_markup=ReplyKeyboardRemove()
        )
        return ConversationHandler.END
    
    # Construir resumen
    mensaje = "🛒 **RESUMEN DEL CARRITO** 🛒\n\n"
    total = 0
    
    for i, item in enumerate(carrito, 1):
        mensaje += f"{i}. {item['emoji']} **{item['producto']}**\n"
        mensaje += f"   📊 Cantidad: {item['cantidad']}\n"
        mensaje += f"   💵 Precio unit.: Bs. {item['precio_unitario']:.2f}\n"
        mensaje += f"   💰 Subtotal: Bs. {item['subtotal']:.2f}\n"
        if item['observaciones'] != "Sin observaciones":
            mensaje += f"   📝 {item['observaciones']}\n"
        mensaje += "\n"
        total += item['subtotal']
    
    mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
    mensaje += f"💰 **TOTAL: Bs. {total:.2f}**\n"
    mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
    
    context.user_data['total_pedido'] = total
    
    # Botones
    keyboard = [
        ['✅ Continuar con el Pedido'],
        ['➕ Agregar más', '❌ Cancelar']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=reply_markup)
    return METODO_PAGO


# ========== PANTALLA 5: MÉTODO DE PAGO ==========

async def seleccionar_metodo_pago(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Pantalla 5: Seleccionar método de pago"""
    texto = update.message.text.strip().lower()
    
    # Si viene del carrito
    if 'cancelar' in texto or '❌' in texto:
        await update.message.reply_text(
            "❌ Pedido cancelado. Tu carrito ha sido vaciado.",
            reply_markup=ReplyKeyboardRemove()
        )
        context.user_data.clear()
        return ConversationHandler.END
    
    if 'agregar' in texto:
        return await mostrar_menu(update, context)
    
    # Mostrar opciones de pago
    keyboard = [
        ['💳 Pago con QR'],
        ['💵 Pago Contra Entrega'],
        ['💳 Tarjeta de Crédito']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    total = context.user_data.get('total_pedido', 0)
    
    mensaje = f"""
💳 **MÉTODO DE PAGO** 💳

━━━━━━━━━━━━━━━━━━━━

💰 Total a pagar: **Bs. {total:.2f}**

━━━━━━━━━━━━━━━━━━━━

¿Cómo deseas pagar?

💳 **Pago con QR** - Escanea código QR
💵 **Contra Entrega** - Paga en efectivo
💳 **Tarjeta** - Pago con tarjeta (simulado)
"""
    
    await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=reply_markup)
    return PAGO_QR


# ========== PANTALLA 6: PANTALLA SEGÚN MÉTODO DE PAGO ==========

async def procesar_metodo_pago(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Pantalla 6: Procesa el método de pago seleccionado"""
    texto = update.message.text.strip()
    total = context.user_data.get('total_pedido', 0)
    
    if 'QR' in texto or '💳 Pago con QR' in texto:
        context.user_data['metodo_pago'] = 'qr'
        
        # Simular QR code
        qr_visual = """
        ╔═══════════════════╗
        ║ ■ ■   ■   ■ ■ ■ ■ ║
        ║   ■ ■   ■   ■   ■ ║
        ║ ■ ■ ■ ■ ■   ■ ■ ■ ║
        ║ ■   ■   ■   ■   ■ ║
        ║   ■ ■   ■ ■ ■   ■ ║
        ║ ■ ■ ■   ■ ■ ■ ■ ■ ║
        ╚═══════════════════╝
        """
        
        keyboard = [['✅ Ya Pagué - Continuar']]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        
        mensaje = f"""
📱 **PAGO CON QR** 📱

Escanea el código para pagar:

{qr_visual}

━━━━━━━━━━━━━━━━━━━━
💰 Total: **Bs. {total:.2f}**
━━━━━━━━━━━━━━━━━━━━

📱 Escanea con tu app bancaria
    o billetera digital

⏳ Esperando confirmación de pago...
"""
        
    elif 'Contra Entrega' in texto or '💵' in texto:
        context.user_data['metodo_pago'] = 'efectivo'
        
        keyboard = [['✅ Confirmar - Continuar']]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        
        mensaje = f"""
💵 **PAGO CONTRA ENTREGA** 💵

━━━━━━━━━━━━━━━━━━━━

Pagarás en efectivo al recibir tu pedido

💰 Total a pagar: **Bs. {total:.2f}**

━━━━━━━━━━━━━━━━━━━━

📝 **IMPORTANTE:**
• Ten el monto exacto o billetes grandes
• El conductor puede no tener cambio
• Pago al momento de recibir

¿Confirmas este método de pago?
"""
        
    else:  # Tarjeta
        context.user_data['metodo_pago'] = 'tarjeta'
        
        keyboard = [['✅ Pago Completado - Continuar']]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        
        mensaje = f"""
💳 **PAGO CON TARJETA** 💳

━━━━━━━━━━━━━━━━━━━━

💰 Total: **Bs. {total:.2f}**

━━━━━━━━━━━━━━━━━━━━

🔒 Procesando pago...
✅ Pago aprobado (SIMULADO)

Transacción #TXN-{total:.0f}{int(datetime.now().timestamp() % 10000)}

━━━━━━━━━━━━━━━━━━━━

✅ Tu pago ha sido procesado exitosamente
"""
    
    await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=reply_markup)
    return UBICACION


# ========== PANTALLA 7: UBICACIÓN DE ENTREGA ==========

async def solicitar_ubicacion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Pantalla 7: Solicita la ubicación de entrega"""
    
    # Botón para compartir ubicación GPS
    location_button = KeyboardButton(text="📍 Compartir Ubicación GPS", request_location=True)
    keyboard = [[location_button], ['✏️ Escribir dirección manualmente']]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    mensaje = """
📍 **UBICACIÓN DE ENTREGA** 📍

━━━━━━━━━━━━━━━━━━━━

Para completar tu pedido, necesitamos
saber dónde entregar:

🗺️ **Opción 1:** Comparte tu ubicación GPS
   (Toca el botón '📍 Compartir Ubicación GPS')

📝 **Opción 2:** Escribe tu dirección
   (Ejemplo: Av. Principal #123, Zona Central)

━━━━━━━━━━━━━━━━━━━━

¿Cómo prefieres compartir tu ubicación?
"""
    
    await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=reply_markup)
    return UBICACION


# ========== PANTALLA 8: CONFIRMACIÓN DEL PEDIDO ==========

async def recibir_ubicacion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Recibe la ubicación y crea el pedido en el backend"""
    
    # Procesar ubicación
    if update.message.location:
        lat = update.message.location.latitude
        lon = update.message.location.longitude
        direccion = f"📍 GPS: {lat:.6f}, {lon:.6f}"
        tipo_ubicacion = "GPS"
    elif update.message.text:
        if update.message.text == '📍 Compartir Ubicación GPS':
            return UBICACION
        if update.message.text == '✏️ Escribir dirección manualmente':
            await update.message.reply_text(
                "✏️ Escribe tu dirección completa:\n\n"
                "Ejemplo:\n"
                "Av. Principal #123, entre Calle Sucre y Bolívar",
                reply_markup=ReplyKeyboardRemove()
            )
            return UBICACION
        direccion = update.message.text.strip()
        lat = None
        lon = None
        tipo_ubicacion = "Dirección"
    else:
        await update.message.reply_text("❌ No se pudo obtener la ubicación. Intenta de nuevo.")
        return UBICACION
    
    # Crear pedido en el backend
    telegram_id = context.user_data.get('telegram_id')
    carrito = context.user_data.get('carrito', [])
    total = context.user_data.get('total_pedido', 0)
    metodo_pago = context.user_data.get('metodo_pago', 'efectivo')
    
    await update.message.reply_text(
        "⏳ Procesando tu pedido...",
        reply_markup=ReplyKeyboardRemove()
    )
    
    pedido = crear_pedido_backend(
        telegram_id=telegram_id,
        items=carrito,
        total=total,
        metodo_pago=metodo_pago,
        direccion=direccion,
        lat=lat,
        lon=lon
    )
    
    if not pedido:
        await update.message.reply_text(
            "❌ Error al crear el pedido.\n"
            "Por favor, verifica que el backend esté funcionando."
        )
        return ConversationHandler.END
    
    # Pantalla 8: Confirmación
    conductor = pedido.get('conductor', {})
    
    if conductor:
        info_conductor = f"""
🚗 **CONDUCTOR ASIGNADO**
━━━━━━━━━━━━━━━━━━━━

👤 {conductor['nombre']}
{conductor['vehiculo']} - {conductor['placa']}
⭐ {conductor['calificacion']} ({conductor['total_entregas']} entregas)
"""
    else:
        info_conductor = "🚗 Asignando conductor..."
    
    mensaje_final = f"""
✅ **¡PEDIDO CONFIRMADO!** ✅

━━━━━━━━━━━━━━━━━━━━
📦 **DETALLES DEL PEDIDO**
━━━━━━━━━━━━━━━━━━━━

🔢 Pedido: **{pedido['numero']}**
📅 Fecha: {pedido['fecha_creacion'][:19]}
💰 Total: **Bs. {pedido['total']:.2f}**
💳 Pago: {metodo_pago.upper()}
📍 Entrega: {tipo_ubicacion}

{direccion}

━━━━━━━━━━━━━━━━━━━━
{info_conductor}
━━━━━━━━━━━━━━━━━━━━
⏱️ **TIEMPO ESTIMADO**
━━━━━━━━━━━━━━━━━━━━

⏰ Preparación: 15-20 min
🚗 Entrega: 20-30 min
📦 **Total: 35-50 minutos**

━━━━━━━━━━━━━━━━━━━━

✅ Estado: **Pedido Confirmado**
🔔 Te notificaremos los cambios de estado

📦 Usa /mispedidos para ver tus pedidos
ℹ️ Usa /ayuda para más opciones

¡Gracias por tu compra! 🙏
"""
    
    await update.message.reply_text(mensaje_final, parse_mode='Markdown')
    
    # Limpiar datos
    context.user_data.clear()
    context.user_data['telegram_id'] = telegram_id
    
    return ConversationHandler.END


# ========== COMANDOS ADICIONALES ==========

async def mis_pedidos(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra los pedidos activos del usuario"""
    telegram_id = context.user_data.get('telegram_id', str(update.effective_user.id))
    
    try:
        response = requests.get(f"{API_URL}/pedidos/usuario/{telegram_id}/activos")
        if response.status_code == 200:
            pedidos = response.json()
            
            if not pedidos:
                await update.message.reply_text(
                    "📦 No tienes pedidos activos.\n\n"
                    "Usa /menu para hacer un nuevo pedido."
                )
                return
            
            mensaje = "📦 **MIS PEDIDOS ACTIVOS**\n\n"
            
            for pedido in pedidos:
                conductor = pedido.get('conductor', {})
                conductor_info = conductor.get('nombre', 'Asignando...') if conductor else 'Asignando...'
                
                mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
                mensaje += f"🔢 {pedido['numero']}\n"
                mensaje += f"📅 {pedido['fecha_creacion'][:19]}\n"
                mensaje += f"📊 Estado: **{pedido['estado'].upper()}**\n"
                mensaje += f"💰 Total: Bs. {pedido['total']:.2f}\n"
                mensaje += f"🚗 Conductor: {conductor_info}\n\n"
            
            await update.message.reply_text(mensaje, parse_mode='Markdown')
        else:
            await update.message.reply_text("❌ Error al obtener pedidos.")
    except Exception as e:
        logger.error(f"Error: {e}")
        await update.message.reply_text("❌ Error de conexión con el backend.")


async def ayuda(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra ayuda"""
    mensaje = """
ℹ️ **AYUDA - Restaurante Bot**

━━━━━━━━━━━━━━━━━━━━
📋 **COMANDOS**
━━━━━━━━━━━━━━━━━━━━

• /start - Iniciar el bot
• /menu - Ver menú y hacer pedido
• /mispedidos - Ver pedidos activos
• /ayuda - Ver esta ayuda
• /cancelar - Cancelar operación

━━━━━━━━━━━━━━━━━━━━
🛒 **PROCESO DE PEDIDO**
━━━━━━━━━━━━━━━━━━━━

1️⃣ Usa /menu
2️⃣ Selecciona productos
3️⃣ Indica cantidad
4️⃣ Agrega observaciones
5️⃣ Revisa tu carrito
6️⃣ Selecciona método de pago
7️⃣ Envía tu ubicación
8️⃣ ¡Listo! Recibe tu pedido

━━━━━━━━━━━━━━━━━━━━

⏱️ Tiempo de entrega: 35-50 min
💳 Métodos: QR, Efectivo, Tarjeta

¿Necesitas más ayuda? ¡Escríbenos!
"""
    await update.message.reply_text(mensaje, parse_mode='Markdown')


async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancela la operación actual"""
    await update.message.reply_text(
        "❌ Operación cancelada.\n\n"
        "Usa /menu para hacer un nuevo pedido.",
        reply_markup=ReplyKeyboardRemove()
    )
    context.user_data.clear()
    return ConversationHandler.END


# ========== MAIN ==========

def main() -> None:
    """Función principal"""
    
    TOKEN = "8506130306:AAFJYS5y9Zz--kqOyR6m2kDz1Mcb1McXQPE"
    
    # Crear aplicación
    application = Application.builder().token(TOKEN).build()
    
    # Conversation Handler para el flujo de pedido
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('menu', mostrar_menu)],
        states={
            SELECCION: [MessageHandler(filters.TEXT & ~filters.COMMAND, seleccionar_producto)],
            CANTIDAD: [MessageHandler(filters.TEXT & ~filters.COMMAND, ingresar_cantidad)],
            OBSERVACIONES: [MessageHandler(filters.TEXT & ~filters.COMMAND, agregar_observaciones)],
            CONFIRMAR: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirmar_accion)],
            METODO_PAGO: [MessageHandler(filters.TEXT & ~filters.COMMAND, seleccionar_metodo_pago)],
            PAGO_QR: [MessageHandler(filters.TEXT & ~filters.COMMAND, procesar_metodo_pago)],
            UBICACION: [
                MessageHandler(filters.LOCATION, recibir_ubicacion),
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_ubicacion),
            ],
        },
        fallbacks=[CommandHandler('cancelar', cancelar)],
    )
    
    # Agregar handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("ayuda", ayuda))
    application.add_handler(CommandHandler("mispedidos", mis_pedidos))
    application.add_handler(conv_handler)
    
    # Iniciar bot
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🤖 BOT RESTAURANTE - CONECTADO AL BACKEND")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("✅ Backend API: " + API_URL)
    print("✅ 8 Pantallas implementadas")
    print("✅ Métodos de pago: QR, Efectivo, Tarjeta")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()