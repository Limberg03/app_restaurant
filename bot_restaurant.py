#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Bot de Telegram para Restaurante - Sistema de Pedidos Completo
Versión mejorada con tracking, conductor y estados
"""

import logging
import random
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    CallbackQueryHandler,
    filters,
)

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Estados de la conversación
MENU, SELECCION, CANTIDAD, OBSERVACIONES, CONFIRMAR, UBICACION, CALIFICACION = range(7)

# Menú del restaurante
MENU_RESTAURANTE = {
    "1": {"nombre": "Hamburguesa Clásica", "precio": 35.0, "emoji": "🍔"},
    "2": {"nombre": "Pizza Margarita", "precio": 45.0, "emoji": "🍕"},
    "3": {"nombre": "Ensalada César", "precio": 30.0, "emoji": "🥗"},
    "4": {"nombre": "Pasta Alfredo", "precio": 40.0, "emoji": "🍝"},
    "5": {"nombre": "Refresco", "precio": 10.0, "emoji": "🥤"},
    "6": {"nombre": "Agua Mineral", "precio": 8.0, "emoji": "💧"},
    "7": {"nombre": "Papas Fritas", "precio": 20.0, "emoji": "🍟"},
    "8": {"nombre": "Alitas de Pollo", "precio": 38.0, "emoji": "🍗"},
}

# Conductores disponibles (simulación)
CONDUCTORES = [
    {"nombre": "Carlos Rodríguez", "vehiculo": "Moto Honda 🏍️", "placa": "ABC-123", "calificacion": 4.9, "entregas": 156},
    {"nombre": "María García", "vehiculo": "Auto Toyota 🚗", "placa": "XYZ-789", "calificacion": 4.8, "entregas": 203},
    {"nombre": "Juan Pérez", "vehiculo": "Moto Yamaha 🏍️", "placa": "DEF-456", "calificacion": 4.7, "entregas": 178},
    {"nombre": "Ana López", "vehiculo": "Bicicleta 🚴", "placa": "N/A", "calificacion": 5.0, "entregas": 89},
]

# Estados del pedido
ESTADOS_PEDIDO = {
    "confirmado": {"emoji": "✅", "texto": "Pedido Confirmado", "descripcion": "Tu pedido ha sido recibido"},
    "preparando": {"emoji": "👨‍🍳", "texto": "En Preparación", "descripcion": "El restaurante está preparando tu pedido"},
    "listo": {"emoji": "📦", "texto": "Listo para Recoger", "descripcion": "Tu pedido está listo"},
    "en_camino": {"emoji": "🚗", "texto": "En Camino", "descripcion": "El conductor está en camino"},
    "cerca": {"emoji": "📍", "texto": "Cerca de Ti", "descripcion": "El conductor está a menos de 5 min"},
    "entregado": {"emoji": "🎉", "texto": "Entregado", "descripcion": "Tu pedido ha sido entregado"},
}

# Base de datos simple en memoria (en producción usar base de datos real)
pedidos_db = {}
contador_pedidos = 1000


# Función de inicio
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Inicia la conversación y muestra el menú principal."""
    usuario = update.effective_user.first_name
    user_id = update.effective_user.id
    
    # Inicializar datos del usuario si no existen
    if user_id not in pedidos_db:
        pedidos_db[user_id] = {"pedidos": [], "calificaciones": []}
    
    mensaje_bienvenida = f"""
🍽️ ¡Bienvenido {usuario} a Restaurante Bot! 🍽️

Sistema de Pedidos y Entregas en Tiempo Real

🎯 **MENÚ PRINCIPAL**

👉 /menu - Ver menú y hacer pedido
👉 /mispedidos - Ver mis pedidos activos
👉 /historial - Ver historial completo
👉 /ayuda - Obtener ayuda
👉 /cancelar - Cancelar operación actual

¡Estamos listos para recibir tu pedido! 😊
"""
    
    await update.message.reply_text(mensaje_bienvenida)
    return ConversationHandler.END


async def mostrar_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Muestra el menú del restaurante."""
    
    mensaje_menu = "📋 **MENÚ DEL RESTAURANTE** 📋\n\n"
    mensaje_menu += "🍔 **COMIDAS:**\n"
    
    for key, item in MENU_RESTAURANTE.items():
        categoria_separator = ""
        if key == "5":
            mensaje_menu += "\n🥤 **BEBIDAS:**\n"
        
        mensaje_menu += f"{key}. {item['emoji']} {item['nombre']} - Bs. {item['precio']:.2f}\n"
    
    mensaje_menu += "\n💡 Escribe el número del producto que deseas ordenar\n"
    mensaje_menu += "📝 Ejemplo: 1 (para Hamburguesa Clásica)"
    
    # Inicializar el carrito si no existe
    context.user_data['carrito'] = []
    
    await update.message.reply_text(mensaje_menu, parse_mode='Markdown')
    return SELECCION


async def seleccionar_producto(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Procesa la selección del producto."""
    seleccion = update.message.text.strip()
    
    if seleccion not in MENU_RESTAURANTE:
        await update.message.reply_text(
            "❌ Opción no válida. Por favor, selecciona un número del menú (1-8).\n"
            "Usa /menu para ver el menú nuevamente."
        )
        return SELECCION
    
    # Guardar el producto seleccionado
    context.user_data['producto_actual'] = seleccion
    producto = MENU_RESTAURANTE[seleccion]
    
    await update.message.reply_text(
        f"✅ Has seleccionado:\n"
        f"{producto['emoji']} **{producto['nombre']}**\n"
        f"💰 Precio: Bs. {producto['precio']:.2f}\n\n"
        f"¿Cuántas unidades deseas? (escribe un número)",
        parse_mode='Markdown'
    )
    return CANTIDAD


async def ingresar_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Procesa la cantidad del producto."""
    try:
        cantidad = int(update.message.text.strip())
        
        if cantidad <= 0:
            await update.message.reply_text("❌ La cantidad debe ser mayor a 0. Intenta nuevamente:")
            return CANTIDAD
        
        if cantidad > 20:
            await update.message.reply_text("❌ Cantidad máxima: 20 unidades. Intenta nuevamente:")
            return CANTIDAD
        
        context.user_data['cantidad_actual'] = cantidad
        
        producto_id = context.user_data['producto_actual']
        producto = MENU_RESTAURANTE[producto_id]
        subtotal = producto['precio'] * cantidad
        
        keyboard = [['Sin observaciones', 'Agregar observaciones']]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        
        await update.message.reply_text(
            f"📝 **Resumen parcial:**\n"
            f"{producto['emoji']} {producto['nombre']} x{cantidad}\n"
            f"💰 Subtotal: Bs. {subtotal:.2f}\n\n"
            f"¿Deseas agregar observaciones?\n"
            f"(Por ejemplo: sin cebolla, extra queso, etc.)",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        return OBSERVACIONES
        
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un número válido (1-20):")
        return CANTIDAD


async def agregar_observaciones(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Procesa las observaciones del producto."""
    respuesta = update.message.text.strip().lower()
    
    if respuesta == 'sin observaciones':
        observaciones = "Sin observaciones"
    elif respuesta == 'agregar observaciones':
        await update.message.reply_text(
            "📝 Escribe tus observaciones:\n"
            "(Por ejemplo: sin cebolla, extra queso, bien cocido, etc.)",
            reply_markup=ReplyKeyboardRemove()
        )
        return OBSERVACIONES
    else:
        # Si no es ninguna de las opciones, asumimos que es la observación
        observaciones = update.message.text.strip()
    
    # Agregar el producto al carrito
    producto_id = context.user_data['producto_actual']
    producto = MENU_RESTAURANTE[producto_id]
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
    
    # Preguntar si desea agregar más productos
    keyboard = [['➕ Agregar más productos', '✅ Confirmar pedido']]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    await update.message.reply_text(
        f"✅ **¡Producto agregado al carrito!**\n\n"
        f"{producto['emoji']} {producto['nombre']} x{cantidad}\n"
        f"💰 Subtotal: Bs. {item_carrito['subtotal']:.2f}\n\n"
        f"📦 Productos en carrito: {len(context.user_data['carrito'])}\n\n"
        f"¿Qué deseas hacer?",
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    return CONFIRMAR


async def confirmar_accion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Confirma si agregar más productos o finalizar."""
    respuesta = update.message.text.strip().lower()
    
    if 'agregar' in respuesta or '➕' in respuesta:
        return await mostrar_menu(update, context)
    else:
        return await mostrar_resumen(update, context)


async def mostrar_resumen(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Muestra el resumen del pedido."""
    carrito = context.user_data.get('carrito', [])
    
    if not carrito:
        await update.message.reply_text(
            "❌ Tu carrito está vacío. Usa /menu para hacer un pedido.",
            reply_markup=ReplyKeyboardRemove()
        )
        return ConversationHandler.END
    
    # Construir resumen
    resumen = "🧾 **RESUMEN DE TU PEDIDO** 🧾\n\n"
    total = 0
    
    for i, item in enumerate(carrito, 1):
        resumen += f"{i}. {item['emoji']} **{item['producto']}**\n"
        resumen += f"   📊 Cantidad: {item['cantidad']}\n"
        resumen += f"   💵 Precio unit.: Bs. {item['precio_unitario']:.2f}\n"
        resumen += f"   💰 Subtotal: Bs. {item['subtotal']:.2f}\n"
        if item['observaciones'] != "Sin observaciones":
            resumen += f"   📝 Obs: {item['observaciones']}\n"
        resumen += "\n"
        total += item['subtotal']
    
    resumen += f"━━━━━━━━━━━━━━━━━━━━\n"
    resumen += f"💰 **TOTAL A PAGAR: Bs. {total:.2f}**\n"
    resumen += f"━━━━━━━━━━━━━━━━━━━━\n\n"
    
    # Información de pago
    resumen += "💳 **MÉTODO DE PAGO:**\n"
    resumen += "📱 Escanea el código QR con tu app bancaria\n"
    resumen += "🔲 [QR Code - Simulated]\n\n"
    resumen += "🏦 También aceptamos:\n"
    resumen += "• Transferencia bancaria\n"
    resumen += "• Pago contra entrega\n\n"
    
    keyboard = [
        ['✅ Confirmar y Enviar Ubicación'],
        ['🔄 Editar Carrito', '❌ Cancelar Pedido']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    context.user_data['total_pedido'] = total
    
    await update.message.reply_text(resumen, parse_mode='Markdown', reply_markup=reply_markup)
    return UBICACION


async def procesar_ubicacion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Procesa la confirmación y solicita ubicación."""
    respuesta = update.message.text.strip().lower()
    
    if '❌' in respuesta or 'cancelar' in respuesta:
        await update.message.reply_text(
            "❌ Pedido cancelado. Tu carrito ha sido vaciado.\n\n"
            "🍽️ ¡Vuelve pronto!\n\n"
            "Usa /menu para hacer un nuevo pedido.",
            reply_markup=ReplyKeyboardRemove()
        )
        context.user_data.clear()
        return ConversationHandler.END
    
    if '🔄' in respuesta or 'editar' in respuesta:
        return await mostrar_menu(update, context)
    
    # Solicitar ubicación
    keyboard = [['📍 Compartir Ubicación GPS']]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    await update.message.reply_text(
        "📍 **UBICACIÓN DE ENTREGA**\n\n"
        "Por favor, comparte tu ubicación para la entrega:\n\n"
        "🗺️ Opción 1: Toca el botón '📍 Compartir Ubicación GPS'\n"
        "   (Usa 📎 adjuntar > Ubicación en Telegram)\n\n"
        "📝 Opción 2: Escribe tu dirección completa\n"
        "   (Ejemplo: Calle Principal #123, entre Av. Libertad y Calle Sucre)",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    return UBICACION


async def recibir_ubicacion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Recibe la ubicación o dirección del cliente."""
    
    if update.message.location:
        # Ubicación GPS recibida
        lat = update.message.location.latitude
        lon = update.message.location.longitude
        direccion = f"📍 GPS: {lat:.6f}, {lon:.6f}"
        tipo_ubicacion = "GPS"
    elif update.message.text:
        # Dirección de texto recibida
        if update.message.text == '📍 Compartir Ubicación GPS':
            await update.message.reply_text(
                "⚠️ Por favor, usa el botón de adjuntar (📎) de Telegram\n"
                "y selecciona 'Ubicación' para compartir tu ubicación GPS.\n\n"
                "O escribe tu dirección manualmente.",
                reply_markup=ReplyKeyboardRemove()
            )
            return UBICACION
        direccion = update.message.text.strip()
        tipo_ubicacion = "Dirección"
    else:
        await update.message.reply_text(
            "❌ No se pudo obtener la ubicación.\n"
            "Por favor, intenta de nuevo o escribe tu dirección.",
            reply_markup=ReplyKeyboardRemove()
        )
        return UBICACION
    
    context.user_data['direccion_entrega'] = direccion
    context.user_data['tipo_ubicacion'] = tipo_ubicacion
    
    # Generar número de pedido
    global contador_pedidos
    contador_pedidos += 1
    numero_pedido = f"PED-{contador_pedidos:06d}"
    
    # Asignar conductor aleatorio
    conductor = random.choice(CONDUCTORES)
    context.user_data['conductor'] = conductor
    
    # Guardar pedido
    user_id = update.effective_user.id
    total = context.user_data.get('total_pedido', 0)
    
    pedido = {
        'numero': numero_pedido,
        'fecha': datetime.now().strftime("%d/%m/%Y %H:%M"),
        'items': context.user_data['carrito'].copy(),
        'total': total,
        'direccion': direccion,
        'conductor': conductor,
        'estado': 'confirmado',
        'calificacion': None
    }
    
    pedidos_db[user_id]['pedidos'].append(pedido)
    context.user_data['numero_pedido'] = numero_pedido
    
    # Mensaje de confirmación con conductor
    mensaje_final = f"""
✅ **¡PEDIDO CONFIRMADO!** ✅

━━━━━━━━━━━━━━━━━━━━
📦 **DETALLES DEL PEDIDO**
━━━━━━━━━━━━━━━━━━━━

🔢 Pedido: **{numero_pedido}**
📅 Fecha: {pedido['fecha']}
💰 Total: **Bs. {total:.2f}**
📍 Entrega: {tipo_ubicacion}
{direccion}

━━━━━━━━━━━━━━━━━━━━
🚗 **CONDUCTOR ASIGNADO**
━━━━━━━━━━━━━━━━━━━━

👤 Nombre: **{conductor['nombre']}**
{conductor['vehiculo']} - {conductor['placa']}
⭐ Calificación: {conductor['calificacion']} ({conductor['entregas']} entregas)

━━━━━━━━━━━━━━━━━━━━
⏱️ **TIEMPO ESTIMADO**
━━━━━━━━━━━━━━━━━━━━

⏰ Preparación: 15-20 min
🚗 Entrega: 20-30 min
📦 **Total: 35-50 minutos**

━━━━━━━━━━━━━━━━━━━━

✅ Estado actual: **Pedido Confirmado**
🔔 Te notificaremos cada cambio de estado

🔍 Usa /estado para ver el tracking en tiempo real
📦 Usa /mispedidos para ver todos tus pedidos

¡Gracias por tu compra! 🙏
"""
    
    await update.message.reply_text(mensaje_final, parse_mode='Markdown', reply_markup=ReplyKeyboardRemove())
    
    # Simular cambios de estado (en producción esto vendría del backend)
    await simular_progreso_pedido(update, context, numero_pedido, user_id)
    
    return ConversationHandler.END


async def simular_progreso_pedido(update: Update, context: ContextTypes.DEFAULT_TYPE, numero_pedido: str, user_id: int):
    """Simula el progreso del pedido (en producción esto vendría del backend real)"""
    import asyncio
    
    estados_secuencia = [
        ('preparando', 30),  # 30 segundos después
        ('listo', 60),       # 1 minuto después
        ('en_camino', 90),   # 1.5 minutos después
        ('cerca', 120),      # 2 minutos después
        ('entregado', 150),  # 2.5 minutos después
    ]
    
    for estado, delay in estados_secuencia:
        await asyncio.sleep(delay)
        
        # Actualizar estado del pedido
        for pedido in pedidos_db[user_id]['pedidos']:
            if pedido['numero'] == numero_pedido:
                pedido['estado'] = estado
                break
        
        # Enviar notificación
        info_estado = ESTADOS_PEDIDO[estado]
        
        if estado == 'entregado':
            mensaje = f"""
🎉 **¡PEDIDO ENTREGADO!** 🎉

━━━━━━━━━━━━━━━━━━━━

📦 Pedido: {numero_pedido}
{info_estado['emoji']} Estado: **{info_estado['texto']}**

✅ Tu pedido ha sido entregado exitosamente
💰 Total pagado: Bs. {context.user_data.get('total_pedido', 0):.2f}
⏱️ Tiempo total: ~2.5 minutos (simulación)

━━━━━━━━━━━━━━━━━━━━

⭐ **¿CÓMO FUE TU EXPERIENCIA?**

Por favor califica tu pedido usando:
/calificar

¡Gracias por tu preferencia! 🙏

━━━━━━━━━━━━━━━━━━━━
"""
        else:
            mensaje = f"""
🔔 **ACTUALIZACIÓN DE PEDIDO**

━━━━━━━━━━━━━━━━━━━━

📦 Pedido: {numero_pedido}
{info_estado['emoji']} Estado: **{info_estado['texto']}**

{info_estado['descripcion']}

━━━━━━━━━━━━━━━━━━━━

🔍 Usa /estado para ver el detalle completo
"""
        
        try:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=mensaje,
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Error enviando notificación: {e}")


async def ver_estado(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra el estado actual del pedido con timeline."""
    user_id = update.effective_user.id
    
    if user_id not in pedidos_db or not pedidos_db[user_id]['pedidos']:
        await update.message.reply_text(
            "❌ No tienes pedidos activos.\n\n"
            "Usa /menu para hacer tu primer pedido! 🍽️"
        )
        return
    
    # Obtener último pedido
    pedido = pedidos_db[user_id]['pedidos'][-1]
    
    if pedido['estado'] == 'entregado':
        await update.message.reply_text(
            f"✅ Tu último pedido ({pedido['numero']}) ya fue entregado.\n\n"
            "Usa /historial para ver todos tus pedidos."
        )
        return
    
    # Construir timeline de estados
    estado_actual = pedido['estado']
    conductor = pedido['conductor']
    
    mensaje = f"""
📍 **TRACKING EN TIEMPO REAL**

━━━━━━━━━━━━━━━━━━━━
📦 Pedido: **{pedido['numero']}**
📅 Fecha: {pedido['fecha']}
💰 Total: Bs. {pedido['total']:.2f}
━━━━━━━━━━━━━━━━━━━━

🚀 **PROGRESO DEL PEDIDO**

"""
    
    # Timeline de estados
    estados_orden = ['confirmado', 'preparando', 'listo', 'en_camino', 'cerca', 'entregado']
    
    for estado in estados_orden:
        info = ESTADOS_PEDIDO[estado]
        
        if estado == estado_actual:
            # Estado actual
            mensaje += f"👉 {info['emoji']} **{info['texto']}** (ACTUAL)\n"
            mensaje += f"   {info['descripcion']}\n\n"
        elif estados_orden.index(estado) < estados_orden.index(estado_actual):
            # Estados completados
            mensaje += f"✅ {info['emoji']} {info['texto']}\n\n"
        else:
            # Estados pendientes
            mensaje += f"⏳ {info['emoji']} {info['texto']}\n\n"
    
    mensaje += f"""
━━━━━━━━━━━━━━━━━━━━
🚗 **TU CONDUCTOR**
━━━━━━━━━━━━━━━━━━━━

👤 {conductor['nombre']}
{conductor['vehiculo']} - {conductor['placa']}
⭐ {conductor['calificacion']} ({conductor['entregas']} entregas)

📞 Contacto disponible cuando esté en camino

━━━━━━━━━━━━━━━━━━━━

🔔 Recibirás notificaciones automáticas
con cada cambio de estado
"""
    
    await update.message.reply_text(mensaje, parse_mode='Markdown')


async def mis_pedidos(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra todos los pedidos activos del usuario."""
    user_id = update.effective_user.id
    
    if user_id not in pedidos_db or not pedidos_db[user_id]['pedidos']:
        await update.message.reply_text(
            "📦 No tienes pedidos aún.\n\n"
            "¿Quieres hacer tu primer pedido? 🍽️\n"
            "Usa /menu para comenzar!"
        )
        return
    
    pedidos = pedidos_db[user_id]['pedidos']
    pedidos_activos = [p for p in pedidos if p['estado'] != 'entregado']
    
    if not pedidos_activos:
        await update.message.reply_text(
            "✅ No tienes pedidos activos en este momento.\n\n"
            "Usa /historial para ver pedidos anteriores\n"
            "Usa /menu para hacer un nuevo pedido"
        )
        return
    
    mensaje = "📦 **MIS PEDIDOS ACTIVOS**\n\n"
    mensaje += "━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for pedido in pedidos_activos:
        info_estado = ESTADOS_PEDIDO[pedido['estado']]
        
        mensaje += f"🔢 Pedido: **{pedido['numero']}**\n"
        mensaje += f"📅 Fecha: {pedido['fecha']}\n"
        mensaje += f"{info_estado['emoji']} Estado: **{info_estado['texto']}**\n"
        mensaje += f"💰 Total: Bs. {pedido['total']:.2f}\n"
        mensaje += f"🚗 Conductor: {pedido['conductor']['nombre']}\n"
        mensaje += "\n━━━━━━━━━━━━━━━━━━━━\n\n"
    
    mensaje += "🔍 Usa /estado para ver el tracking completo\n"
    mensaje += "📋 Usa /historial para ver todos tus pedidos"
    
    await update.message.reply_text(mensaje, parse_mode='Markdown')


async def historial(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra el historial completo de pedidos."""
    user_id = update.effective_user.id
    
    if user_id not in pedidos_db or not pedidos_db[user_id]['pedidos']:
        await update.message.reply_text(
            "📋 No tienes historial de pedidos.\n\n"
            "Usa /menu para hacer tu primer pedido! 🍽️"
        )
        return
    
    pedidos = pedidos_db[user_id]['pedidos']
    total_gastado = sum(p['total'] for p in pedidos)
    
    mensaje = "📋 **HISTORIAL DE PEDIDOS**\n\n"
    mensaje += f"📊 Total de pedidos: {len(pedidos)}\n"
    mensaje += f"💰 Total gastado: Bs. {total_gastado:.2f}\n"
    mensaje += "\n━━━━━━━━━━━━━━━━━━━━\n\n"
    
    # Mostrar últimos 5 pedidos
    for pedido in reversed(pedidos[-5:]):
        info_estado = ESTADOS_PEDIDO[pedido['estado']]
        calificacion_str = f"⭐ {pedido['calificacion']}/5" if pedido['calificacion'] else "Sin calificar"
        
        mensaje += f"🔢 {pedido['numero']}\n"
        mensaje += f"📅 {pedido['fecha']}\n"
        mensaje += f"{info_estado['emoji']} {info_estado['texto']}\n"
        mensaje += f"💰 Bs. {pedido['total']:.2f}\n"
        mensaje += f"{calificacion_str}\n"
        mensaje += "\n━━━━━━━━━━━━━━━━━━━━\n\n"
    
    if len(pedidos) > 5:
        mensaje += f"... y {len(pedidos) - 5} pedidos más\n\n"
    
    mensaje += "🍽️ ¡Gracias por tu preferencia!"
    
    await update.message.reply_text(mensaje, parse_mode='Markdown')


async def calificar_pedido(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Permite calificar el último pedido entregado."""
    user_id = update.effective_user.id
    
    if user_id not in pedidos_db or not pedidos_db[user_id]['pedidos']:
        await update.message.reply_text("❌ No tienes pedidos para calificar.")
        return ConversationHandler.END
    
    # Buscar último pedido entregado sin calificar
    pedido_calificar = None
    for pedido in reversed(pedidos_db[user_id]['pedidos']):
        if pedido['estado'] == 'entregado' and pedido['calificacion'] is None:
            pedido_calificar = pedido
            break
    
    if not pedido_calificar:
        await update.message.reply_text(
            "✅ No tienes pedidos pendientes de calificar.\n\n"
            "Todos tus pedidos ya han sido calificados. ¡Gracias! ⭐"
        )
        return ConversationHandler.END
    
    context.user_data['pedido_a_calificar'] = pedido_calificar['numero']
    
    # Crear botones de calificación
    keyboard = [
        ['⭐', '⭐⭐', '⭐⭐⭐'],
        ['⭐⭐⭐⭐', '⭐⭐⭐⭐⭐']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    mensaje = f"""
⭐ **CALIFICA TU EXPERIENCIA**

━━━━━━━━━━━━━━━━━━━━

📦 Pedido: {pedido_calificar['numero']}
💰 Total: Bs. {pedido_calificar['total']:.2f}
🚗 Conductor: {pedido_calificar['conductor']['nombre']}

━━━━━━━━━━━━━━━━━━━━

¿Cómo fue tu experiencia?
Selecciona las estrellas:

⭐ = 1 estrella (Malo)
⭐⭐⭐ = 3 estrellas (Regular)
⭐⭐⭐⭐⭐ = 5 estrellas (Excelente)
"""
    
    await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=reply_markup)
    return CALIFICACION


async def recibir_calificacion(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Procesa la calificación del pedido."""
    estrellas_texto = update.message.text.strip()
    calificacion = estrellas_texto.count('⭐')
    
    if calificacion < 1 or calificacion > 5:
        await update.message.reply_text("❌ Calificación inválida. Usa los botones.")
        return CALIFICACION
    
    user_id = update.effective_user.id
    numero_pedido = context.user_data.get('pedido_a_calificar')
    
    # Actualizar calificación
    for pedido in pedidos_db[user_id]['pedidos']:
        if pedido['numero'] == numero_pedido:
            pedido['calificacion'] = calificacion
            break
    
    # Guardar en historial de calificaciones
    pedidos_db[user_id]['calificaciones'].append({
        'pedido': numero_pedido,
        'calificacion': calificacion,
        'fecha': datetime.now().strftime("%d/%m/%Y %H:%M")
    })
    
    # Mensaje según calificación
    if calificacion >= 4:
        emoji = "🎉"
        texto = "¡Gracias por tu excelente calificación!"
    elif calificacion == 3:
        emoji = "😊"
        texto = "Gracias por tu calificación. ¡Trabajaremos para mejorar!"
    else:
        emoji = "😔"
        texto = "Lamentamos que tu experiencia no haya sido la mejor. Trabajaremos para mejorar."
    
    mensaje = f"""
✅ **¡CALIFICACIÓN REGISTRADA!** ✅

━━━━━━━━━━━━━━━━━━━━

📦 Pedido: {numero_pedido}
⭐ Calificación: {estrellas_texto} ({calificacion}/5)

{emoji} {texto}

━━━━━━━━━━━━━━━━━━━━

🍽️ ¿Quieres hacer un nuevo pedido?
Usa /menu para ordenar nuevamente

¡Gracias por tu preferencia! 🙏
"""
    
    await update.message.reply_text(mensaje, parse_mode='Markdown', reply_markup=ReplyKeyboardRemove())
    
    return ConversationHandler.END


async def ayuda(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Muestra mensaje de ayuda."""
    mensaje_ayuda = """
ℹ️ **AYUDA - Cómo usar el bot**

━━━━━━━━━━━━━━━━━━━━
📋 **COMANDOS PRINCIPALES**
━━━━━━━━━━━━━━━━━━━━

• /start - Iniciar el bot
• /menu - Ver menú y hacer pedido
• /estado - Ver tracking del pedido actual
• /mispedidos - Ver pedidos activos
• /historial - Ver historial completo
• /calificar - Calificar último pedido
• /ayuda - Ver esta ayuda
• /cancelar - Cancelar operación actual

━━━━━━━━━━━━━━━━━━━━
📱 **PROCESO DE PEDIDO**
━━━━━━━━━━━━━━━━━━━━

1️⃣ Usa /menu para ver los productos
2️⃣ Selecciona productos escribiendo su número
3️⃣ Indica cantidad de cada producto
4️⃣ Agrega observaciones (opcional)
5️⃣ Puedes agregar más productos
6️⃣ Revisa tu resumen y total
7️⃣ Confirma el pago (QR simulado)
8️⃣ Envía tu ubicación de entrega
9️⃣ Recibe confirmación con conductor asignado
🔟 Sigue el tracking en tiempo real
1️⃣1️⃣ Califica tu experiencia al finalizar

━━━━━━━━━━━━━━━━━━━━
🚀 **CARACTERÍSTICAS**
━━━━━━━━━━━━━━━━━━━━

✅ Menú con 8 productos
✅ Carrito de compras múltiple
✅ Observaciones personalizadas
✅ Pago simulado con QR
✅ Conductor asignado automáticamente
✅ Tracking en tiempo real
✅ Notificaciones de cambio de estado
✅ Sistema de calificación
✅ Historial de pedidos

━━━━━━━━━━━━━━━━━━━━

⏱️ Tiempo estimado de entrega: 35-50 min
💳 Métodos de pago: QR, transferencia, efectivo
🚗 Flota de conductores disponible 24/7

¿Necesitas más ayuda? Escríbenos! 📧
"""
    await update.message.reply_text(mensaje_ayuda, parse_mode='Markdown')


async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancela la conversación actual."""
    await update.message.reply_text(
        "❌ Operación cancelada.\n\n"
        "Tu carrito ha sido vaciado.\n"
        "Usa /menu para hacer un nuevo pedido.",
        reply_markup=ReplyKeyboardRemove()
    )
    context.user_data.clear()
    return ConversationHandler.END


def main() -> None:
    """Función principal que inicia el bot."""
    
    TOKEN = "8506130306:AAFJYS5y9Zz--kqOyR6m2kDz1Mcb1McXQPE"
    
    # Crear la aplicación
    application = Application.builder().token(TOKEN).build()
    
    # Definir el manejador de conversación principal (pedidos)
    conv_handler_pedido = ConversationHandler(
        entry_points=[CommandHandler('menu', mostrar_menu)],
        states={
            SELECCION: [MessageHandler(filters.TEXT & ~filters.COMMAND, seleccionar_producto)],
            CANTIDAD: [MessageHandler(filters.TEXT & ~filters.COMMAND, ingresar_cantidad)],
            OBSERVACIONES: [MessageHandler(filters.TEXT & ~filters.COMMAND, agregar_observaciones)],
            CONFIRMAR: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirmar_accion)],
            UBICACION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, procesar_ubicacion),
                MessageHandler(filters.LOCATION, recibir_ubicacion),
            ],
        },
        fallbacks=[CommandHandler('cancelar', cancelar)],
    )
    
    # Manejador de conversación para calificación
    conv_handler_calificacion = ConversationHandler(
        entry_points=[CommandHandler('calificar', calificar_pedido)],
        states={
            CALIFICACION: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_calificacion)],
        },
        fallbacks=[CommandHandler('cancelar', cancelar)],
    )
    
    # Agregar manejadores
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("ayuda", ayuda))
    application.add_handler(CommandHandler("estado", ver_estado))
    application.add_handler(CommandHandler("mispedidos", mis_pedidos))
    application.add_handler(CommandHandler("historial", historial))
    application.add_handler(conv_handler_pedido)
    application.add_handler(conv_handler_calificacion)
    
    # Iniciar el bot
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🤖 BOT DE RESTAURANTE INICIADO")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("✅ Bot funcionando correctamente")
    print("📱 Sistema completo con tracking")
    print("🚗 Conductores asignados automáticamente")
    print("⭐ Sistema de calificación activo")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("⚠️  Presiona Ctrl+C para detener el bot")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()