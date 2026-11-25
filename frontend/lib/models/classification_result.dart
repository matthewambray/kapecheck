/// The answer returned by POST /api/classify.
class ClassificationResult {
  final String beanType;
  final double beanTypeConfidence; // 0-100
  final String defectCategory;
  final double defectConfidence; // 0-100

  const ClassificationResult({
    required this.beanType,
    required this.beanTypeConfidence,
    required this.defectCategory,
    required this.defectConfidence,
  });

  factory ClassificationResult.fromJson(Map<String, dynamic> json) {
    return ClassificationResult(
      beanType: json['bean_type'] as String,
      beanTypeConfidence: (json['bean_type_confidence'] as num).toDouble(),
      defectCategory: json['defect_category'] as String,
      defectConfidence: (json['defect_confidence'] as num).toDouble(),
    );
  }
}
