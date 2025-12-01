import 'package:flutter/material.dart';

class AppConstants {
  // Para Android Emulator usar 10.0.2.2
  // Para iOS Simulator usar 127.0.0.1
  // Para dispositivo físico usar la IP de tu PC (ej: 192.168.1.X)
  static const String apiUrl = "http://192.168.1.6:8000";

  // Colores (Basados en las imágenes de referencia - Light Theme)
  static const Color primaryColor = Color(0xFF1976D2); // Azul profesional
  static const Color backgroundColor = Color(
    0xFFF5F5F5,
  ); // Gris muy claro de fondo
  static const Color cardColor = Colors.white; // Tarjetas blancas
  static const Color textColor = Color(0xFF212121); // Texto casi negro
  static const Color secondaryTextColor = Color(
    0xFF757575,
  ); // Gris para subtítulos
  static const Color accentColor = Color(
    0xFF2196F3,
  ); // Azul más claro para botones secundarios
  static const Color successColor = Color(0xFF4CAF50); // Verde para confirmar
  static const Color errorColor = Color(0xFFE53935); // Rojo para cancelar
}
