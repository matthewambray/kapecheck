import 'package:flutter/material.dart';
import '../constants/app_colors.dart';

/// The green navigation sidebar (also used inside the drawer on narrow screens).
class AppSidebar extends StatelessWidget {
  final int selectedIndex;
  final ValueChanged<int> onSelect;
  final VoidCallback onLogout;

  const AppSidebar({
    super.key,
    required this.selectedIndex,
    required this.onSelect,
    required this.onLogout,
  });

  static const List<String> titles = [
    'Dashboard',
    'Classify Bean',
    'History',
    'Report a Problem',
  ];
  static const List<IconData> icons = [
    Icons.dashboard_outlined,
    Icons.add_a_photo_outlined,
    Icons.history,
    Icons.flag_outlined,
  ];

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 220,
      color: AppColors.sidebarGreen,
      child: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Padding(
              padding: EdgeInsets.fromLTRB(20, 24, 20, 24),
              child: Row(
                children: [
                  Icon(Icons.coffee, color: Colors.white, size: 26),
                  SizedBox(width: 10),
                  Text(
                    'KapeCheck',
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
              ),
            ),
            for (var i = 0; i < titles.length; i++)
              _NavItem(
                icon: icons[i],
                label: titles[i],
                selected: selectedIndex == i,
                onTap: () => onSelect(i),
              ),
            const Spacer(),
            _NavItem(
              icon: Icons.logout,
              label: 'Logout',
              selected: false,
              onTap: onLogout,
            ),
            const SizedBox(height: 16),
          ],
        ),
      ),
    );
  }
}

class _NavItem extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool selected;
  final VoidCallback onTap;

  const _NavItem({
    required this.icon,
    required this.label,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 2),
      child: Material(
        color: selected ? const Color(0x26FFFFFF) : Colors.transparent,
        borderRadius: BorderRadius.circular(10),
        child: InkWell(
          borderRadius: BorderRadius.circular(10),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
            child: Row(
              children: [
                Icon(icon, color: Colors.white, size: 20),
                const SizedBox(width: 12),
                Text(
                  label,
                  style: TextStyle(
                    color: Colors.white,
                    fontWeight: selected ? FontWeight.w700 : FontWeight.w400,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
