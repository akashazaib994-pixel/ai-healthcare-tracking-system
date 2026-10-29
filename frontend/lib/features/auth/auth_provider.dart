import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:dio/dio.dart';
import '../../core/api/api_client.dart';

// Provider for ApiClient
final apiClientProvider = Provider((ref) => ApiClient());

// State for auth
class AuthState {
  final bool isLoading;
  final String? error;
  final bool isSuccess;
  final Map<String, dynamic>? userData;

  AuthState({
    this.isLoading = false,
    this.error,
    this.isSuccess = false,
    this.userData,
  });

  AuthState copyWith({
    bool? isLoading,
    String? error,
    bool? isSuccess,
    Map<String, dynamic>? userData,
  }) {
    return AuthState(
      isLoading: isLoading ?? this.isLoading,
      error: error,
      isSuccess: isSuccess ?? this.isSuccess,
      userData: userData ?? this.userData,
    );
  }
}

// State Notifier for Auth
class AuthNotifier extends StateNotifier<AuthState> {
  final ApiClient _apiClient;

  AuthNotifier(this._apiClient) : super(AuthState());

  Future<void> login(String email, String password) async {
    state = state.copyWith(isLoading: true, error: null, isSuccess: false);
    try {
      final dio = await _apiClient.dioWithToken;
      final response = await dio.post('/auth/login', data: {
        'email': email,
        'password': password,
      });

      final data = response.data;
      await _apiClient.saveTokens(data['access_token'], data['refresh_token']);
      
      state = state.copyWith(
        isLoading: false,
        isSuccess: true,
        userData: data['user'],
      );
    } on DioException catch (e) {
      String errMsg = 'Login failed';
      if (e.response?.data != null && e.response!.data['detail'] != null) {
        errMsg = e.response!.data['detail'].toString();
      }
      state = state.copyWith(isLoading: false, error: errMsg);
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }

  Future<void> register(String email, String password, String fullName) async {
    state = state.copyWith(isLoading: true, error: null, isSuccess: false);
    try {
      final dio = await _apiClient.dioWithToken;
      final response = await dio.post('/auth/register', data: {
        'email': email,
        'password': password,
        'full_name': fullName,
        'preferred_language': 'en',
      });

      final data = response.data;
      await _apiClient.saveTokens(data['access_token'], data['refresh_token']);
      
      state = state.copyWith(
        isLoading: false,
        isSuccess: true,
        userData: data['user'],
      );
    } on DioException catch (e) {
      String errMsg = 'Registration failed';
      if (e.response?.data != null && e.response!.data['detail'] != null) {
        errMsg = e.response!.data['detail'].toString();
      }
      state = state.copyWith(isLoading: false, error: errMsg);
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }
}

// Provider for AuthNotifier
final authProvider = StateNotifierProvider<AuthNotifier, AuthState>((ref) {
  final apiClient = ref.watch(apiClientProvider);
  return AuthNotifier(apiClient);
});