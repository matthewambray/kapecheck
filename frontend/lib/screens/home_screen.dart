import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../constants/app_colors.dart';
import '../routes/app_routes.dart';
import '../widgets/app_sidebar.dart';
import '../widgets/change_password_dialog.dart';
import 'classify_screen.dart';
import 'dashboard_screen.dart';
import 'history_screen.dart';

/// The logged-in app shell: a green sidebar (a drawer on narrow screens)
/// that switches between Dashboard, Classify Bean and History.
class HomeScreen extends StatefulWidget {
  final String token;

  const HomeScreen({super.key, required this.token});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _index = 0;

  void _goTo(int index) {
    // "Report a Problem" opens as its own screen through the named route.
    if (index == 3) {
      Navigator.pushNamed(context, '/report');
      return;
    }
    setState(() => _index = index);
  }

  /// Logs out immediately (also used when the session expires).
  /// Also forgets the email saved by "Remember Me" on the login screen.
  Future<void> _logout() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('saved_email');
    if (!mounted) return;
    AppRoutes.toLogin(context);
  }

  /// Asks the user to confirm before logging out. Used by the Logout button.
  Future<void> _confirmLogout() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Log out?'),
        content: const Text('Are you sure you want to log out of Kapecheck?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Cancel'),
          ),
          ElevatedButton(
            style: ElevatedButton.styleFrom(backgroundColor: AppColors.roast),
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Log out', style: TextStyle(color: Colors.white)),
          ),
        ],
      ),
    );

    if (confirmed == true && mounted) {
      _logout();
    }
  }

  /// Opens the "Change password" dialog (Update for the account).
  Future<void> _changePassword() async {
    final changed = await showDialog<bool>(
      context: context,
      builder: (ctx) => ChangePasswordDialog(
        token: widget.token,
        onSessionExpired: _sessionExpired,
      ),
    );
    if (changed == true && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Password updated.')),
      );
    }
  }

  void _sessionExpired() {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text("Your session expired. Please log in again."),
      ),
    );
    _logout();
  }

  // Pages are rebuilt whenever you switch to them, so the dashboard and
  // history always show fresh data after a new classification.
  Widget _buildPage() {
    switch (_index) {
      case 1:
        return ClassifyScreen(
          token: widget.token,
          onSessionExpired: _sessionExpired,
        );
      case 2:
        return HistoryScreen(
          token: widget.token,
          onSessionExpired: _sessionExpired,
        );
      default:
        return DashboardScreen(
          token: widget.token,
          onClassifyNew: () => _goTo(1),
          onViewHistory: () => _goTo(2),
          onSessionExpired: _sessionExpired,
        );
    }
  }

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final wide = constraints.maxWidth >= 800;

        if (wide) {
          return Scaffold(
            body: Row(
              children: [
                AppSidebar(
                  selectedIndex: _index,
                  onSelect: _goTo,
                  onLogout: _confirmLogout,
                  onChangePassword: _changePassword,
                ),
                Expanded(child: _buildPage()),
              ],
            ),
          );
        }

        return Scaffold(
          appBar: AppBar(
            title: Text(AppSidebar.titles[_index]),
            backgroundColor: AppColors.roast,
            foregroundColor: Colors.white,
          ),
          drawer: Drawer(
            backgroundColor: AppColors.roast,
            width: 260,
            child: AppSidebar(
              selectedIndex: _index,
              onSelect: (i) {
                Navigator.pop(context); // close the drawer
                _goTo(i);
              },
              onLogout: _confirmLogout,
              onChangePassword: () {
                Navigator.pop(context); // close the drawer
                _changePassword();
              },
            ),
          ),
          body: _buildPage(),
        );
      },
    );
  }
}
