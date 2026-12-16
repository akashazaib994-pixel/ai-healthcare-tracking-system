import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'auth_provider.dart';
import '../../core/theme/app_theme.dart';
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
                const SizedBox(height: 34),
                const Center(child: Column(children: [
                  CircleAvatar(radius: 34, backgroundColor: Color(0xFFEDE5FF), child: Icon(Icons.monitor_heart_outlined, color: AppTheme.primaryDark, size: 38)),
                  SizedBox(height: 12),
                  Text('AI Healthcare', style: TextStyle(color: AppTheme.text, fontSize: 27, fontWeight: FontWeight.bold)),
                  Text('AI Healthcare Tracking System', style: TextStyle(color: AppTheme.mutedText, fontSize: 13)),
                ])),
                Padding(
                  padding: const EdgeInsets.fromLTRB(20, 30, 20, 20),
                  child: Container(
                    padding: const EdgeInsets.fromLTRB(20, 26, 20, 20),
                    decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(26), border: Border.all(color: AppTheme.border), boxShadow: [BoxShadow(color: AppTheme.primary.withValues(alpha: .07), blurRadius: 18, offset: const Offset(0, 7))]),
                    child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      CustomTextField(controller: _emailController, label: 'Email Address', icon: Icons.email_outlined,
                        keyboardType: TextInputType.emailAddress, validator: (v) => v!.isEmpty ? 'Enter email' : null),
                      const SizedBox(height: 16),
                      CustomTextField(controller: _passwordController, label: 'Password', icon: Icons.lock_outline,
                        isPassword: true, validator: (v) => v!.length < 8 ? 'Password too short' : null),
                      const SizedBox(height: 8),
                      SizedBox(height: 54, child: ElevatedButton(
                        onPressed: authState.isLoading ? null : _handleLogin,
                        child: authState.isLoading
                            ? const SizedBox(height: 22, width: 22, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                            : const Text('Sign In'),
                      )),
                      const SizedBox(height: 12),
                      Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                        const Text("Don't have an account? ", style: TextStyle(color: AppTheme.mutedText)),
                        TextButton(onPressed: () => context.push('/register'),
                          child: const Text('Create Account', style: TextStyle(fontWeight: FontWeight.bold, color: AppTheme.primary))),
                      ]),
                    ],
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
