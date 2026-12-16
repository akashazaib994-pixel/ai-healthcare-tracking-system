import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:dio/dio.dart';
import 'package:go_router/go_router.dart';
import '../auth/auth_provider.dart';
import '../../core/theme/app_theme.dart';
import '../../shared/widgets/custom_button.dart';
import '../../shared/widgets/custom_text_field.dart';

class ProfileScreen extends ConsumerStatefulWidget {
  const ProfileScreen({super.key});

  @override
  ConsumerState<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends ConsumerState<ProfileScreen> {
  bool _isLoading = false;
  final _allergiesController = TextEditingController();
  final _weightController = TextEditingController();
  String _userName = "Loading...";
  String _userEmail = "Loading...";

  @override
  void initState() {
    super.initState();
    _fetchProfile();
  }

  Future<void> _fetchProfile() async {
    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;

      // Fetch basic user info
      final userRes = await dio.get('/users/me');
      // Fetch medical profile
      final profileRes = await dio.get('/users/me/profile');

      setState(() {
        _userName = userRes.data['full_name'];
        _userEmail = userRes.data['email'];
        _allergiesController.text = profileRes.data['allergies'] ?? '';
        _weightController.text = profileRes.data['weight_kg']?.toString() ?? '';
      });
    } catch (e) {
      // Handle error
    }
  }

  Future<void> _updateProfile() async {
    setState(() => _isLoading = true);
    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;

      await dio.put('/users/me/profile', data: {
        'allergies': _allergiesController.text.trim(),
        'weight_kg': double.tryParse(_weightController.text.trim()),
      });

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Profile updated successfully!'), backgroundColor: AppTheme.success),
        );
      }
    } on DioException catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(e.response?.data?['detail'] ?? 'Update failed'), backgroundColor: AppTheme.danger),
        );
      }
    } finally {
      setState(() => _isLoading = false);
    }
  }

  void _logout() {
    ref.read(apiClientProvider).clearTokens();
    context.go('/login');
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('My Profile', style: TextStyle(fontWeight: FontWeight.bold)),
        automaticallyImplyLeading: false,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          children: [
            const CircleAvatar(
              radius: 50,
              backgroundColor: Color(0xFFEDE5FF),
              child: Icon(Icons.person, size: 50, color: AppTheme.primaryDark),
            ),
            const SizedBox(height: 16),
            Text(_userName, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
            Text(_userEmail, style: const TextStyle(color: AppTheme.mutedText)),
            
            const Divider(height: 40),

            const Align(
              alignment: Alignment.centerLeft,
              child: Text('Medical Profile', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            ),
            const SizedBox(height: 16),

            CustomTextField(
              controller: _weightController,
              label: 'Weight (kg)',
              icon: Icons.monitor_weight_outlined,
              keyboardType: TextInputType.number,
            ),
            const SizedBox(height: 16),
            CustomTextField(
              controller: _allergiesController,
              label: 'Allergies (e.g. Penicillin)',
              icon: Icons.warning_amber_rounded,
            ),
            const SizedBox(height: 24),
            
            CustomButton(
              text: 'Save Profile',
              isLoading: _isLoading,
              onPressed: _updateProfile,
            ),
            const SizedBox(height: 16),
            
            TextButton.icon(
              onPressed: _logout,
              icon: const Icon(Icons.logout, color: AppTheme.danger),
              label: const Text('Logout', style: TextStyle(color: AppTheme.danger, fontSize: 16)),
            )
          ],
        ),
      ),
    );
  }
}
