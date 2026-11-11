import 'package:flutter/material.dart';
import '../constants/app_colors.dart';
import '../routes/app_routes.dart';
import '../widgets/app_sidebar.dart';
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

  void _logout() {
    AppRoutes.toLogin(context);
  }

  void _sessionExpired() {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text("Your session expired. Please log in again.")),
    );
    _logout();
  }

  // Pages are rebuilt whenever you switch to them, so the dashboard and
  // history always show fresh data after a new classification.
  Widget _buildPage() {
    switch (_index) {
      case 1:
        return ClassifyScreen(token: widget.token, onSessionExpired: _sessionExpired);
      case 2:
        return HistoryScreen(token: widget.token, onSessionExpired: _sessionExpired);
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
    return LayoutBuilder(builder: (context, constraints) {
      final wide = constraints.maxWidth >= 800;

      if (wide) {
        return Scaffold(
          body: Row(
            children: [
              AppSidebar(
                selectedIndex: _index,
                onSelect: _goTo,
                onLogout: _logout,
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
            onLogout: _logout,
          ),
        ),
        body: _buildPage(),
      );
    });
  }
}
