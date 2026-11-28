import 'dart:typed_data';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../constants/app_colors.dart';
import '../constants/defect_categories.dart';
import '../models/classification_result.dart';
import '../services/api_service.dart';
import '../widgets/app_button.dart';
import '../widgets/panel.dart';
import '../widgets/result_row.dart';
import '../widgets/defect_guide_card.dart';

class ClassifyScreen extends StatefulWidget {
  final String token;
  final VoidCallback onSessionExpired;

  const ClassifyScreen({
    super.key,
    required this.token,
    required this.onSessionExpired,
  });

  @override
  State<ClassifyScreen> createState() => _ClassifyScreenState();
}

class _ClassifyScreenState extends State<ClassifyScreen> {
  Uint8List? _imageBytes;
  String? _filename;
  bool _isLoading = false;
  bool _isPicking = false;
  String? _errorMessage;
  ClassificationResult? _result;

  /// The camera button is shown on phones (the Android/iOS app and mobile browsers).
  bool get _cameraAvailable =>
      defaultTargetPlatform == TargetPlatform.android ||
      defaultTargetPlatform == TargetPlatform.iOS;

  void _setImage(Uint8List bytes, String name) {
    setState(() {
      _imageBytes = bytes;
      _filename = name;
      _result = null;
      _errorMessage = null;
    });
  }

  Future<void> _takePhoto() async {
    try {
      final photo = await ImagePicker().pickImage(
        source: ImageSource.camera,
        maxWidth: 1600, // keeps the upload small; the model uses 224x224 anyway
        imageQuality: 90,
      );
      if (photo == null) return; // the user closed the camera
      final bytes = await photo.readAsBytes();
      final lower = photo.name.toLowerCase();
      final hasExt =
          lower.endsWith('.jpg') ||
          lower.endsWith('.jpeg') ||
          lower.endsWith('.png');
      if (!mounted) return;
      _setImage(bytes, hasExt ? photo.name : 'camera_photo.jpg');
    } catch (_) {
      if (mounted) {
        setState(
          () => _errorMessage =
              "Could not open the camera. Check the camera permission, "
              "or choose an image instead.",
        );
      }
    }
  }

  Future<void> _pickImage() async {
    setState(() => _isPicking = true);
    try {
      final picked = await FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['jpg', 'jpeg', 'png'],
        withData: true, // needed on Flutter Web: gives us the bytes directly
      );
      if (!mounted) return;
      if (picked == null || picked.files.isEmpty) return;

      final file = picked.files.first;
      if (file.bytes == null) {
        setState(() => _errorMessage = "Could not read that file.");
        return;
      }

      _setImage(file.bytes!, file.name);
    } finally {
      if (mounted) setState(() => _isPicking = false);
    }
  }

  Future<void> _classify() async {
    if (_imageBytes == null || _filename == null) return;

    setState(() {
      _isLoading = true;
      _errorMessage = null;
      _result = null;
    });

    try {
      final result = await ApiService.classify(
        token: widget.token,
        bytes: _imageBytes!,
        filename: _filename!,
      );
      if (!mounted) return;
      setState(() => _result = result);
    } on SessionExpiredException {
      if (mounted) widget.onSessionExpired();
    } catch (e) {
      setState(() {
        _errorMessage = e.toString().replaceFirst("Exception: ", "");
      });
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: LayoutBuilder(
        builder: (context, constraints) {
          // Two columns on wide screens, one column on phones.
          final wide = constraints.maxWidth >= 900;

          return Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: ConstrainedBox(
                constraints: BoxConstraints(maxWidth: wide ? 1100 : 520),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _buildHeader(),
                    const SizedBox(height: 20),
                    if (wide)
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Expanded(flex: 5, child: _buildUploadSection()),
                          const SizedBox(width: 24),
                          Expanded(flex: 6, child: _buildResultSection()),
                        ],
                      )
                    else ...[
                      _buildUploadSection(),
                      if (_result != null) ...[
                        const SizedBox(height: 24),
                        _buildResultSection(),
                      ],
                    ],
                  ],
                ),
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildHeader() {
    return const Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Classify a coffee bean',
          style: TextStyle(
            fontSize: 26,
            fontWeight: FontWeight.w800,
            color: AppColors.ink,
            letterSpacing: -0.3,
          ),
        ),
        SizedBox(height: 6),
        Text(
          'Take or upload a clear photo of a single green (unroasted) '
          'coffee bean on a plain light background.',
          style: TextStyle(color: AppColors.muted, height: 1.4),
        ),
      ],
    );
  }

  /// Photo frame, picker buttons, analyze button and any error.
  Widget _buildUploadSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _buildPreview(),
        const SizedBox(height: 16),
        Row(
          children: [
            if (_cameraAvailable) ...[
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: (_isLoading || _isPicking) ? null : _takePhoto,
                  icon: const Icon(Icons.photo_camera_outlined),
                  label: const Text('Take photo'),
                ),
              ),
              const SizedBox(width: 10),
            ],
            Expanded(
              child: OutlinedButton.icon(
                onPressed: (_isLoading || _isPicking) ? null : _pickImage,
                icon: _isPicking
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Icon(Icons.image_outlined),
                label: Text(
                  _isPicking
                      ? 'Loading...'
                      : (_imageBytes == null
                            ? 'Choose image'
                            : 'Choose another'),
                ),
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        AppButton(
          label: 'Analyze bean',
          icon: Icons.center_focus_strong_outlined,
          isLoading: _isLoading,
          loadingLabel: 'Analyzing...',
          onPressed: (_imageBytes == null || _isLoading || _isPicking)
              ? null
              : _classify,
        ),
        if (_errorMessage != null) ...[
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: AppColors.danger.withAlpha(22),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: AppColors.danger.withAlpha(80)),
            ),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(
                  Icons.error_outline,
                  color: AppColors.danger,
                  size: 20,
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: Text(
                    _errorMessage!,
                    style: const TextStyle(color: AppColors.danger),
                  ),
                ),
              ],
            ),
          ),
        ],
      ],
    );
  }

  /// Result card plus the matching defect guide. On wide screens an empty
  /// hint is shown before the first analysis so the column is not blank.
  Widget _buildResultSection() {
    final result = _result;

    if (result == null) {
      return const Panel(
        child: Padding(
          padding: EdgeInsets.symmetric(vertical: 40),
          child: Column(
            children: [
              Icon(Icons.analytics_outlined, size: 36, color: AppColors.muted),
              SizedBox(height: 10),
              Text(
                'Your result will appear here.',
                style: TextStyle(color: AppColors.muted),
              ),
            ],
          ),
        ),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _buildResultCard(result),
        if (result.defectCategory != 'Normal') ...[
          const SizedBox(height: 16),
          DefectGuideCard(category: result.defectCategory),
        ],
      ],
    );
  }

  /// The "scanner" frame: corner brackets around the photo, and a sweeping
  /// bar while the models are working.
  Widget _buildPreview() {
    return Container(
      height: 260,
      decoration: BoxDecoration(
        color: AppColors.roast,
        borderRadius: BorderRadius.circular(20),
        boxShadow: const [
          BoxShadow(
            color: Color(0x1F3B271A),
            blurRadius: 22,
            offset: Offset(0, 8),
          ),
        ],
      ),
      clipBehavior: Clip.antiAlias,
      child: Stack(
        fit: StackFit.expand,
        children: [
          if (_imageBytes == null)
            const Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(
                    Icons.add_photo_alternate_outlined,
                    color: Colors.white54,
                    size: 44,
                  ),
                  SizedBox(height: 10),
                  Text(
                    'No image selected',
                    style: TextStyle(
                      color: Colors.white70,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  SizedBox(height: 2),
                  Text(
                    'Place one bean in the frame',
                    style: TextStyle(color: Colors.white38, fontSize: 12),
                  ),
                ],
              ),
            )
          else
            Padding(
              padding: const EdgeInsets.all(14),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(12),
                child: Image.memory(_imageBytes!, fit: BoxFit.contain),
              ),
            ),
          if (_isPicking)
            const Center(
              child: CircularProgressIndicator(color: Color(0xFFB9D89C)),
            ),
          const IgnorePointer(child: CustomPaint(painter: _ScanFramePainter())),
          if (_isLoading)
            const Positioned(
              left: 0,
              right: 0,
              bottom: 0,
              child: LinearProgressIndicator(
                minHeight: 4,
                color: Color(0xFFB9D89C),
                backgroundColor: Color(0x33FFFFFF),
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildResultCard(ClassificationResult result) {
    final defectColor = DefectCategories.colorOf(result.defectCategory);
    final isNormal = result.defectCategory == 'Normal';

    return Panel(
      padding: EdgeInsets.zero,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Grade banner
          Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: defectColor.withAlpha(30),
              borderRadius: const BorderRadius.vertical(
                top: Radius.circular(18),
              ),
            ),
            child: Row(
              children: [
                Container(
                  width: 46,
                  height: 46,
                  decoration: BoxDecoration(
                    color: defectColor,
                    shape: BoxShape.circle,
                  ),
                  child: Icon(
                    DefectCategories.iconOf(result.defectCategory),
                    color: Colors.white,
                    size: 26,
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        isNormal ? 'Passes inspection' : 'Defect detected',
                        style: TextStyle(
                          color: defectColor,
                          fontWeight: FontWeight.w800,
                          fontSize: 17,
                        ),
                      ),
                      const SizedBox(height: 2),
                      Text(
                        DefectCategories.noteOf(result.defectCategory),
                        style: const TextStyle(
                          color: AppColors.muted,
                          fontSize: 12.5,
                          height: 1.3,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                ResultRow(
                  label: 'Bean type',
                  value: result.beanType,
                  confidence: result.beanTypeConfidence,
                  color: AppColors.bean,
                  icon: Icons.grain,
                ),
                const SizedBox(height: 20),
                ResultRow(
                  label: 'Defect condition',
                  value: result.defectCategory,
                  confidence: result.defectConfidence,
                  color: defectColor,
                  icon: DefectCategories.iconOf(result.defectCategory),
                ),
                const SizedBox(height: 18),
                const Divider(height: 1),
                const SizedBox(height: 12),
                const Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(Icons.info_outline, size: 15, color: AppColors.muted),
                    SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Results are predictions, not a certified grading. '
                        'Confidence shows how sure the model is, not how likely '
                        'it is to be correct. Treat low values with caution.',
                        style: TextStyle(
                          fontSize: 12,
                          color: AppColors.muted,
                          height: 1.4,
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// Four corner brackets drawn over the photo area, like a camera viewfinder.
class _ScanFramePainter extends CustomPainter {
  const _ScanFramePainter();

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = const Color(0xFFB9D89C)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3
      ..strokeCap = StrokeCap.round;
    const m = 14.0; // margin from the edge
    const l = 26.0; // bracket arm length

    void corner(double x, double y, double dx, double dy) {
      canvas.drawLine(Offset(x, y), Offset(x + dx * l, y), paint);
      canvas.drawLine(Offset(x, y), Offset(x, y + dy * l), paint);
    }

    corner(m, m, 1, 1);
    corner(size.width - m, m, -1, 1);
    corner(m, size.height - m, 1, -1);
    corner(size.width - m, size.height - m, -1, -1);
  }

  @override
  bool shouldRepaint(covariant CustomPainter old) => false;
}