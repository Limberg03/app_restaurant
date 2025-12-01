import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter/material.dart';
import '../utils/constants.dart';
import '../models/pedido.dart';

class ApiService with ChangeNotifier {
  List<Pedido> _pedidos = [];
  bool _isLoading = false;

  List<Pedido> get pedidos => _pedidos;
  bool get isLoading => _isLoading;

  Future<void> fetchPedidosAsignados(int conductorId) async {
    _isLoading = true;
    notifyListeners();

    try {
      final response = await http.get(
        Uri.parse(
          '${AppConstants.apiUrl}/conductores/$conductorId/pedidos?estado=confirmado',
        ), // O 'asignado'
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = json.decode(response.body);
        _pedidos = data.map((json) => Pedido.fromJson(json)).toList();
      }
    } catch (e) {
      print("Error fetching pedidos: $e");
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> actualizarEstadoPedido(
    String numeroPedido,
    String nuevoEstado,
  ) async {
    try {
      final response = await http.put(
        Uri.parse('${AppConstants.apiUrl}/pedidos/$numeroPedido'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({'estado': nuevoEstado}),
      );

      return response.statusCode == 200;
    } catch (e) {
      print("Error updating status: $e");
      return false;
    }
  }

  Future<bool> actualizarEstadoDelivery(
    String numeroPedido,
    String nuevoEstado,
  ) async {
    try {
      final response = await http.put(
        Uri.parse('${AppConstants.apiUrl}/pedidos/$numeroPedido/delivery'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({'estado_delivery': nuevoEstado}),
      );

      if (response.statusCode == 200) {
        // Refresh orders locally if needed
        return true;
      }
      return false;
    } catch (e) {
      print("Error updating delivery status: $e");
      return false;
    }
  }

  Future<bool> rechazarPedido(String numeroPedido, int conductorId) async {
    try {
      final response = await http.post(
        Uri.parse(
          '${AppConstants.apiUrl}/pedidos/$numeroPedido/rechazar?conductor_id=$conductorId',
        ),
      );
      return response.statusCode == 200;
    } catch (e) {
      print("Error rejecting pedido: $e");
      return false;
    }
  }

  Future<bool> actualizarUbicacion(
    int conductorId,
    double lat,
    double lng,
  ) async {
    try {
      final response = await http.put(
        Uri.parse('${AppConstants.apiUrl}/conductores/$conductorId'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({'latitud_actual': lat, 'longitud_actual': lng}),
      );
      return response.statusCode == 200;
    } catch (e) {
      print("Error updating location: $e");
      return false;
    }
  }

  Future<List<Pedido>> fetchHistorialPedidos(int conductorId) async {
    try {
      final response = await http.get(
        Uri.parse(
          '${AppConstants.apiUrl}/conductores/$conductorId/pedidos?estado=entregado',
        ),
      );
      if (response.statusCode == 200) {
        final List<dynamic> data = json.decode(response.body);
        // Backend returns list of dicts, Pedido.fromJson expects dict
        // Note: Backend returns simplified dicts in /pedidos endpoint,
        // but let's assume it matches enough or we might need to adjust Pedido.fromJson
        // Actually backend /conductores/{id}/pedidos returns a specific dict structure.
        // Let's check backend response structure again.
        // Backend returns: id, numero, estado, total, direccion, items, fecha_creacion
        // Pedido.fromJson needs: id, numero, items, total, estado...
        // It seems compatible.
        return data.map((json) => Pedido.fromJson(json)).toList();
      }
    } catch (e) {
      print("Error fetching history: $e");
    }
    return [];
  }

  Future<Map<String, dynamic>?> fetchEstadisticas(int conductorId) async {
    try {
      final response = await http.get(
        Uri.parse(
          '${AppConstants.apiUrl}/conductores/$conductorId/estadisticas',
        ),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
    } catch (e) {
      print("Error fetching stats: $e");
    }
    return null;
  }
}
