import 'dart:convert';
import 'dart:typed_data';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';

import '../constants/api_constants.dart';
import '../models/analysis.dart';
import '../models/classification_result.dart';
import '../models/dashboard_data.dart';

/// Thrown when the server rejects the login token (expired or invalid).
class SessionExpiredException implements Exception {}

/// All communication with the FastAPI backend.
class ApiService {
  ApiService._();

  static Uri _uri(String path) => Uri.parse("${ApiConstants.baseUrl}$path");

  // ---------------- auth ----------------

  static Future<Map<String, dynamic>> register({
    required String email,
    required String username,
    required String password,
  }) async {
    final response = await http.post(
      _uri(ApiConstants.register),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Content-Type": "application/json"
      },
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
      _uri(ApiConstants.login),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Content-Type": "application/x-www-form-urlencoded"
      },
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

  // ---------------- classification ----------------

  /// Uploads a bean image to POST /api/classify.
  static Future<ClassificationResult> classify({
    required String token,
    required Uint8List bytes,
    required String filename,
  }) async {
    final isPng = filename.toLowerCase().endsWith('.png');
    final request = http.MultipartRequest('POST', _uri(ApiConstants.classify))
      ..headers['Authorization'] = 'Bearer $token'
      ..headers['ngrok-skip-browser-warning'] = 'true'
      ..files.add(
        http.MultipartFile.fromBytes(
          'file',
          bytes,
          filename: filename,
          contentType: MediaType('image', isPng ? 'png' : 'jpeg'),
        ),
      );

    final streamed = await request.send();
    final response = await http.Response.fromStream(streamed);

    if (response.statusCode == 200) {
      return ClassificationResult.fromJson(
        jsonDecode(response.body) as Map<String, dynamic>,
      );
    }
    if (response.statusCode == 401) {
      throw SessionExpiredException();
    }
    String message = "Classification failed.";
    try {
      final body = jsonDecode(response.body);
      message = body["detail"]?.toString() ?? message;
    } catch (_) {}
    throw Exception(message);
  }

  // ---------------- dashboard + history ----------------

  static Future<dynamic> _authedGet(String path, String token) async {
    final response = await http.get(
      _uri(path),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Authorization": "Bearer $token"
      },
    );
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    }
    if (response.statusCode == 401) {
      throw SessionExpiredException();
    }
    throw Exception("Request failed (${response.statusCode}).");
  }

  static Future<DashboardData> dashboard(String token) async {
    final data = await _authedGet(ApiConstants.dashboard, token);
    return DashboardData.fromJson(data as Map<String, dynamic>);
  }

  static Future<List<Analysis>> history(String token, {int limit = 100}) async {
    final data = await _authedGet("${ApiConstants.history}?limit=$limit", token);
    final items = <Analysis>[];
    for (final item in data as List) {
      items.add(Analysis.fromJson(item as Map<String, dynamic>));
    }
    return items;
  }
}
