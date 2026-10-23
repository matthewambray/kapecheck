import 'package:flutter/material.dart';
import '../constants/app_colors.dart';
import '../widgets/app_button.dart';
import '../widgets/app_text_field.dart';
import '../widgets/panel.dart';

/// The four essential states (plus idle and a plain list view).
///
/// The form flow uses: idle -> loading -> success | error.
/// The "My reports" view shows EMPTY when no report exists yet.
enum ReportUiState { idle, loading, success, empty, error }

class _SubmittedReport {
  final String reference;
  final String title;
  final String category;
  final DateTime submittedAt;

  const _SubmittedReport({
    required this.reference,
    required this.title,
    required this.category,
    required this.submittedAt,
  });
}

/// Lets a user report a wrong or unexpected KapeCheck result
/// (for example a wrong bean type or a non-bean image accepted as a bean).
///
/// Submission is SIMULATED with Future.delayed: nothing is sent to the
/// backend or saved in PostgreSQL yet.
class ReportFormScreen extends StatefulWidget {
  const ReportFormScreen({super.key});

  @override
  State<ReportFormScreen> createState() => _ReportFormScreenState();
}

class _ReportFormScreenState extends State<ReportFormScreen> {
  static const List<String> _categories = [
    'Wrong bean type',
    'Wrong defect result',
    'Not a coffee bean accepted as a bean',
    'App problem',
    'Other',
  ];

  final _formKey = GlobalKey<FormState>();
  final _titleController = TextEditingController();
  final _descriptionController = TextEditingController();
  final _analysisIdController = TextEditingController();

  String? _category;
  bool _simulateFailure = false; // demo switch for the Error state
  bool _showList = false; // false = New report tab, true = My reports tab
  ReportUiState _uiState = ReportUiState.idle;

  final List<_SubmittedReport> _reports = [];
  int _nextNumber = 1;
  String? _lastReference;
  int _formResetCount = 0; // new key = fresh dropdown after a reset

  @override
  void dispose() {
    _titleController.dispose();
    _descriptionController.dispose();
    _analysisIdController.dispose();
    super.dispose();
  }

  // ---------------- logic ----------------

  Future<void> _submitReport() async {
    if (_uiState == ReportUiState.loading) return; // block duplicate taps
    if (!(_formKey.currentState?.validate() ?? false)) return;

    setState(() => _uiState = ReportUiState.loading);
    try {
      await Future<void>.delayed(const Duration(seconds: 3));
      if (_simulateFailure) throw Exception('Simulated failure');
      if (!mounted) return;

      final reference = 'KC-${_nextNumber.toString().padLeft(4, '0')}';
      _nextNumber++;
      setState(() {
        _reports.insert(
          0,
          _SubmittedReport(
            reference: reference,
            title: _titleController.text.trim(),
            category: _category ?? 'Other',
            submittedAt: DateTime.now(),
          ),
        );
        _lastReference = reference;
        _uiState = ReportUiState.success;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        // The failure is one-time, so pressing Retry can succeed.
        _simulateFailure = false;
        _uiState = ReportUiState.error;
      });
    }
  }

  void _startNewReport() {
    setState(() {
      _titleController.clear();
      _descriptionController.clear();
      _analysisIdController.clear();
      _category = null;
      _uiState = ReportUiState.idle;
      _showList = false;
      _formResetCount++;
    });
    // Clear leftover validation messages once the form is on screen again.
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _formKey.currentState?.reset();
    });
  }

  // ---------------- validators ----------------

  String? _validateTitle(String? value) {
    final text = (value ?? '').trim();
    if (text.isEmpty) return 'Enter a report title.';
    if (text.length < 5) return 'Title must be at least 5 characters.';
    if (text.length > 80) return 'Title must be 80 characters or fewer.';
    return null;
  }

  String? _validateDescription(String? value) {
    final text = (value ?? '').trim();
    if (text.isEmpty) return 'Describe what went wrong.';
    if (text.length < 15) return 'Please write at least 15 characters.';
    return null;
  }

  String? _validateAnalysisId(String? value) {
    final text = (value ?? '').trim();
    if (text.isEmpty) return null; // optional
    if (!RegExp(r'^\d+$').hasMatch(text)) {
      return 'Use numbers only, or leave this blank.';
    }
    return null;
  }

  // ---------------- build ----------------

  @override
  Widget build(BuildContext context) {
    final busy = _uiState == ReportUiState.loading;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Report a Problem'),
        backgroundColor: AppColors.sidebarGreen,
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SegmentedButton<bool>(
                  segments: [
                    const ButtonSegment(
                      value: false,
                      label: Text('New report'),
                      icon: Icon(Icons.edit_note),
                    ),
                    ButtonSegment(
                      value: true,
                      label: Text('My reports (${_reports.length})'),
                      icon: const Icon(Icons.inbox_outlined),
                    ),
                  ],
                  selected: {_showList},
                  onSelectionChanged: busy
                      ? null
                      : (value) => setState(() => _showList = value.first),
                ),
                const SizedBox(height: 20),
                if (_showList) _buildReportList() else _buildNewReport(),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildNewReport() {
    if (_uiState == ReportUiState.success) return _buildSuccess();
    return _buildForm();
  }

  // ---- idle / loading / error: the form stays on screen ----

  Widget _buildForm() {
    final busy = _uiState == ReportUiState.loading;

    return Form(
      key: _formKey,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (_uiState == ReportUiState.error) ...[
            _buildErrorBanner(),
            const SizedBox(height: 16),
          ],
          const Text(
            'Tell us what went wrong',
            style: TextStyle(
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: AppColors.ink,
            ),
          ),
          const SizedBox(height: 6),
          const Text(
            'Reports about a wrong result help improve the model.',
            style: TextStyle(color: Colors.black54),
          ),
          const SizedBox(height: 20),
          AppTextField(
            controller: _titleController,
            hint: 'Report title',
            icon: Icons.title,
            enabled: !busy,
            validator: _validateTitle,
          ),
          Padding(
            padding: const EdgeInsets.only(bottom: 16),
            child: DropdownButtonFormField<String>(
              key: ValueKey(_formResetCount),
              initialValue: _category,
              items: [
                for (final c in _categories)
                  DropdownMenuItem(value: c, child: Text(c)),
              ],
              onChanged: busy ? null : (v) => setState(() => _category = v),
              validator: (v) => v == null ? 'Choose a category.' : null,
              isExpanded: true,
              decoration: InputDecoration(
                prefixIcon: const Icon(Icons.category_outlined),
                hintText: 'Category',
                filled: true,
                fillColor: Colors.white,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(10),
                  borderSide: BorderSide.none,
                ),
              ),
            ),
          ),
          AppTextField(
            controller: _descriptionController,
            hint: 'Describe the problem',
            icon: Icons.notes,
            maxLines: 4,
            enabled: !busy,
            validator: _validateDescription,
          ),
          AppTextField(
            controller: _analysisIdController,
            hint: 'Related analysis ID (optional)',
            icon: Icons.tag,
            enabled: !busy,
            validator: _validateAnalysisId,
          ),
          SwitchListTile(
            contentPadding: EdgeInsets.zero,
            activeThumbColor: AppColors.green,
            title: const Text('Simulate a server failure (demo only)'),
            subtitle: const Text('Shows the Error state on the next submit.'),
            value: _simulateFailure,
            onChanged: busy ? null : (v) => setState(() => _simulateFailure = v),
          ),
          const SizedBox(height: 8),
          AppButton(
            label: 'Submit report',
            loadingLabel: 'Sending report...',
            icon: Icons.send,
            isLoading: busy,
            onPressed: busy ? null : _submitReport,
          ),
          if (busy)
            const Padding(
              padding: EdgeInsets.only(top: 12),
              child: Text(
                'Please wait. Your report is being sent...',
                style: TextStyle(color: Colors.black54),
              ),
            ),
          const SizedBox(height: 12),
          const Text(
            'Simulated: reports are kept on this screen only and are not '
            'sent to the server yet.',
            style: TextStyle(fontSize: 12, color: Colors.black45),
          ),
        ],
      ),
    );
  }

  // ---- ERROR ----

  Widget _buildErrorBanner() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0xFFFDECEA),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFFE0523B)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.error_outline, color: Color(0xFFE0523B)),
              SizedBox(width: 10),
              Expanded(
                child: Text(
                  'Could not send your report',
                  style: TextStyle(
                    fontWeight: FontWeight.bold,
                    color: AppColors.ink,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          const Text(
            'The server did not respond (simulated failure). Your text was '
            'kept. Press Retry, or edit the report below.',
          ),
          const SizedBox(height: 12),
          AppButton(
            label: 'Retry',
            icon: Icons.refresh,
            onPressed: _submitReport,
          ),
        ],
      ),
    );
  }

  // ---- SUCCESS ----

  Widget _buildSuccess() {
    return SizedBox(
      width: double.infinity,
      child: Panel(
      child: Column(
        children: [
          const Icon(Icons.check_circle, color: AppColors.green, size: 56),
          const SizedBox(height: 12),
          const Text(
            'Report sent',
            style: TextStyle(
              fontSize: 22,
              fontWeight: FontWeight.bold,
              color: AppColors.ink,
            ),
          ),
          const SizedBox(height: 8),
          Text('Reference number: ${_lastReference ?? '-'}'),
          const SizedBox(height: 8),
          const Text(
            'Thank you. Your report was recorded (simulated, not saved to '
            'the database yet).',
            textAlign: TextAlign.center,
            style: TextStyle(color: Colors.black54),
          ),
          const SizedBox(height: 20),
          AppButton(
            label: 'View my reports',
            icon: Icons.inbox_outlined,
            onPressed: () => setState(() => _showList = true),
          ),
          const SizedBox(height: 10),
          TextButton(
            onPressed: _startNewReport,
            child: const Text('Send another report'),
          ),
        ],
      ),
    ),
    );
  }

  // ---- EMPTY (and the plain list) ----

  Widget _buildReportList() {
    if (_reports.isEmpty) return _buildEmpty();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        for (final report in _reports) ...[
          SizedBox(
            width: double.infinity,
            child: Panel(
            padding: const EdgeInsets.all(16),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(Icons.flag_outlined, color: AppColors.green),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        report.title,
                        style: const TextStyle(
                          fontWeight: FontWeight.bold,
                          color: AppColors.ink,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        '${report.reference} | ${report.category}',
                        style: const TextStyle(color: Colors.black54),
                      ),
                      Text(
                        _formatDate(report.submittedAt),
                        style: const TextStyle(
                          fontSize: 12,
                          color: Colors.black45,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          ),
          const SizedBox(height: 10),
        ],
        TextButton.icon(
          onPressed: () => setState(_reports.clear),
          icon: const Icon(Icons.delete_outline),
          label: const Text('Clear my reports'),
        ),
      ],
    );
  }

  Widget _buildEmpty() {
    return SizedBox(
      width: double.infinity,
      child: Panel(
      child: Column(
        children: [
          const Icon(Icons.inbox_outlined, size: 56, color: Colors.black38),
          const SizedBox(height: 12),
          const Text(
            'No reports yet',
            style: TextStyle(
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: AppColors.ink,
            ),
          ),
          const SizedBox(height: 8),
          const Text(
            'You have not sent any reports. When you do, they will be listed here.',
            textAlign: TextAlign.center,
            style: TextStyle(color: Colors.black54),
          ),
          const SizedBox(height: 20),
          AppButton(
            label: 'Write a report',
            icon: Icons.edit_note,
            onPressed: _startNewReport,
          ),
        ],
      ),
    ),
    );
  }

  String _formatDate(DateTime d) {
    String two(int n) => n.toString().padLeft(2, '0');
    return '${d.year}-${two(d.month)}-${two(d.day)} ${two(d.hour)}:${two(d.minute)}';
  }
}
