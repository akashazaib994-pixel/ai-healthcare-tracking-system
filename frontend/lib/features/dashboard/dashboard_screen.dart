import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../core/theme/app_theme.dart';

class DashboardScreen extends ConsumerWidget {
  final Function(int)? onTabChange;

  const DashboardScreen({super.key, this.onTabChange});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: const [
                      Text(
                        'Hello,',
                        style: TextStyle(fontSize: 16, color: AppTheme.mutedSilver),
                      ),
                      Text(
                        'User Name',
                        style: TextStyle(
                            fontSize: 24, fontWeight: FontWeight.bold, color: AppTheme.moonlitSilver),
                      ),
                    ],
                  ),
                  CircleAvatar(
                    radius: 24,
                    backgroundColor: AppTheme.signalRed.withValues(alpha: 0.15),
                    child: const Icon(Icons.person, color: AppTheme.signalRed),
                  ),
                ],
              ),
              const SizedBox(height: 30),

              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(24),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                    colors: [Color(0xFF2A2A2A), Color(0xFF1F1F1F)], 
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                  ),
                  borderRadius: BorderRadius.circular(24),
                  border: Border.all(color: Colors.white10),
                  boxShadow: [
                    BoxShadow(
                      color: Colors.black.withValues(alpha: 0.5),
                      blurRadius: 15,
                      offset: const Offset(0, 8),
                    ),
                  ],
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(Icons.health_and_safety, color: AppTheme.signalRed, size: 40),
                    const SizedBox(height: 16),
                    const Text(
                      'How are you feeling today?',
                      style: TextStyle(
                          color: AppTheme.moonlitSilver,
                          fontSize: 20,
                          fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 8),
                    const Text(
                      'Describe your symptoms and get an instant AI health analysis.',
                      style: TextStyle(color: AppTheme.mutedSilver, fontSize: 14),
                    ),
                    const SizedBox(height: 20),
                    ElevatedButton(
                      onPressed: () => context.push('/symptoms'),
                      child: const Text('Check Symptoms'),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 30),

              const Text(
                'Quick Actions',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: AppTheme.moonlitSilver),
              ),
              const SizedBox(height: 16),
              
              Row(
                children: [
                  Expanded(child: _buildSquareCard(context, 'Upload\nReport', Icons.upload_file, () => context.push('/reports'))),
                  const SizedBox(width: 12),
                  Expanded(child: _buildSquareCard(context, 'Voice\nInput', Icons.mic, () => context.push('/voice'))),
                ],
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(child: _buildSquareCard(context, 'AI\nChat', Icons.chat_bubble_outline, () => context.push('/symptoms'))),
                  const SizedBox(width: 12),
                  Expanded(child: _buildSquareCard(context, 'My\nProfile', Icons.person, () {
                    if (onTabChange != null) onTabChange!(2); 
                  })),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSquareCard(BuildContext context, String title, IconData icon, VoidCallback onTap) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(20),
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 20, horizontal: 12),
        decoration: BoxDecoration(
          color: AppTheme.darkGrey,
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: Colors.white10),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.3),
              blurRadius: 10,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppTheme.signalRed.withValues(alpha: 0.1),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, color: AppTheme.signalRed, size: 28),
            ),
            const SizedBox(height: 12),
            Text(
              title,
              textAlign: TextAlign.center,
              style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14, color: AppTheme.moonlitSilver),
            ),
          ],
        ),
      ),
    );
  }
}