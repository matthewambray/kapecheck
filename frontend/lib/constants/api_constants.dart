import 'package:flutter/foundation.dart' show kIsWeb;

/// Backend address and endpoint paths.
class ApiConstants {
  ApiConstants._();

  // Chrome / Flutter Web on the same PC as the backend:
  static const String _env = String.fromEnvironment('API_BASE_URL');
  static final String baseUrl =
      _env.isNotEmpty ? _env : (kIsWeb ? "http://127.0.0.1:8000" : "http://10.0.2.2:8000");

  // Android emulator: "http://10.0.2.2:8000"
  // Real phone via ngrok: "https://average-footboard-revisit.ngrok-free.dev"

  static const String register = "/auth/register";
  static const String login = "/auth/jwt/login";
  static const String classify = "/api/classify";
  static const String history = "/api/history";
  static const String dashboard = "/api/dashboard";
}