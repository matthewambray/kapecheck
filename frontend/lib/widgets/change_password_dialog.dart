import 'package:flutter/material.dart';

import '../constants/app_colors.dart';
import '../services/api_service.dart';

/// "Change password" for a logged-in user. Pops `true` when the password
/// was changed.
class ChangePasswordDialog extends StatefulWidget {
  final String token;
  final VoidCallback onSessionExpired;

  const ChangePasswordDialog({
    super.key,
    required this.token,
    required this.onSessionExpired,
  });

  @override
  State<ChangePasswordDialog> createState() => _ChangePasswordDialogState();
}

class _ChangePasswordDialogState extends State<ChangePasswordDialog> {
  final _formKey = GlobalKey<FormState>();
  final _current = TextEditingController();
  final _new = TextEditingController();
  final _confirm = TextEditingController();

  bool _busy = false;
  bool _hide = true;
  String? _error;

  @override
  void dispose() {
    _current.dispose();
    _new.dispose();
    _confirm.dispose();
    super.dispose();
  }

  // Same rules as sign-up: 8+ characters, one uppercase letter, one number.
  String? _validateNew(String? value) {
    final p = value ?? '';
    if (p.length < 8) return 'At least 8 characters.';
    if (!p.contains(RegExp(r'[A-Z]'))) return 'Add at least one uppercase letter.';
    if (!p.contains(RegExp(r'[0-9]'))) return 'Add at least one number.';
    return null;
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await ApiService.changePassword(
        token: widget.token,
        currentPassword: _current.text,
        newPassword: _new.text,
      );
      if (mounted) Navigator.pop(context, true);
    } on SessionExpiredException {
      if (mounted) {
        Navigator.pop(context, false);
        widget.onSessionExpired();
      }
    } catch (e) {
      if (mounted) {
        setState(() => _error = e.toString().replaceFirst('Exception: ', ''));
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('Change password'),
      content: SizedBox(
        width: 360,
        child: SingleChildScrollView(
          child: Form(
            key: _formKey,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextFormField(
                  controller: _current,
                  obscureText: _hide,
                  decoration: const InputDecoration(labelText: 'Current password'),
                  validator: (v) => (v == null || v.isEmpty)
                      ? 'Enter your current password.'
                      : null,
                ),
                const SizedBox(height: 8),
                TextFormField(
                  controller: _new,
                  obscureText: _hide,
                  decoration: InputDecoration(
                    labelText: 'New password',
                    suffixIcon: IconButton(
                      tooltip: _hide ? 'Show passwords' : 'Hide passwords',
                      icon: Icon(
                        _hide ? Icons.visibility_outlined : Icons.visibility_off_outlined,
                      ),
                      onPressed: () => setState(() => _hide = !_hide),
                    ),
                  ),
                  validator: _validateNew,
                ),
                const SizedBox(height: 8),
                TextFormField(
                  controller: _confirm,
                  obscureText: _hide,
                  decoration: const InputDecoration(labelText: 'Confirm new password'),
                  validator: (v) =>
                      v != _new.text ? 'Passwords do not match.' : null,
                ),
                if (_error != null) ...[
                  const SizedBox(height: 12),
                  Text(_error!, style: const TextStyle(color: Colors.red)),
                ],
              ],
            ),
          ),
        ),
      ),
      actions: [
        TextButton(
          onPressed: _busy ? null : () => Navigator.pop(context, false),
          child: const Text('Cancel'),
        ),
        ElevatedButton(
          style: ElevatedButton.styleFrom(backgroundColor: AppColors.roast),
          onPressed: _busy ? null : _submit,
          child: _busy
              ? const SizedBox(
                  width: 18,
                  height: 18,
                  child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                )
              : const Text('Update password', style: TextStyle(color: Colors.white)),
        ),
      ],
    );
  }
}
