import 'package:flutter/material.dart';

/// Terms and Conditions screen for Kapecheck.
///
/// Usage (from your sign-up screen):
///
///   final accepted = await Navigator.push<bool>(
///     context,
///     MaterialPageRoute(builder: (_) => const TermsAndConditionsScreen()),
///   );
///   if (accepted == true) setState(() => _agreed = true);
///
/// Returns `true` when the user taps "I Agree", otherwise `null`.
class TermsAndConditionsScreen extends StatelessWidget {
  const TermsAndConditionsScreen({super.key});

  // Colors matched to the Kapecheck sign-up page
  static const Color _background = Color(0xFFF6F2E9);
  static const Color _green = Color(0xFF2E4A35);
  static const Color _textDark = Color(0xFF1B1B1B);
  static const Color _textMuted = Color(0xFF6B6B6B);

  static const String _lastUpdated = 'October 23, 2026';
  static const String _contactEmail = 'kapecheck.support@gmail.com'; // TODO: change

  static const List<_TermsSection> _sections = [
    _TermsSection(
      title: '1. Acceptance of Terms',
      body:
          'By creating an account and using Kapecheck, you agree to these Terms and Conditions. '
          'If you do not agree, please do not sign up or use the app.',
    ),
    _TermsSection(
      title: '2. Description of the Service',
      body:
          'Kapecheck is a mobile system that classifies coffee bean type and detects bean defects '
          'from images you upload or capture, using a machine learning model.',
    ),
    _TermsSection(
      title: '3. User Accounts',
      body:
          'You must provide accurate information when signing up (name, email, and username). '
          'You are responsible for keeping your password secure and for all activity under your account. '
          'We may suspend or remove accounts that violate these terms.',
    ),
    _TermsSection(
      title: '4. Acceptable Use',
      body:
          'You agree to upload only relevant images of coffee beans. You must not misuse the system, '
          'attempt to hack or overload it, or upload illegal, harmful, or inappropriate content.',
    ),
    _TermsSection(
      title: '5. Accuracy Disclaimer',
      body:
          'Classification and defect detection results are predictions made by an AI model and may not '
          'always be 100% accurate. Results are meant to be used as a guide only and are not a final, '
          'certified, or official grading for commercial purposes.',
    ),
    _TermsSection(
      title: '6. Data and Privacy',
      body:
          'We collect your name, email, username, uploaded images, and classification results. '
          'This data is used for account management, system operation, and to improve and evaluate '
          'the model for academic and research purposes. We will not sell or share your personal '
          'information without your consent, except where required by law. We handle personal data '
          'in accordance with the Data Privacy Act of 2012 (RA 10173).',
    ),
    _TermsSection(
      title: '7. Intellectual Property',
      body:
          'The Kapecheck system, its design, and its model belong to the developers. You keep ownership '
          'of the images you upload, but you allow Kapecheck to process them and use them to improve '
          'the system.',
    ),
    _TermsSection(
      title: '8. Limitation of Liability',
      body:
          'The developers are not responsible for any loss, damage, or decision made based on the '
          'results provided by Kapecheck. The service is provided "as is" without warranties of any kind.',
    ),
    _TermsSection(
      title: '9. Changes to the Terms',
      body:
          'We may update these terms from time to time. Continued use of Kapecheck after changes '
          'means you accept the updated terms.',
    ),
    _TermsSection(
      title: '10. Contact Us',
      body: 'If you have questions or concerns about these terms, contact us at $_contactEmail.',
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: _background,
      appBar: AppBar(
        backgroundColor: _background,
        elevation: 0,
        scrolledUnderElevation: 0,
        iconTheme: const IconThemeData(color: _green),
        centerTitle: true,
        title: const Text(
          'Terms and Conditions',
          style: TextStyle(
            color: _green,
            fontWeight: FontWeight.w700,
            fontSize: 18,
          ),
        ),
      ),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 600),
            child: Column(
              children: [
                Expanded(
                  child: Scrollbar(
                    child: ListView(
                      padding: const EdgeInsets.fromLTRB(24, 8, 24, 16),
                      children: [
                        const Text(
                          'Kapecheck',
                          style: TextStyle(
                            color: _textDark,
                            fontSize: 22,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        const SizedBox(height: 4),
                        const Text(
                          'Last updated: $_lastUpdated',
                          style: TextStyle(color: _textMuted, fontSize: 13),
                        ),
                        const SizedBox(height: 20),
                        for (final section in _sections) ...[
                          Text(
                            section.title,
                            style: const TextStyle(
                              color: _green,
                              fontSize: 16,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                          const SizedBox(height: 6),
                          Text(
                            section.body,
                            style: const TextStyle(
                              color: _textDark,
                              fontSize: 14.5,
                              height: 1.55,
                            ),
                          ),
                          const SizedBox(height: 20),
                        ],
                      ],
                    ),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(24, 8, 24, 20),
                  child: SizedBox(
                    width: double.infinity,
                    height: 50,
                    child: ElevatedButton(
                      onPressed: () => Navigator.of(context).pop(true),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: _green,
                        foregroundColor: Colors.white,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                      ),
                      child: const Text(
                        'I AGREE',
                        style: TextStyle(fontWeight: FontWeight.w700),
                      ),
                    ),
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

class _TermsSection {
  final String title;
  final String body;

  const _TermsSection({required this.title, required this.body});
}