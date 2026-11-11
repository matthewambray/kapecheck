import 'package:flutter/material.dart';
import '../constants/app_colors.dart';
import '../routes/app_routes.dart';
import '../services/api_service.dart';
import '../widgets/app_button.dart';
import '../widgets/app_text_field.dart';
import '../widgets/auth_layout.dart';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _fullNameController = TextEditingController();
  final _emailController = TextEditingController();
  final _usernameController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();

  bool _agreedToTerms = false;
  bool _isLoading = false;
  String? _errorMessage;

  @override
  void dispose() {
    _fullNameController.dispose();
    _emailController.dispose();
    _usernameController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    super.dispose();
  }

  Future<void> _handleSignUp() async {
    setState(() {
      _errorMessage = null;
    });

    if (_passwordController.text != _confirmPasswordController.text) {
      setState(() {
        _errorMessage = "Passwords do not match.";
      });
      return;
    }

    if (!_agreedToTerms) {
      setState(() {
        _errorMessage = "Please agree to the Terms and Conditions.";
      });
      return;
    }

    setState(() {
      _isLoading = true;
    });

    try {
      // NOTE: "Full Name" is collected here but not sent yet. The
      // backend's User table doesn't have a full_name column yet.
      await ApiService.register(
        email: _emailController.text.trim(),
        username: _usernameController.text.trim(),
        password: _passwordController.text,
      );

      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Account created! Please log in.')),
      );
      AppRoutes.toLogin(context);
    } catch (e) {
      setState(() {
        _errorMessage = "Sign up failed. That email or username may already be taken.";
      });
    } finally {
      if (mounted) {
        setState(() {
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return AuthLayout(
      heading: 'Create Your Account',
      subheading: 'Sign up to start classifying coffee bean defects.',
      children: [
        AppTextField(
          controller: _fullNameController,
          hint: 'Full Name',
          icon: Icons.person_outline,
        ),
        AppTextField(
          controller: _emailController,
          hint: 'Email Address',
          icon: Icons.email_outlined,
        ),
        AppTextField(
          controller: _usernameController,
          hint: 'Username',
          icon: Icons.alternate_email,
        ),
        AppTextField(
          controller: _passwordController,
          hint: 'Password',
          icon: Icons.lock_outline,
          obscure: true,
        ),
        AppTextField(
          controller: _confirmPasswordController,
          hint: 'Confirm Password',
          icon: Icons.lock_outline,
          obscure: true,
        ),
        Row(
          children: [
            Checkbox(
              value: _agreedToTerms,
              onChanged: (value) {
                setState(() {
                  _agreedToTerms = value ?? false;
                });
              },
            ),
            const Expanded(
              child: Text('I agree to the Terms and Conditions'),
            ),
          ],
        ),
        if (_errorMessage != null) ...[
          const SizedBox(height: 8),
          Text(_errorMessage!, style: const TextStyle(color: AppColors.danger)),
        ],
        const SizedBox(height: 16),
        AppButton(
          label: 'SIGN UP',
          isLoading: _isLoading,
          onPressed: _isLoading ? null : _handleSignUp,
        ),
        const SizedBox(height: 20),
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Text(
              'Already have an account? ',
              style: TextStyle(color: AppColors.muted),
            ),
            GestureDetector(
              onTap: () => AppRoutes.toLogin(context),
              child: const Text(
                'Log in',
                style: TextStyle(
                  color: AppColors.green,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ],
        ),
      ],
    );
  }
}
