import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:dio/dio.dart';
import '../auth/auth_provider.dart';
import '../../core/theme/app_theme.dart';

class LabTestScreen extends ConsumerStatefulWidget {
  final String condition;
  final String symptoms;

  const LabTestScreen({
    super.key,
    required this.condition,
    required this.symptoms,
  });

  @override
  ConsumerState<LabTestScreen> createState() => _LabTestScreenState();
}

class _LabTestScreenState extends ConsumerState<LabTestScreen> {
  bool _isLoading = true;
  Map<String, dynamic>? _result;
  String? _error;

  @override
  void initState() {
    super.initState();
    _fetchLabTests();
  }

  Future<void> _fetchLabTests() async {
    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;

      final response = await dio.post('/analysis/lab-tests', data: {
        'conditions': widget.condition,
        'symptoms': widget.symptoms,
        'department': 'auto',
        'language': 'en',
      });

      setState(() {
        _result = response.data;
        _isLoading = false;
      });
    } on DioException catch (e) {
      setState(() {
        _error = e.response?.data?['detail'] ?? 'Failed to get lab tests.';
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Recommended Lab Tests')),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text('Error: $_error', style: const TextStyle(color: Colors.red)))
              : SingleChildScrollView(
                  padding: const EdgeInsets.all(24.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('Based on your symptoms:', style: TextStyle(color: Colors.grey)),
                      Text(widget.symptoms, style: const TextStyle(fontStyle: FontStyle.italic)),
                      const SizedBox(height: 20),
                      
                      const Text('Recommended Tests:', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                      const SizedBox(height: 16),

                      ...(_result!['recommended_tests'] as List).map((test) {
                        return Card(
                          margin: const EdgeInsets.only(bottom: 12),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                          child: ListTile(
                            leading: const CircleAvatar(
                              backgroundColor: AppTheme.primary,
                              child: Icon(Icons.science, color: Colors.white),
                            ),
                            title: Text(test['name'] ?? 'Unknown Test', style: const TextStyle(fontWeight: FontWeight.bold)),
                            subtitle: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const SizedBox(height: 4),
                                Text('Purpose: ${test['purpose'] ?? 'N/A'}'),
                                if (test['reference_range'] != null)
                                  Text('Range: ${test['reference_range']}', style: const TextStyle(color: Colors.grey, fontSize: 12)),
                              ],
                            ),
                          ),
                        );
                      }),

                      const SizedBox(height: 20),
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: AppTheme.panel,
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(
                          _result!['notes'] ?? 'Please consult your doctor for a physical prescription.',
                          style: const TextStyle(color: AppTheme.text, fontSize: 13),
                        ),
                      ),
                    ],
                  ),
                ),
    );
  }
}
