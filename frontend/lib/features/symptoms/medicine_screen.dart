import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:dio/dio.dart';
import '../auth/auth_provider.dart';
import '../../core/theme/app_theme.dart';

class MedicineScreen extends ConsumerStatefulWidget {
  final String condition;
  final String symptoms;

  const MedicineScreen({
    super.key,
    required this.condition,
    required this.symptoms,
  });

  @override
  ConsumerState<MedicineScreen> createState() => _MedicineScreenState();
}

class _MedicineScreenState extends ConsumerState<MedicineScreen> {
  bool _isLoading = true;
  Map<String, dynamic>? _result;
  String? _error;

  @override
  void initState() {
    super.initState();
    _fetchMedicines();
  }

  Future<void> _fetchMedicines() async {
    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;

      final response = await dio.post('/analysis/medicines', data: {
        'condition': widget.condition,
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
        _error = e.response?.data?['detail'] ?? 'Failed to get medicines.';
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
      appBar: AppBar(title: const Text('Medicine Guidance')),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text('Error: $_error', style: const TextStyle(color: Colors.red)))
              : SingleChildScrollView(
                  padding: const EdgeInsets.all(24.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // Safety Banner
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.red.shade50,
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(color: Colors.red.shade200),
                        ),
                        child: const Text(
                          '⚠️ This is preliminary AI guidance. Do NOT self-medicate. Always consult a qualified doctor.',
                          style: TextStyle(color: Colors.red, fontSize: 12, fontWeight: FontWeight.bold),
                        ),
                      ),
                      const SizedBox(height: 20),

                      const Text('Condition:', style: TextStyle(fontWeight: FontWeight.bold, color: Colors.grey)),
                      Text(widget.condition, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                      const SizedBox(height: 20),

                      const Text('Recommended Medicines:', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                      const SizedBox(height: 10),

                      // Loop through medicines
                      ...(_result!['medicines'] as List).map((med) {
                        return Card(
                          margin: const EdgeInsets.only(bottom: 16),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                          child: Padding(
                            padding: const EdgeInsets.all(16.0),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(
                                  children: [
                                    const Icon(Icons.medication, color: AppTheme.primary),
                                    const SizedBox(width: 8),
                                    Expanded(
                                      child: Text(
                                        med['name'] ?? 'Unknown',
                                        style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                                      ),
                                    ),
                                  ],
                                ),
                                const Divider(),
                                Text('Dosage: ${med['dosage'] ?? 'N/A'}'),
                                Text('Duration: ${med['duration'] ?? 'N/A'}'),
                                const SizedBox(height: 8),
                                Text('Side Effects: ${(med['side_effects'] as List?)?.join(', ') ?? 'N/A'}', 
                                  style: const TextStyle(color: AppTheme.warning, fontSize: 12)),
                                const SizedBox(height: 4),
                                Text('Warnings: ${med['warnings'] ?? 'N/A'}', 
                                  style: const TextStyle(color: Colors.red, fontSize: 12)),
                              ],
                            ),
                          ),
                        );
                      }),
                    ],
                  ),
                ),
    );
  }
}
