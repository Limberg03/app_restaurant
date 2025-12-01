import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';
import '../utils/constants.dart';
import '../models/pedido.dart';

class OrderDetailScreen extends StatefulWidget {
  final Pedido pedido;

  OrderDetailScreen({required this.pedido});

  @override
  _OrderDetailScreenState createState() => _OrderDetailScreenState();
}

class _OrderDetailScreenState extends State<OrderDetailScreen> {
  // Mock items for now, as backend might not send them yet
  final List<Map<String, dynamic>> _mockItems = [
    {'name': 'Hamburguesa Doble', 'quantity': 2, 'price': 45.0},
    {'name': 'Coca Cola 2L', 'quantity': 1, 'price': 12.0},
    {'name': 'Papas Fritas', 'quantity': 1, 'price': 15.0},
  ];

  @override
  Widget build(BuildContext context) {
    final api = Provider.of<ApiService>(context);

    return Scaffold(
      backgroundColor: AppConstants.backgroundColor,
      appBar: AppBar(
        backgroundColor: AppConstants.primaryColor,
        title: Text('Pedido #${widget.pedido.numero}'),
        elevation: 0,
      ),
      body: SingleChildScrollView(
        child: Column(
          children: [
            // Map Section (Placeholder for Route)
            Container(
              height: 200,
              width: double.infinity,
              child: FlutterMap(
                options: MapOptions(
                  initialCenter: LatLng(-17.3938, -66.1570), // Restaurant
                  initialZoom: 13.0,
                ),
                children: [
                  TileLayer(
                    urlTemplate:
                        'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}@2x.png',
                    userAgentPackageName: 'com.restaurant.conductor',
                  ),
                  MarkerLayer(
                    markers: [
                      Marker(
                        point: LatLng(-17.3938, -66.1570),
                        width: 40,
                        height: 40,
                        child: Icon(
                          Icons.store,
                          color: AppConstants.primaryColor,
                          size: 40,
                        ),
                      ),
                      // Client Marker (Mock location if not provided)
                      Marker(
                        point: LatLng(-17.38, -66.16),
                        width: 40,
                        height: 40,
                        child: Icon(
                          Icons.location_on,
                          color: Colors.red,
                          size: 40,
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),

            Padding(
              padding: EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Status Card
                  Container(
                    width: double.infinity,
                    padding: EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(12),
                      boxShadow: [
                        BoxShadow(
                          color: Colors.black12,
                          blurRadius: 5,
                          offset: Offset(0, 2),
                        ),
                      ],
                    ),
                    child: Column(
                      children: [
                        Text(
                          'Estado del Pedido',
                          style: TextStyle(
                            color: AppConstants.secondaryTextColor,
                          ),
                        ),
                        SizedBox(height: 8),
                        Text(
                          widget.pedido.estadoDelivery ?? 'ASIGNADO',
                          style: TextStyle(
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                            color: AppConstants.primaryColor,
                          ),
                        ),
                      ],
                    ),
                  ),
                  SizedBox(height: 24),

                  // Customer Info
                  Text(
                    'Cliente',
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: AppConstants.textColor,
                    ),
                  ),
                  SizedBox(height: 12),
                  Container(
                    padding: EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Column(
                      children: [
                        _buildInfoRow(Icons.person, 'Juan Pérez'), // Mock Name
                        Divider(),
                        _buildInfoRow(
                          Icons.phone,
                          '77712345',
                          isAction: true,
                          onTap: () => _launchPhone('77712345'),
                        ),
                        Divider(),
                        _buildInfoRow(
                          Icons.location_on,
                          widget.pedido.direccion ?? 'Sin dirección',
                        ),
                      ],
                    ),
                  ),
                  SizedBox(height: 24),

                  // Order Items
                  Text(
                    'Detalle del Pedido',
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: AppConstants.textColor,
                    ),
                  ),
                  SizedBox(height: 12),
                  Container(
                    padding: EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Column(
                      children: [
                        ..._mockItems
                            .map(
                              (item) => Padding(
                                padding: EdgeInsets.only(bottom: 12),
                                child: Row(
                                  mainAxisAlignment:
                                      MainAxisAlignment.spaceBetween,
                                  children: [
                                    Text(
                                      '${item['quantity']}x ${item['name']}',
                                      style: TextStyle(fontSize: 16),
                                    ),
                                    Text(
                                      'Bs. ${item['price']}',
                                      style: TextStyle(
                                        fontWeight: FontWeight.bold,
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            )
                            .toList(),
                        Divider(),
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(
                              'Total',
                              style: TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            Text(
                              'Bs. ${widget.pedido.total}',
                              style: TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.bold,
                                color: AppConstants.primaryColor,
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                  SizedBox(height: 30),

                  // Action Button
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: _getButtonColor(
                          widget.pedido.estadoDelivery,
                        ),
                        padding: EdgeInsets.symmetric(vertical: 16),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                      ),
                      onPressed: () => _handleStatusUpdate(context, api),
                      child: Text(
                        _getButtonText(widget.pedido.estadoDelivery),
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                          color: Colors.white,
                        ),
                      ),
                    ),
                  ),
                  SizedBox(height: 16),

                  // Navigation Buttons
                  Row(
                    children: [
                      Expanded(
                        child: OutlinedButton.icon(
                          icon: Icon(Icons.map),
                          label: Text('Waze'),
                          onPressed: () => _launchMap('waze'),
                          style: OutlinedButton.styleFrom(
                            padding: EdgeInsets.symmetric(vertical: 12),
                          ),
                        ),
                      ),
                      SizedBox(width: 16),
                      Expanded(
                        child: OutlinedButton.icon(
                          icon: Icon(Icons.map_outlined),
                          label: Text('Google Maps'),
                          onPressed: () => _launchMap('google'),
                          style: OutlinedButton.styleFrom(
                            padding: EdgeInsets.symmetric(vertical: 12),
                          ),
                        ),
                      ),
                    ],
                  ),
                  SizedBox(height: 30),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoRow(
    IconData icon,
    String text, {
    bool isAction = false,
    VoidCallback? onTap,
  }) {
    return InkWell(
      onTap: onTap,
      child: Padding(
        padding: EdgeInsets.symmetric(vertical: 8),
        child: Row(
          children: [
            Icon(
              icon,
              color: isAction ? AppConstants.primaryColor : Colors.grey,
            ),
            SizedBox(width: 12),
            Expanded(
              child: Text(
                text,
                style: TextStyle(
                  fontSize: 16,
                  color: isAction
                      ? AppConstants.primaryColor
                      : AppConstants.textColor,
                  fontWeight: isAction ? FontWeight.bold : FontWeight.normal,
                ),
              ),
            ),
            if (isAction)
              Icon(
                Icons.arrow_forward_ios,
                size: 16,
                color: AppConstants.primaryColor,
              ),
          ],
        ),
      ),
    );
  }

  void _launchPhone(String phone) async {
    final Uri url = Uri.parse('tel:$phone');
    if (await canLaunchUrl(url)) {
      await launchUrl(url);
    }
  }

  void _launchMap(String type) async {
    final lat = widget.pedido.latitud;
    final lng = widget.pedido.longitud;

    if (lat == null || lng == null) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text('Ubicación no disponible')));
      return;
    }

    Uri url;
    if (type == 'waze') {
      url = Uri.parse('https://waze.com/ul?ll=$lat,$lng&navigate=yes');
    } else {
      url = Uri.parse(
        'https://www.google.com/maps/search/?api=1&query=$lat,$lng',
      );
    }

    if (await canLaunchUrl(url)) {
      await launchUrl(url, mode: LaunchMode.externalApplication);
    }
  }

  String _getButtonText(String? status) {
    switch (status) {
      case 'ASIGNADO':
        return 'Llegué al Restaurante';
      case 'EN_CAMINO_REST':
        return 'Recogí Pedido';
      case 'EN_RESTAURANTE':
        return 'Llegué al Cliente';
      case 'EN_CAMINO_CLIENTE':
        return 'Entregado';
      case 'ENTREGADO':
        return 'Pedido Completado';
      default:
        return 'Actualizar Estado';
    }
  }

  Color _getButtonColor(String? status) {
    if (status == 'ENTREGADO') return Colors.green;
    return AppConstants.primaryColor;
  }

  Future<void> _handleStatusUpdate(BuildContext context, ApiService api) async {
    String? nextStatus;
    String currentStatus = widget.pedido.estadoDelivery ?? 'ASIGNADO';

    switch (currentStatus) {
      case 'ASIGNADO':
        nextStatus = 'EN_CAMINO_REST';
        break;
      case 'EN_CAMINO_REST':
        nextStatus = 'EN_RESTAURANTE';
        break;
      case 'EN_RESTAURANTE':
        nextStatus = 'EN_CAMINO_CLIENTE';
        break;
      case 'EN_CAMINO_CLIENTE':
        nextStatus = 'ENTREGADO';
        break;
      case 'ENTREGADO':
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Este pedido ya fue entregado.')),
        );
        return;
    }

    if (nextStatus != null) {
      bool confirm =
          await showDialog(
            context: context,
            builder: (context) => AlertDialog(
              title: Text('Confirmar Acción'),
              content: Text(
                '¿Estás seguro de cambiar el estado a: ${_getButtonText(currentStatus)}?',
              ),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(context, false),
                  child: Text('Cancelar', style: TextStyle(color: Colors.grey)),
                ),
                ElevatedButton(
                  onPressed: () => Navigator.pop(context, true),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppConstants.primaryColor,
                  ),
                  child: Text(
                    'Confirmar',
                    style: TextStyle(color: Colors.white),
                  ),
                ),
              ],
            ),
          ) ??
          false;

      if (!confirm) return;

      // Show loading dialog
      showDialog(
        context: context,
        barrierDismissible: false,
        builder: (context) => Center(child: CircularProgressIndicator()),
      );

      bool success = await api.actualizarEstadoDelivery(
        widget.pedido.numero,
        nextStatus,
      );

      Navigator.pop(context); // Dismiss loading dialog

      if (success) {
        setState(() {
          widget.pedido.estadoDelivery = nextStatus;
        });
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Row(
              children: [
                Icon(Icons.check_circle, color: Colors.white),
                SizedBox(width: 8),
                Text('Estado actualizado correctamente'),
              ],
            ),
            backgroundColor: Colors.green,
            behavior: SnackBarBehavior.floating,
          ),
        );
        if (nextStatus == 'ENTREGADO') {
          Navigator.pop(context); // Return to dashboard
        }
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error al actualizar estado'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }
}
