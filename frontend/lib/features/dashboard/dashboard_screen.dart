import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../core/theme/app_theme.dart';
import '../auth/auth_provider.dart';

class DashboardScreen extends ConsumerWidget {
  final Function(int)? onTabChange;
  const DashboardScreen({super.key, this.onTabChange});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authProvider).userData;
    (user?['full_name'] ?? user?['name'] ?? '').toString().trim();
    final scale = MediaQuery.textScalerOf(context).scale(1);
    const columns = 3;
    final actions = <_ActionItem>[
      _ActionItem('Symptom Analysis', Icons.medical_services_outlined, AppTheme.panel, () => context.push('/symptoms')),
      _ActionItem('Upload Report', Icons.document_scanner_outlined, AppTheme.panel, () => context.push('/reports')),
      _ActionItem('Lab Tests', Icons.science_outlined, AppTheme.panel, () => context.push('/symptoms')),
      _ActionItem('Medicines', Icons.medication_outlined, AppTheme.panel, () => context.push('/symptoms')),
      _ActionItem('Voice Input', Icons.mic_none_rounded, AppTheme.panel, () => context.push('/voice')),
      _ActionItem('Health History', Icons.history_rounded, AppTheme.panel, () => onTabChange?.call(1)),
    ];

    return Scaffold(
      backgroundColor: AppTheme.background,
      body: SafeArea(child: LayoutBuilder(builder: (context, constraints) => SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 120),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Container(width: 46, height: 46, decoration: BoxDecoration(color: AppTheme.primary.withValues(alpha: .12), shape: BoxShape.circle),
              child: const Icon(Icons.monitor_heart_outlined, color: AppTheme.primaryDark, size: 28)),
            const SizedBox(width: 10),
            const Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text('AI Healthcare', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: AppTheme.text)),
              Text('AI Healthcare Tracking System', style: TextStyle(fontSize: 11, color: AppTheme.mutedText)),
            ])),
            Semantics(label: 'Open profile', button: true, child: IconButton(onPressed: () => onTabChange?.call(2), icon: const Icon(Icons.account_circle_outlined, size: 32, color: AppTheme.primaryDark))),
          ]),
          const SizedBox(height: 28),
          LayoutBuilder(builder: (context, box) => Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
            Expanded(flex: 6, child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Container(padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 9), decoration: BoxDecoration(color: AppTheme.card, borderRadius: BorderRadius.circular(30)), child: const Text('Ask AI Healthcare', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500, color: AppTheme.text))),
              const SizedBox(height: 24),
              Text('Let’s start\nwith you', style: TextStyle(fontSize: scale > 1.15 ? 27 : 30, height: 1.08, fontWeight: FontWeight.w700, color: AppTheme.text)),
              const SizedBox(height: 10),
              const Text('Your health questions deserve thoughtful answers.', style: TextStyle(fontSize: 13, height: 1.45, color: AppTheme.mutedText)),
            ])),
            const SizedBox(width: 8),
            Expanded(flex: 4, child: _ClinicianArt(height: box.maxWidth * .44)),
          ])),
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.fromLTRB(18, 18, 14, 14),
            decoration: BoxDecoration(color: AppTheme.panel, borderRadius: BorderRadius.circular(26), boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: .04), blurRadius: 16, offset: const Offset(0, 5))]),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              TextField(readOnly: true, onTap: () => context.push('/symptoms'), maxLines: 3, decoration: const InputDecoration(hintText: 'Describe your clinical question…', fillColor: Colors.transparent, border: InputBorder.none, enabledBorder: InputBorder.none, focusedBorder: InputBorder.none, contentPadding: EdgeInsets.zero)),
              Row(children: [
                const Expanded(child: Text('Use clear clinical language', style: TextStyle(fontSize: 11, color: AppTheme.text))),
                IconButton.filled(onPressed: () => context.push('/voice'), style: IconButton.styleFrom(backgroundColor: AppTheme.primary, foregroundColor: Colors.white), icon: const Icon(Icons.mic_none_rounded)),
              ]),
            ]),
          ),
          const SizedBox(height: 14),
          Container(decoration: BoxDecoration(gradient: const LinearGradient(colors: [AppTheme.primaryDark, AppTheme.primary]), borderRadius: BorderRadius.circular(32), boxShadow: [BoxShadow(color: AppTheme.primary.withValues(alpha: .34), blurRadius: 16, offset: const Offset(0, 7))]), child: Material(color: Colors.transparent, child: InkWell(onTap: () => context.push('/symptoms'), borderRadius: BorderRadius.circular(32), child: const SizedBox(height: 56, child: Center(child: Text('Get Answer', style: TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.w600))))))),
          const SizedBox(height: 24),
          const Text('Explore your health', style: TextStyle(color: AppTheme.text, fontSize: 17, fontWeight: FontWeight.w700)),
          const SizedBox(height: 12),
          LayoutBuilder(builder: (context, box) {
            final gap = 10.0;
            final width = (box.maxWidth - gap * (columns - 1)) / columns;
            return Wrap(spacing: gap, runSpacing: 10, children: actions.map((item) => SizedBox(width: width, child: _ActionTile(item: item, height: width * (columns == 2 ? .8 : .92)))).toList());
          }),
          const SizedBox(height: 20),
          Material(color: AppTheme.panel, borderRadius: BorderRadius.circular(24), child: InkWell(onTap: () => onTabChange?.call(1), borderRadius: BorderRadius.circular(24), child: Padding(padding: const EdgeInsets.all(16), child: Row(children: [
            const SizedBox(width: 66, height: 74, child: Icon(Icons.assignment_turned_in_outlined, size: 56, color: AppTheme.primaryDark)),
            const SizedBox(width: 12), const Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text('Track Your Health', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700, color: AppTheme.text)), SizedBox(height: 5), Text('Keep your reports, medicines and health history in one place.', style: TextStyle(fontSize: 13, color: AppTheme.mutedText))])), const Icon(Icons.arrow_forward_ios, size: 16, color: AppTheme.primaryDark),
          ]))))
        ]),
      ))),
    );
  }
}

class _ActionItem { final String title; final IconData icon; final Color color; final VoidCallback onTap; const _ActionItem(this.title, this.icon, this.color, this.onTap); }

class _ActionTile extends StatefulWidget {
  final _ActionItem item; final double height; const _ActionTile({required this.item, required this.height});
  @override State<_ActionTile> createState() => _ActionTileState();
}
class _ActionTileState extends State<_ActionTile> {
  bool _pressed = false;
  @override Widget build(BuildContext context) {
    final reduce = MediaQuery.disableAnimationsOf(context);
    return Semantics(button: true, label: widget.item.title, child: GestureDetector(onTap: widget.item.onTap, onTapDown: (_) => setState(() => _pressed = true), onTapCancel: () => setState(() => _pressed = false), onTapUp: (_) => setState(() => _pressed = false), child: AnimatedScale(scale: !reduce && _pressed ? .97 : 1, duration: const Duration(milliseconds: 110), child: Material(color: widget.item.color, borderRadius: BorderRadius.circular(22), child: InkWell(onTap: widget.item.onTap, borderRadius: BorderRadius.circular(22), child: SizedBox(height: widget.height, child: Padding(padding: const EdgeInsets.all(9), child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [Icon(widget.item.icon, size: 34, color: AppTheme.primaryDark), const SizedBox(height: 9), Text(widget.item.title, textAlign: TextAlign.center, maxLines: 2, style: const TextStyle(fontSize: 13, height: 1.15, fontWeight: FontWeight.w600, color: AppTheme.text))]))))))));
  }
}

class _ClinicianArt extends StatelessWidget {
  final double height; const _ClinicianArt({required this.height});
  @override Widget build(BuildContext context) => SizedBox(height: height.clamp(88, 148), child: Stack(alignment: Alignment.center, children: [
    Container(width: height.clamp(88, 148), height: height.clamp(88, 148), decoration: BoxDecoration(color: AppTheme.panel, shape: BoxShape.circle)),
    Container(width: height.clamp(70, 112), height: height.clamp(70, 112), decoration: BoxDecoration(gradient: const LinearGradient(colors: [Color(0xFFB99AFF), AppTheme.primary]), borderRadius: BorderRadius.circular(34), boxShadow: [BoxShadow(color: AppTheme.primary.withValues(alpha: .3), blurRadius: 18, offset: const Offset(0, 7))]), child: const Center(child: Icon(Icons.smart_toy_rounded, color: Colors.white, size: 58))),
    Positioned(right: 5, top: 5, child: Container(padding: const EdgeInsets.all(8), decoration: const BoxDecoration(color: Colors.white, shape: BoxShape.circle), child: const Icon(Icons.favorite_rounded, color: AppTheme.primary, size: 17))),
    Positioned(left: 2, bottom: 6, child: Container(padding: const EdgeInsets.all(7), decoration: const BoxDecoration(color: AppTheme.primaryDark, shape: BoxShape.circle), child: const Icon(Icons.health_and_safety_rounded, color: Colors.white, size: 17))),
  ]));
}
