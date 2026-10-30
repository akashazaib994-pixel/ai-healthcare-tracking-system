import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:dio/dio.dart';
import '../../core/api/api_client.dart';
import 'medicine_screen.dart';
import 'lab_test_screen.dart';

// Provider for API Client
final apiClientProvider = Provider((ref) => ApiClient());

class SymptomsScreen extends ConsumerStatefulWidget {
  const SymptomsScreen({super.key});

  @override
  ConsumerState<SymptomsScreen> createState() => _SymptomsScreenState();
}

class _SymptomsScreenState extends ConsumerState<SymptomsScreen> {
  final _symptomController = TextEditingController();
  bool _isLoading = false;
  Map<String, dynamic>? _analysisResult;
  String? _errorMessage;

  Future<void> _analyzeSymptoms() async {
    if (_symptomController.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please enter your symptoms')),
      );
      return;
    }

    setState(() {
      _isLoading = true;
      _errorMessage = null;
      _analysisResult = null;
    });

    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;
      
      final response = await dio.post('/analysis/symptoms', data: {
        'symptoms': _symptomController.text.trim(),
        'department': 'auto',
        'language': 'en',
      });

      setState(() {
        _analysisResult = response.data;
        _isLoading = false;
      });
    } on DioException catch (e) {
      setState(() {
        _errorMessage = e.response?.data?['detail'] ?? 'Failed to analyze symptoms.';
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _errorMessage = e.toString();
        _isLoading = false;
      });
    }
  }

  @override
  void dispose() {
    _symptomController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Symptom Analysis')),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Describe your symptoms',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 10),
            const Text(
              'Our AI will analyze them and suggest possible conditions.',
              style: TextStyle(color: Colors.grey),
            ),
            const SizedBox(height: 20),

            // Input Field
            TextField(
              controller: _symptomController,
              maxLines: 4,
              decoration: InputDecoration(
                hintText: 'e.g., I have a headache and mild fever for 2 days...',
                filled: true,
                fillColor: Colors.white,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
            ),
            const SizedBox(height: 20),

            // Analyze Button
            ElevatedButton.icon(
              onPressed: _isLoading ? null : _analyzeSymptoms,
              icon: _isLoading
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(
                        strokeWidth: 2,
                        color: Colors.white,
                      ),
                    )
                  : const Icon(Icons.search),
              label: Text(_isLoading ? 'Analyzing...' : 'Analyze with AI'),
              style: ElevatedButton.styleFrom(
                minimumSize: const Size(double.infinity, 50),
                backgroundColor: Theme.of(context).primaryColor,
                foregroundColor: Colors.white,
              ),
            ),

            const SizedBox(height: 30),

            // Error Display
            if (_errorMessage != null)
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.red.shade50,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: Colors.red.shade200),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.error, color: Colors.red),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        _errorMessage!,
                        style: const TextStyle(color: Colors.red),
                      ),
                    ),
                  ],
                ),
              ),

            // Result Display
            if (_analysisResult != null) ...[
              const Text(
                'AI Analysis Result',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 16),
              
              // Severity Badge
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                decoration: BoxDecoration(
                  color: _getSeverityColor(_analysisResult!['severity_level']),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Text(
                  'Severity: ${_analysisResult!['severity_level'].toString().toUpperCase()}',
                  style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
                ),
              ),
              const SizedBox(height: 16),

              // Possible Conditions
              const Text('Possible Conditions:', style: TextStyle(fontWeight: FontWeight.bold)),
              ...(_analysisResult!['possible_conditions'] as List).map((cond) {
                return Card(
                  margin: const EdgeInsets.only(top: 8),
                  child: ListTile(
                    leading: const Icon(Icons.coronavirus, color: Colors.teal),
                    title: Text(cond['name']),
                    subtitle: Text(cond['description'] ?? ''),
                    trailing: Text('${(cond['confidence'] * 100).toStringAsFixed(0)}%'),
                  ),
                );
              }),

              const SizedBox(height: 16),

              // Recommended Actions
              const Text('Recommended Actions:', style: TextStyle(fontWeight: FontWeight.bold)),
              ...(_analysisResult!['recommended_actions'] as List).map((action) {
                return Padding(
                  padding: const EdgeInsets.only(top: 8.0),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Icon(Icons.check_circle, color: Colors.green, size: 20),
                      const SizedBox(width: 8),
                      Expanded(child: Text(action)),
                    ],
                  ),
                );
              }),

              const SizedBox(height: 16),

                            // Add these two buttons
              if ((_analysisResult!['possible_conditions'] as List).isNotEmpty) ...[
                ElevatedButton.icon(
                  onPressed: () {
                    final firstCondition = _analysisResult!['possible_conditions'][0]['name'];
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => MedicineScreen(
                          condition: firstCondition,
                          symptoms: _symptomController.text,
                        ),
                      ),
                    );
                  },
                  icon: const Icon(Icons.medication),
                  label: const Text('Get Medicine Recommendations'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.orange,
                    foregroundColor: Colors.white,
                    minimumSize: const Size(double.infinity, 50),
                  ),
                ),
                const SizedBox(height: 10),
                ElevatedButton.icon(
                  onPressed: () {
                    final firstCondition = _analysisResult!['possible_conditions'][0]['name'];
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => LabTestScreen(
                          condition: firstCondition,
                          symptoms: _symptomController.text,
                        ),
                      ),
                    );
                  },
                  icon: const Icon(Icons.science),
                  label: const Text('View Recommended Lab Tests'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blueAccent,
                    foregroundColor: Colors.white,
                    minimumSize: const Size(double.infinity, 50),
                  ),
                ),
                const SizedBox(height: 20),
              ],

              // Disclaimer (already there)
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.grey.shade100,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  _analysisResult!['disclaimer'] ?? '',
                  style: const TextStyle(fontSize: 12, fontStyle: FontStyle.italic, color: Colors.grey),
                ),
              ),

              // Disclaimer
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.grey.shade100,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  _analysisResult!['disclaimer'] ?? '',
                  style: const TextStyle(fontSize: 12, fontStyle: FontStyle.italic, color: Colors.grey),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Color _getSeverityColor(String severity) {
    switch (severity) {
      case 'mild': return Colors.green;
      case 'moderate': return Colors.orange;
      case 'severe': return Colors.red;
      default: return Colors.grey;
    }
  }
}