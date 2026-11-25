import 'package:flutter/material.dart';

import '../constants/app_colors.dart';
import '../constants/defect_categories.dart';
import 'panel.dart';

/// Guide text for one defect category.
class DefectInfo {
  final String title;
  final String summary;
  final List<String> causes;
  final String cupEffect;
  final List<String> prevention;

  const DefectInfo({
    required this.title,
    required this.summary,
    required this.causes,
    required this.cupEffect,
    required this.prevention,
  });
}

/// Keys are lower-case model class names (spaces become hyphens).
const Map<String, DefectInfo> kDefectGuide = {
  'normal': DefectInfo(
    title: 'Normal bean',
    summary:
        'A sound green bean: even color, regular shape and no visible damage.',
    causes: [
      'Ripe cherries picked at the right time',
      'Careful pulping, fermentation and drying',
    ],
    cupEffect: 'Roasts evenly and gives the cleanest, most consistent flavor.',
    prevention: [
      'Keep the beans dry (about 10-12% moisture) and away from strong smells',
      'Store in clean, breathable bags in a cool, ventilated room',
      'Check the lot regularly for new defects',
    ],
  ),
  'broken': DefectInfo(
    title: 'Broken bean',
    summary: 'A bean that is chipped, cracked, cut or split into pieces.',
    causes: [
      'Pulper or huller set incorrectly, or worn machine parts',
      'Beans dried too much, so they crack when hulled',
      'Rough handling during hulling, sorting or transport',
    ],
    cupEffect: 'Small pieces roast faster than whole beans, so they can scorch and add bitter or ashy notes. They also make the roast uneven.',
    prevention: [
      'Calibrate and maintain pulping and hulling machines',
      'Avoid over-drying; aim for about 10-12% moisture',
      'Handle beans gently and sort out broken pieces before roasting',
    ],
  ),
  'discolored': DefectInfo(
    title: 'Discolored bean',
    summary: 'A bean whose color is off, such as black, brown, yellowish or faded patches.',
    causes: [
      'Over-ripe, dried-on-the-tree or fallen cherries',
      'Over-fermentation or waiting too long before pulping',
      'Slow or uneven drying, or beans left damp',
      'Old crop or poor storage',
    ],
    cupEffect: 'Often brings sour, fermented, musty or dull flavors that can spoil the whole cup.',
    prevention: [
      'Pick only ripe cherries and process them soon after harvest',
      'Control the fermentation time',
      'Dry evenly on clean raised beds and turn the beans often',
      'Store in a cool, dry place and use older lots first',
    ],
  ),
  'insect-damaged': DefectInfo(
    title: 'Insect-damaged bean',
    summary: 'A bean with small holes or tunnels made by insects, such as the coffee berry borer.',
    causes: [
      'Insects attacking the cherries on the tree',
      'Over-ripe or fallen cherries left on the farm',
      'Pests getting into stored beans',
    ],
    cupEffect: 'Damaged beans are lighter and weaker, can grow mold, and may add off flavors.',
    prevention: [
      'Remove fallen and left-over cherries after harvest',
      'Harvest on time and strip-pick the trees',
      'Dry beans fully before storage',
      'Keep storage areas clean and sealed; sort out holed beans',
    ],
  ),
};

DefectInfo? defectInfoFor(String category) {
  final key = category.trim().toLowerCase().replaceAll(' ', '-');
  return kDefectGuide[key];
}

/// "Learn more" card shown under a classification result.
class DefectGuideCard extends StatelessWidget {
  /// The defect class returned by the model, e.g. "Broken".
  final String category;
  final bool initiallyExpanded;

  const DefectGuideCard({
    super.key,
    required this.category,
    this.initiallyExpanded = false,
  });

  @override
  Widget build(BuildContext context) {
    final info = defectInfoFor(category);
    if (info == null) return const SizedBox.shrink();

    final color = DefectCategories.colorOf(category);

    return Panel(
      child: Theme(
        data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
        child: ExpansionTile(
          tilePadding: EdgeInsets.zero,
          childrenPadding: EdgeInsets.zero,
          expandedCrossAxisAlignment: CrossAxisAlignment.start,
          initiallyExpanded: initiallyExpanded,
          leading: Container(
            width: 12,
            height: 12,
            decoration: BoxDecoration(color: color, shape: BoxShape.circle),
          ),
          title: Text(
            'Learn more: ${info.title}',
            style: const TextStyle(
              fontWeight: FontWeight.w700,
              color: AppColors.ink,
            ),
          ),
          children: [
            Text(
              info.summary,
              style: const TextStyle(color: AppColors.ink, height: 1.4),
            ),
            const SizedBox(height: 14),
            _section('Common causes', info.causes),
            const SizedBox(height: 14),
            _heading('Effect on the cup'),
            const SizedBox(height: 4),
            Text(
              info.cupEffect,
              style: const TextStyle(color: AppColors.ink, height: 1.4),
            ),
            const SizedBox(height: 14),
            _section('How to prevent it', info.prevention),
            const SizedBox(height: 12),
            const Text(
              'General guidance only. It does not replace a lab or '
              'professional cupping assessment.',
              style: TextStyle(fontSize: 12, color: Colors.black54),
            ),
          ],
        ),
      ),
    );
  }

  Widget _heading(String text) => Text(
    text,
    style: const TextStyle(fontWeight: FontWeight.w700, color: AppColors.green),
  );

  Widget _section(String title, List<String> items) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _heading(title),
        const SizedBox(height: 4),
        for (final item in items)
          Padding(
            padding: const EdgeInsets.only(bottom: 3),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('•  ', style: TextStyle(color: AppColors.ink)),
                Expanded(
                  child: Text(
                    item,
                    style: const TextStyle(color: AppColors.ink, height: 1.4),
                  ),
                ),
              ],
            ),
          ),
      ],
    );
  }
}
