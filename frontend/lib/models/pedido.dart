import 'conductor.dart';

class Pedido {
  final int id;
  final String numero;
  final List<dynamic> items;
  final double total;
  final String estado;
  String? estadoDelivery; // Mutable for UI updates
  final String? metodoPago;
  final String? direccion;
  final double? latitud;
  final double? longitud;
  final Conductor? conductor;

  Pedido({
    required this.id,
    required this.numero,
    required this.items,
    required this.total,
    required this.estado,
    this.estadoDelivery,
    this.metodoPago,
    this.direccion,
    this.latitud,
    this.longitud,
    this.conductor,
  });

  factory Pedido.fromJson(Map<String, dynamic> json) {
    return Pedido(
      id: json['id'],
      numero: json['numero'],
      items: json['items'] ?? [],
      total: (json['total'] as num).toDouble(),
      estado: json['estado'],
      estadoDelivery: json['estado_delivery'],
      metodoPago: json['metodo_pago'],
      direccion: json['direccion'],
      latitud: json['latitud'],
      longitud: json['longitud'],
      conductor: json['conductor'] != null
          ? Conductor.fromJson(json['conductor'])
          : null,
    );
  }
}
