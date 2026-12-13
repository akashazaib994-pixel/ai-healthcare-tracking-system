import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'auth_provider.dart';
import '../../core/theme/app_theme.dart';
import '../../shared/widgets/custom_button.dart';
import '../../shared/widgets/custom_text_field.dart';

class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key});

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();

  void _handleLogin() {
    if (_formKey.currentState!.validate()) {
      ref.read(authProvider.notifier).login(
            _emailController.text.trim(),
            _passwordController.text,
          );
    }
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final authState = ref.watch(authProvider);

    ref.listen<AuthState>(authProvider, (previous, next) {
      if (next.isSuccess) {
        context.go('/dashboard');
      }
      if (next.error != null) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(next.error!), backgroundColor: AppTheme.signalRed),
        );
      }
    });

    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.fromLTRB(28, 42, 28, 38),
                  decoration: const BoxDecoration(
                    gradient: LinearGradient(
                      colors: [Color(0xFF008080), Color(0xFF20A6A0)],
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                    ),
                    borderRadius: BorderRadius.vertical(bottom: Radius.circular(32)),
                  ),
                  child: const Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      CircleAvatar(radius: 32, backgroundColor: Colors.white24,
                        child: Icon(Icons.health_and_safety_outlined, color: Colors.white, size: 36)),
                      SizedBox(height: 24),
                      Text('Your health, in focus', style: TextStyle(color: Colors.white70, fontSize: 15)),
                      SizedBox(height: 4),
                      Text('Welcome Back!', style: TextStyle(color: Colors.white, fontSize: 30, fontWeight: FontWeight.bold)),
                      SizedBox(height: 6),
                      Text('Sign in to continue your health journey', style: TextStyle(color: Colors.white, fontSize: 14)),
                    ],
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(24, 28, 24, 20),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      CustomTextField(controller: _emailController, label: 'Email Address', icon: Icons.email_outlined,
                        keyboardType: TextInputType.emailAddress, validator: (v) => v!.isEmpty ? 'Enter email' : null),
                      const SizedBox(height: 16),
                      CustomTextField(controller: _passwordController, label: 'Password', icon: Icons.lock_outline,
                        isPassword: true, validator: (v) => v!.length < 8 ? 'Password too short' : null),
                      Align(alignment: Alignment.centerRight, child: TextButton(
                        onPressed: () {}, child: const Text('Forgot Password?', style: TextStyle(color: AppTheme.primary)))),
                      const SizedBox(height: 8),
                      SizedBox(height: 54, child: ElevatedButton(
                        onPressed: authState.isLoading ? null : _handleLogin,
                        child: authState.isLoading
                            ? const SizedBox(height: 22, width: 22, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                            : const Text('Sign In'),
                      )),
                      const SizedBox(height: 26),
                      const Center(child: Text('Or continue with', style: TextStyle(color: AppTheme.mutedText))),
                      const SizedBox(height: 14),
                      Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                        _socialButton(Icons.g_mobiledata, 'Google'), const SizedBox(width: 12),
                        _socialButton(Icons.apple, 'Apple'), const SizedBox(width: 12),
                        _socialButton(Icons.phone, 'Phone'),
                      ]),
                      const SizedBox(height: 22),
                      Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                        const Text("Don't have an account? ", style: TextStyle(color: AppTheme.mutedText)),
                        TextButton(onPressed: () => context.push('/register'),
                          child: const Text('Create Account', style: TextStyle(fontWeight: FontWeight.bold, color: AppTheme.primary))),
                      ]),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _socialButton(IconData icon, String label) {
    return OutlinedButton(
      onPressed: () {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('$label login will be available in the next update!'),
            backgroundColor: AppTheme.darkGrey,
          ),
        );
      },
      style: OutlinedButton.styleFrom(
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        side: const BorderSide(color: Colors.white24),
      ),
      child: Row(
        children: [
          Icon(icon, color: AppTheme.moonlitSilver),
          const SizedBox(width: 8),
          Text(label, style: const TextStyle(color: AppTheme.moonlitSilver)),
        ],
      ),
    );
  }
}
