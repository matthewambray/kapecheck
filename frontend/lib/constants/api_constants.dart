/// Backend address and endpoint paths.
class ApiConstants {
  ApiConstants._();

  // NOTE: If you're testing on an Android emulator (not Flutter Web),
  // change this to "http://10.0.2.2:8000" instead. The emulator can't
  // reach your PC's "127.0.0.1" directly, 10.0.2.2 is its special
  // alias for your actual machine. Flutter Web works fine as-is.
  static const String baseUrl = "https://providing-swoosh-degree.ngrok-free.dev";

  static const String register = "/auth/register";
  static const String login = "/auth/jwt/login";
  static const String classify = "/api/classify";
  static const String history = "/api/history";
  static const String dashboard = "/api/dashboard";
}
