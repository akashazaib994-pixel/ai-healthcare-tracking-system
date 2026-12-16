import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:dio/dio.dart';
import 'package:go_router/go_router.dart';
import '../auth/auth_provider.dart';
import '../../core/theme/app_theme.dart';
import 'medicine_screen.dart';
import 'lab_test_screen.dart';

class SymptomsScreen extends ConsumerStatefulWidget {
  const SymptomsScreen({super.key});

  @override
  ConsumerState<SymptomsScreen> createState() => _SymptomsScreenState();
}

class _SymptomsScreenState extends ConsumerState<SymptomsScreen> {
  final TextEditingController _controller = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final List<Map<String, dynamic>> _messages = [];
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _messages.add({
      'isUser': false,
      'text': 'Hello! I am your AI Health Assistant. Please describe your symptoms in detail.',
    });
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  Future<void> _sendMessage() async {
    final text = _controller.text.trim();
    if (text.isEmpty) return;

    setState(() {
      _messages.add({'isUser': true, 'text': text});
      _isLoading = true;
      _controller.clear();
    });
    _scrollToBottom();

    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;

      final response = await dio.post('/analysis/symptoms', data: {
     'symptoms': text,
     'department': 'auto',
     'language': null, // Auto-detect
       });

      final result = response.data;
      final conditions = result['possible_conditions'] as List;
      final severity = result['severity_level'].toString().toUpperCase();
      
      String aiText = "Based on your symptoms, here is my analysis:\n\n";
      aiText += "Severity: $severity\n";
      aiText += "Possible Conditions:\n";
      for (var c in conditions) {
        aiText += "• ${c['name']}\n";
      }
      
      if (result['severity_level'] != 'severe') {
        aiText += "\n📋 Step 1: I highly recommend getting these lab tests to confirm the diagnosis.";
      }

      setState(() {
        _messages.add({
          'isUser': false,
          'text': aiText,
          'rawData': result, 
        });
        _isLoading = false;
      });
      _scrollToBottom();

    } on DioException catch (e) {
      setState(() {
        // Extract the exact professional message from the backend
        final errorMsg = e.response?.data?['detail'] ?? 'Sorry, I am having trouble connecting to the server.';
        _messages.add({'isUser': false, 'text': errorMsg});
        _isLoading = false;
      });
      _scrollToBottom();
    } catch (e) {
      setState(() {
        _messages.add({'isUser': false, 'text': 'Sorry, an unexpected error occurred.'});
        _isLoading = false;
      });
      _scrollToBottom();
    }
  }

  List<TextSpan> _buildMessageSpans(String text, bool isUser) {
    final List<TextSpan> spans = [];
    if (isUser) return [TextSpan(text: text)];

    final lines = text.split('\n');
    for (var line in lines) {
      if (line.contains('Severity: MILD')) {
        spans.add(const TextSpan(text: 'Severity: '));
        spans.add(const TextSpan(text: 'MILD', style: TextStyle(color: AppTheme.success, fontWeight: FontWeight.bold)));
        spans.add(const TextSpan(text: '\n'));
      } else if (line.contains('Severity: MODERATE')) {
        spans.add(const TextSpan(text: 'Severity: '));
        spans.add(const TextSpan(text: 'MODERATE', style: TextStyle(color: AppTheme.warning, fontWeight: FontWeight.bold)));
        spans.add(const TextSpan(text: '\n'));
      } else if (line.contains('Severity: SEVERE')) {
        spans.add(const TextSpan(text: 'Severity: '));
        spans.add(const TextSpan(text: 'SEVERE', style: TextStyle(color: AppTheme.signalRed, fontWeight: FontWeight.bold)));
        spans.add(const TextSpan(text: '\n'));
      } else {
        spans.add(TextSpan(text: '$line\n'));
      }
    }
    return spans;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.background,
      appBar: AppBar(
        title: Container(padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 10), decoration: BoxDecoration(color: AppTheme.card, borderRadius: BorderRadius.circular(28)), child: const Text('Clinical Answer', style: TextStyle(fontSize: 15, fontWeight: FontWeight.w500))),
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              padding: const EdgeInsets.all(16),
              itemCount: _messages.length,
              itemBuilder: (context, index) {
                final msg = _messages[index];
                final isUser = msg['isUser'] as bool;
                
                return Column(
                  crossAxisAlignment: isUser ? CrossAxisAlignment.end : CrossAxisAlignment.start,
                  children: [
                    Container(
                      margin: const EdgeInsets.only(bottom: 12, top: 4),
                      padding: const EdgeInsets.all(16),
                      constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.80),
                      decoration: BoxDecoration(
                        color: isUser ? null : AppTheme.panel,
                        gradient: isUser ? const LinearGradient(colors: [AppTheme.primaryDark, AppTheme.primary]) : null,
                        borderRadius: BorderRadius.only(
                          topLeft: const Radius.circular(22),
                          topRight: const Radius.circular(22),
                          bottomLeft: isUser ? const Radius.circular(22) : const Radius.circular(6),
                          bottomRight: isUser ? const Radius.circular(6) : const Radius.circular(22),
                        ),
                        boxShadow: isUser ? [BoxShadow(color: AppTheme.primary.withValues(alpha: .18), blurRadius: 12, offset: const Offset(0, 5))] : null,
                      ),
                      child: RichText(
                        text: TextSpan(
                          style: TextStyle(
                            color: isUser ? Colors.white : AppTheme.text,
                            fontSize: 15,
                            fontFamily: 'Poppins',
                          ),
                          children: _buildMessageSpans(msg['text'], isUser),
                        ),
                      ),
                    ),
                    
                    if (!isUser && msg['rawData'] != null)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 20.0, top: 4.0),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            if (msg['rawData']['severity_level'] == 'severe') ...[
                              Container(
                                padding: const EdgeInsets.all(16),
                                decoration: BoxDecoration(
                                  color: AppTheme.danger.withValues(alpha: 0.08),
                                  border: Border.all(color: AppTheme.danger, width: 1.5),
                                  borderRadius: BorderRadius.circular(12),
                                ),
                                child: const Column(
                                  children: [
                                    Icon(Icons.warning_amber_rounded, color: AppTheme.danger, size: 40),
                                    SizedBox(height: 8),
                                    Text(
                                      'URGENT: Go to the Hospital',
                                      style: TextStyle(color: AppTheme.danger, fontWeight: FontWeight.bold, fontSize: 18),
                                      textAlign: TextAlign.center,
                                    ),
                                    SizedBox(height: 8),
                                    Text(
                                      'Your symptoms indicate a severe condition. Do NOT self-medicate. Please visit the nearest emergency room or call an ambulance immediately.',
                                      style: TextStyle(color: AppTheme.text, fontSize: 13),
                                      textAlign: TextAlign.center,
                                    ),
                                  ],
                                ),
                              ),
                            ] else ...[
                              ElevatedButton.icon(
                                onPressed: () {
                                  Navigator.push(context, MaterialPageRoute(builder: (_) => LabTestScreen(
                                    condition: msg['rawData']['possible_conditions'][0]['name'],
                                    symptoms: msg['rawData']['symptoms_text'],
                                  )));
                                },
                                icon: const Icon(Icons.science, color: Colors.white, size: 20),
                                label: const Text('View Recommended Lab Tests'),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: AppTheme.primary,
                                  foregroundColor: Colors.white,
                                  minimumSize: const Size(double.infinity, 48),
                                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                                ),
                              ),
                              const SizedBox(height: 8),
                              
                              OutlinedButton.icon(
                                onPressed: () {
                                  Navigator.push(context, MaterialPageRoute(builder: (_) => MedicineScreen(
                                    condition: msg['rawData']['possible_conditions'][0]['name'],
                                    symptoms: msg['rawData']['symptoms_text'],
                                  )));
                                },
                                icon: const Icon(Icons.medication, color: AppTheme.primary, size: 20),
                                label: const Text('Skip Test & Get Basic Medicines'),
                                style: OutlinedButton.styleFrom(
                                  foregroundColor: AppTheme.primary,
                                  side: const BorderSide(color: AppTheme.primary),
                                  minimumSize: const Size(double.infinity, 48),
                                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                                ),
                              ),
                              
                              const SizedBox(height: 12),
                              const Text(
                                "Already have the test results?",
                                style: TextStyle(fontSize: 12, color: AppTheme.mutedSilver, fontWeight: FontWeight.bold),
                                textAlign: TextAlign.center,
                              ),
                              TextButton.icon(
                                onPressed: () {
                                  context.push('/reports');
                                },
                                icon: const Icon(Icons.upload_file, size: 16),
                                label: const Text('Upload Lab Report for Final Medicine'),
                                style: TextButton.styleFrom(
                                  foregroundColor: AppTheme.primary,
                                ),
                              ),
                            ]
                          ],
                        ),
                      ),
                  ],
                );
              },
            ),
          ),
          if (_isLoading)
            Padding(padding: const EdgeInsets.symmetric(vertical: 10), child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
              const Text('Reviewing clinical evidence', style: TextStyle(color: AppTheme.mutedText, fontSize: 12)),
              const SizedBox(width: 10),
              for (final color in [AppTheme.primaryDark, AppTheme.primary, Color(0xFFC4A9FF)])
                Padding(padding: const EdgeInsets.only(right: 4), child: Container(width: 6, height: 6, decoration: BoxDecoration(color: color, shape: BoxShape.circle))),
            ])),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            decoration: BoxDecoration(color: AppTheme.card, boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: .05), blurRadius: 14, offset: const Offset(0, -4))]),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _controller,
                    decoration: const InputDecoration(
                      hintText: 'Describe your symptoms...',
                      border: InputBorder.none,
                      enabledBorder: InputBorder.none,
                      focusedBorder: InputBorder.none,
                      fillColor: Colors.transparent,
                    ),
                    onSubmitted: (_) => _sendMessage(),
                  ),
                ),
                CircleAvatar(
                  backgroundColor: AppTheme.primaryDark,
                  child: IconButton(
                    icon: const Icon(Icons.send, color: Colors.white, size: 20),
                    onPressed: _sendMessage,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
