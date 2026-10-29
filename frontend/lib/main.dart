import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import 'core/theme/app_theme.dart';
import 'features/auth/login_screen.dart';
import 'features/auth/register_screen.dart';
import 'features/dashboard/main_navigation.dart'; // 👈 New Main Navigation
import 'features/symptoms/symptoms_screen.dart';
import 'features/symptoms/voice_input_screen.dart';
import 'features/reports/report_upload_screen.dart';

void main() {
  runApp(
    const ProviderScope(
      child: MyApp(),
    ),
  );
}

final _router = GoRouter(
  initialLocation: '/login',
  routes: [
    GoRoute(
      path: '/login',
      builder: (context, state) => const LoginScreen(),
    ),
    GoRoute(
      path: '/register',
      builder: (context, state) => const RegisterScreen(),
    ),
    GoRoute(
      path: '/dashboard',
      builder: (context, state) => const MainNavigation(), // 👈 Changed to MainNavigation
    ),
    GoRoute(
      path: '/symptoms',
      builder: (context, state) => const SymptomsScreen(),
    ),
    GoRoute(
      path: '/voice',
      builder: (context, state) => const VoiceInputScreen(),
    ),
    GoRoute(
      path: '/reports',
      builder: (context, state) => const ReportUploadScreen(),
    ),
  ],
);

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(
      title: 'AI Healthcare',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,
      routerConfig: _router,
    );
  }
}