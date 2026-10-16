import 'dart:typed_data';
import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import '../models/classification_result.dart';
import '../services/api_service.dart';
import '../widgets/app_button.dart';
import '../widgets/result_row.dart';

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
  String? _errorMessage;
  ClassificationResult? _result;

  Future<void> _pickImage() async {
    final picked = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['jpg', 'jpeg', 'png'],
      withData: true, // needed on Flutter Web: gives us the bytes directly
    );
    if (picked == null || picked.files.isEmpty) return;

    final file = picked.files.first;
    if (file.bytes == null) {
      setState(() => _errorMessage = "Could not read that file.");
      return;
    }

    setState(() {
      _imageBytes = file.bytes;
      _filename = file.name;
      _result = null;
      _errorMessage = null;
    });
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
      child: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 480),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Text(
                  'Classify a coffee bean',
                  style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 6),
                const Text(
                  'Upload a clear photo of a single green (unroasted) coffee '
                  'bean. Results are predictions, not a certified grading.',
                  style: TextStyle(color: Colors.black54),
                ),
                const SizedBox(height: 20),
                _buildPreview(),
                const SizedBox(height: 16),
                OutlinedButton.icon(
                  onPressed: _isLoading ? null : _pickImage,
                  icon: const Icon(Icons.image_outlined),
                  label: Text(_imageBytes == null
                      ? 'Choose image'
                      : 'Choose a different image'),
                ),
                const SizedBox(height: 10),
                AppButton(
                  label: 'Classify',
                  icon: Icons.search,
                  isLoading: _isLoading,
                  loadingLabel: 'Classifying...',
                  onPressed: (_imageBytes == null || _isLoading) ? null : _classify,
                ),
                if (_errorMessage != null) ...[
                  const SizedBox(height: 16),
                  Text(_errorMessage!, style: const TextStyle(color: Colors.red)),
                ],
                if (_result != null) ...[
                  const SizedBox(height: 24),
                  _buildResultCard(_result!),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildPreview() {
    return Container(
      height: 220,
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.black12),
      ),
      clipBehavior: Clip.antiAlias,
      child: _imageBytes == null
          ? const Center(
              child: Text('No image selected',
                  style: TextStyle(color: Colors.black45)),
            )
          : Image.memory(_imageBytes!, fit: BoxFit.contain),
    );
  }

  Widget _buildResultCard(ClassificationResult result) {
    return Card(
      elevation: 0,
      color: Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: const BorderSide(color: Colors.black12),
      ),
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Result',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 16),
            ResultRow(
              label: 'Bean type',
              value: result.beanType,
              confidence: result.beanTypeConfidence,
            ),
            const SizedBox(height: 16),
            ResultRow(
              label: 'Defect condition',
              value: result.defectCategory,
              confidence: result.defectConfidence,
            ),
            const SizedBox(height: 16),
            const Text(
              'Confidence shows how sure the model is, not how likely it is '
              'to be correct. Treat low values with caution.',
              style: TextStyle(fontSize: 12, color: Colors.black45),
            ),
          ],
        ),
      ),
    );
  }
}
