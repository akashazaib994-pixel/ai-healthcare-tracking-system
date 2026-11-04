import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

class AppTheme {
  // 🎨 NEW COLOR PALETTE
  static const Color charcoalGrey = Color(0xFF1A1A1A); 
  static const Color darkGrey = Color(0xFF2A2A2A); 
  static const Color moonlitSilver = Color(0xFFE2E8F0); 
  static const Color signalRed = Color(0xFFFF3B30); 
  static const Color mutedSilver = Color(0xFF94A3B8); 

  static ThemeData get darkTheme {
    return ThemeData(
      brightness: Brightness.dark,
      primaryColor: signalRed,
      scaffoldBackgroundColor: charcoalGrey,
      textTheme: GoogleFonts.poppinsTextTheme(ThemeData.dark().textTheme).apply(
        bodyColor: moonlitSilver,
        displayColor: moonlitSilver,
      ),
      colorScheme: const ColorScheme.dark(
        primary: signalRed,
        secondary: moonlitSilver,
        surface: darkGrey,
        error: signalRed,
      ),
      appBarTheme: const AppBarTheme(
        backgroundColor: charcoalGrey,
        foregroundColor: moonlitSilver,
        elevation: 0,
        centerTitle: true,
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: signalRed,
          foregroundColor: Colors.white,
          minimumSize: const Size(double.infinity, 55),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
          ),
          textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: darkGrey,
        contentPadding: const EdgeInsets.symmetric(horizontal: 20, vertical: 18),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: BorderSide.none,
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: BorderSide.none,
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: signalRed, width: 2),
        ),
        labelStyle: const TextStyle(color: mutedSilver),
        hintStyle: const TextStyle(color: mutedSilver),
      ),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: darkGrey,
        indicatorColor: signalRed.withValues(alpha: 0.2),
        labelTextStyle: WidgetStateProperty.all(
          const TextStyle(color: moonlitSilver, fontWeight: FontWeight.w500),
        ),
        iconTheme: WidgetStateProperty.resolveWith((states) {
          if (states.contains(WidgetState.selected)) {
            return const IconThemeData(color: signalRed);
          }
          return const IconThemeData(color: mutedSilver);
        }),
      ),
    );
  }
}