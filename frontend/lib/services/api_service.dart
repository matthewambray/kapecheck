import 'dart:convert';
import 'dart:typed_data';

import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';
import 'package:flutter/foundation.dart' show kIsWeb;

import '../constants/api_constants.dart';
import '../models/analysis.dart';
import '../models/classification_result.dart';
import '../models/dashboard_data.dart';

/// Thrown when the server rejects the login token (expired or invalid).
class SessionExpiredException implements Exception {}

class ApiService {
  ApiService._();
  // NOTE: If you're testing on an Android emulator (not Flutter Web),
  // change this to "http://10.0.2.2:8000" instead — the emulator can't
  // reach your PC's "127.0.0.1" directly, 10.0.2.2 is its special
  // alias for your actual machine. Flutter Web works fine as-is.
  static Uri _uri(String path) => Uri.parse("${ApiConstants.baseUrl}$path");

    //---------REGISTER------------
  static Future<Map<String, dynamic>> register({
    required String email,
    required String username,
    required String password,
  }) async {
    final response = await http.post(
      _uri("/auth/register"),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Content-Type": "application/json",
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

  //--------------LOGIN-----------------
  static Future<String> login({
    required String email,
    required String password,
  }) async {
    final response = await http.post(
      Uri.parse("${ApiConstants.baseUrl}/auth/jwt/login"),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: {"username": email, "password": password},
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body) as Map<String, dynamic>;
      return data["access_token"] as String;
    }

    String message = "Login failed (${response.statusCode}).";
    try {
      final body = jsonDecode(response.body) as Map<String, dynamic>;
      message = body["detail"]?.toString() ?? message;
    } catch (_) {
      // The response may be non-JSON, such as an ngrok or server error page.
    }
    throw Exception(message);
  }

  //------------------CLASSIFICATION-----------------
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

  // ---------------- DASHBOARD + HISTORY ----------------

  static Future<dynamic> _authedGet(String path, String token) async {
    final response = await http.get(
      _uri(path),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Authorization": "Bearer $token",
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

  static Future<List<Analysis>> history(
    String token, {
    int limit = 100,
    String? beanType,
    String? defect,
  }) async {
    final params = <String, String>{'limit': '$limit'};
    if (beanType != null) params['bean_type'] = beanType;
    if (defect != null) params['defect'] = defect;
    final query = Uri(queryParameters: params).query;
    final data = await _authedGet("${ApiConstants.history}?$query", token);
    final items = <Analysis>[];
    for (final item in data as List) {
      items.add(Analysis.fromJson(item as Map<String, dynamic>));
    }
    return items;
  }

  //----------------GOOGLE LOGIN-----------------
  /// Sends the Google ID token to your backend, which should verify it
  /// with Google and return your app's own access token.
  ///
  /// NOTE: The endpoint "/auth/google" is an assumption. Your backend
  /// must have a matching route (and expect the "id_token" field),
  /// otherwise change the path/field name below to match it.
    static Future<String> googleLogin({
    String? idToken,
    String? accessToken,
  }) async {
    final response = await http.post(
      Uri.parse("${ApiConstants.baseUrl}/auth/google"),
      headers: {"Content-Type": "application/json"},
      body: jsonEncode({
        "id_token": idToken,
        "access_token": accessToken,
      }),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return data["access_token"] as String;
    } else {
      final body = jsonDecode(response.body);
      throw Exception(body["detail"]?.toString() ?? "Google login failed.");
    }
  }

  static Future<void> forgotPassword({required String email}) async {
    final response = await http.post(
      _uri("/auth/forgot-password"),
      headers: {"Content-Type": "application/json"},
      body: jsonEncode({"email": email}),
    );

    // The backend returns 202 whether or not the email exists
    if (response.statusCode != 202) {
      throw Exception("Could not send reset code.");
    }
  }

  static Future<void> resetPassword({
    required String email,
    required String code,
    required String password,
  }) async {
    final response = await http.post(
      _uri("/auth/reset-password"),
      headers: {"Content-Type": "application/json"},
      body: jsonEncode({"email": email, "code": code, "password": password}),
    );

    if (response.statusCode != 200) {
      final body = jsonDecode(response.body);
      throw Exception(body["detail"]?.toString() ?? "Reset failed.");
    }
  }

  //---------------- HISTORY: UPDATE + DELETE ----------------

  static String _detail(http.Response response, String fallback) {
    try {
      final body = jsonDecode(response.body);
      return body["detail"]?.toString() ?? fallback;
    } catch (_) {
      return fallback;
    }
  }

  /// DELETE /api/history/{id}: removes one of the user's own records.
  static Future<void> deleteAnalysis(String token, int id) async {
    final response = await http.delete(
      _uri("${ApiConstants.history}/$id"),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Authorization": "Bearer $token",
      },
    );
    if (response.statusCode == 204) return;
    if (response.statusCode == 401) throw SessionExpiredException();
    throw Exception(_detail(response, "Could not delete this record."));
  }

  /// PATCH /api/history/{id}: the user corrects the predicted defect category.
  static Future<void> correctAnalysis(
    String token,
    int id,
    String defectCategory,
  ) async {
    final response = await http.patch(
      _uri("${ApiConstants.history}/$id"),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Authorization": "Bearer $token",
        "Content-Type": "application/json",
      },
      body: jsonEncode({"defect_category": defectCategory}),
    );
    if (response.statusCode == 200) return;
    if (response.statusCode == 401) throw SessionExpiredException();
    throw Exception(_detail(response, "Could not update this record."));
  }

  //---------------- ACCOUNT: CHANGE PASSWORD ----------------

  /// POST /auth/change-password (logged-in user, needs the current password).
  static Future<void> changePassword({
    required String token,
    required String currentPassword,
    required String newPassword,
  }) async {
    final response = await http.post(
      _uri("/auth/change-password"),
      headers: {
        "ngrok-skip-browser-warning": "true",
        "Authorization": "Bearer $token",
        "Content-Type": "application/json",
      },
      body: jsonEncode({
        "current_password": currentPassword,
        "new_password": newPassword,
      }),
    );
    if (response.statusCode == 200) return;
    if (response.statusCode == 401) throw SessionExpiredException();
    throw Exception(_detail(response, "Could not change the password."));
  }
}