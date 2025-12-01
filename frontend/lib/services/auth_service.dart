import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:flutter/material.dart';
import '../utils/constants.dart';
import '../models/conductor.dart';

class AuthService with ChangeNotifier {
  Conductor? _conductor;
  bool _isLoading = false;

  Conductor? get conductor => _conductor;
  bool get isLoading => _isLoading;

  Future<bool> login(String email, String password) async {
    _isLoading = true;
    notifyListeners();

    try {
      final response = await http.post(
        Uri.parse('${AppConstants.apiUrl}/conductores/login'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'email': email,
          'password': password,
        }),
      );

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        if (data['success']) {
          _conductor = Conductor.fromJson(data['conductor']);
          await _saveToPrefs();
          notifyListeners();
          return true;
        }
      }
    } catch (e) {
      print("Error en login: $e");
    } finally {
      _isLoading = false;
      notifyListeners();
    }
    return false;
  }

  Future<void> logout() async {
    _conductor = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.clear();
    notifyListeners();
  }

  Future<void> _saveToPrefs() async {
    if (_conductor != null) {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('conductor_data', json.encode(_conductor!.toJson()));
    }
  }

  Future<void> tryAutoLogin() async {
    final prefs = await SharedPreferences.getInstance();
    if (prefs.containsKey('conductor_data')) {
      final data = json.decode(prefs.getString('conductor_data')!);
      _conductor = Conductor.fromJson(data);
      notifyListeners();
    }
  }
}
