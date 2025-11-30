RESTAURANT_ONLINE/

├── backend/          (ya existe)

├── bot/              (ya existe)

└── flutter_conductor/    ← NUEVA CARPETA

    ├── lib/

    │   ├── main.dart

    │   ├── models/

    │   │   ├── conductor.dart

    │   │   ├── pedido.dart

    │   │   └── producto.dart

    │   ├── services/

    │   │   ├── api_service.dart

    │   │   └── auth_service.dart

    │   ├── screens/

    │   │   ├── login_screen.dart

    │   │   ├── dashboard_screen.dart

    │   │   ├── pedido_detalle_screen.dart

    │   │   └── timeline_screen.dart

    │   ├── widgets/

    │   │   ├── pedido_card.dart

    │   │   └── timeline_item.dart

    │   └── utils/

    │       └── constants.dart

    ├── pubspec.yaml

    └── README.md

Dashboard (Lista de pedidos)

    ↓ [Tap en pedido]

1. Detalle del Pedido

    ↓ [Aceptar Pedido]

2. Mapa → Navegar al RESTAURANTE 🍽️

    ↓ [Llegué al Restaurante]

3. Confirmar Recogida del Pedido ✅

    ↓ [Confirmar Recogida]

4. Mapa → Navegar al CLIENTE 📍

    ↓ [En camino]

5. Timeline de Estados 🚗

    ↓ [Llegué al Destino]

6. Confirmar Entrega al Cliente 🏠

    ↓ [Entrega Completada]

7. Resumen / Completado 🎉

Inicio Sesion 

Pantalla 2: Dashboard – Pedidos

Navegación al Destino

---------------PANTALLA BOT (LADO CLIENTE)------------------

Ubicación de Entrega

Pantalla 8: Confirmación