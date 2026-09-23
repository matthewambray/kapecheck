import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  // NOTE: If you're testing on an Android emulator (not Flutter Web),
  // change this to "http://10.0.2.2:8000" instead — the emulator can't
  // reach your PC's "127.0.0.1" directly, 10.0.2.2 is its special
  // alias for your actual machine. Flutter Web works fine as-is.
  static const String baseUrl = "http://127.0.0.1:8000";

  static Future<Map<String, dynamic>> register({
    required String email,
    required String username,
    required String password,
  }) async {
    final response = await http.post(
      Uri.parse("$baseUrl/auth/register"),
      headers: {"Content-Type": "application/json"},
      body: jsonEncode({
        "email": email,
        "username": username,
        "password": password,
      }),
    );

    if (response.statusCode == 201) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    } else {
      final body = jsonDecode(response.body);
      throw Exception(body["detail"]?.toString() ?? "Registration failed.");
    }
  }

  static Future<String> login({
    required String email,
    required String password,
  }) async {
    final response = await http.post(
      Uri.parse("$baseUrl/auth/jwt/login"),
      headers: {"Content-Type": "application/x-www-form-urlencoded"},
      body: {
        "username": email,
        "password": password,
      },
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return data["access_token"] as String;
    } else {
      final body = jsonDecode(response.body);
      throw Exception(body["detail"]?.toString() ?? "Login failed.");
    }
  }
}