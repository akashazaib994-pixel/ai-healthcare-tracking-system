import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart'; // 👈 Added for context.push
import 'package:record/record.dart';
import 'package:dio/dio.dart';
import '../../core/api/api_client.dart';
import '../../core/theme/app_theme.dart';
import '../../shared/widgets/custom_button.dart';
import '../auth/auth_provider.dart';
import 'medicine_screen.dart';
import 'lab_test_screen.dart';

class VoiceInputScreen extends ConsumerStatefulWidget {
  const VoiceInputScreen({super.key});

  @override
  ConsumerState<VoiceInputScreen> createState() => _VoiceInputScreenState();
}

class _VoiceInputScreenState extends ConsumerState<VoiceInputScreen> {
  final AudioRecorder _audioRecorder = AudioRecorder();
  bool _isRecording = false;
  bool _isLoading = false;
  
  String? _audioPathOrUrl; 
  Map<String, dynamic>? _analysisResult;

  Future<void> _startRecording() async {
    try {
      if (await _audioRecorder.hasPermission()) {
        await _audioRecorder.start(const RecordConfig(), path: '');
        setState(() {
          _isRecording = true;
          _analysisResult = null;
        });
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e'), backgroundColor: AppTheme.signalRed),
        );
      }
    }
  }

  Future<void> _stopRecording() async {
    try {
      final path = await _audioRecorder.stop();
      setState(() {
        _audioPathOrUrl = path;
        _isRecording = false;
      });
    } catch (e) {
      setState(() => _isRecording = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e'), backgroundColor: AppTheme.signalRed),
        );
      }
    }
  }

  Future<void> _analyzeAudio() async {
    if (_audioPathOrUrl == null) return;

    setState(() => _isLoading = true);

    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;

      MultipartFile multipartFile;

      if (_audioPathOrUrl!.startsWith('blob:')) {
        final response = await Dio().get(
          _audioPathOrUrl!,
          options: Options(responseType: ResponseType.bytes),
        );
        multipartFile = MultipartFile.fromBytes(
          response.data,
          filename: 'audio.webm',
        );
      } else {
        multipartFile = await MultipartFile.fromFile(
          _audioPathOrUrl!,
          filename: 'audio.m4a',
        );
      }

      final formData = FormData.fromMap({
        'audio': multipartFile,
        'department': 'auto',
        'language': 'en',
      });

      final response = await dio.post(
        '/analysis/symptoms/voice',
        data: formData,
        options: Options(headers: {'Content-Type': 'multipart/form-data'}),
      );

      setState(() {
        _analysisResult = response.data;
        _isLoading = false;
      });
    } on DioException catch (e) {
      setState(() => _isLoading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(e.response?.data?['detail'] ?? 'Analysis failed'),
            backgroundColor: AppTheme.signalRed,
          ),
        );
      }
    } catch (e) {
      setState(() => _isLoading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e'), backgroundColor: AppTheme.signalRed),
        );
      }
    }
  }

  @override
  void dispose() {
    _audioRecorder.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Voice Analysis')),
      body: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          children: [
            const SizedBox(height: 20),
            const Text(
              'Speak your symptoms',
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: AppTheme.moonlitSilver),
            ),
            const SizedBox(height: 10),
            const Text(
              'Tap the microphone and describe how you feel.',
              style: TextStyle(color: AppTheme.mutedSilver),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 40),

            // Microphone Button
            GestureDetector(
              onTap: _isRecording ? _stopRecording : _startRecording,
              child: Container(
                width: 100,
                height: 100,
                decoration: BoxDecoration(
                  color: _isRecording ? AppTheme.signalRed : AppTheme.darkGrey,
                  shape: BoxShape.circle,
                  border: Border.all(
                    color: _isRecording ? AppTheme.signalRed : AppTheme.moonlitSilver.withValues(alpha: 0.2), 
                    width: 2
                  ),
                  boxShadow: [
                    BoxShadow(
                      color: (_isRecording ? AppTheme.signalRed : AppTheme.signalRed).withValues(alpha: 0.3),
                      blurRadius: 20,
                      spreadRadius: 5,
                    )
                  ],
                ),
                child: Icon(
                  _isRecording ? Icons.stop : Icons.mic,
                  size: 50,
                  color: _isRecording ? Colors.white : AppTheme.signalRed,
                ),
              ),
            ),
            const SizedBox(height: 20),
            
            Text(
              _isRecording ? 'Recording... Tap to stop' : 'Tap to record',
              style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
                color: _isRecording ? AppTheme.signalRed : AppTheme.mutedSilver,
              ),
            ),

            const SizedBox(height: 30),

            if (_audioPathOrUrl != null && !_isRecording)
              CustomButton(
                text: _isLoading ? 'Analyzing...' : 'Analyze Recording',
                isLoading: _isLoading,
                onPressed: _analyzeAudio,
              ),

            const SizedBox(height: 30),

            // The Diagnostic Workflow (Matches Chat UI)
            if (_analysisResult != null)
              Expanded(
                child: SingleChildScrollView(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Container(
                        padding: const EdgeInsets.all(16),
                        decoration: BoxDecoration(
                          color: AppTheme.darkGrey,
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(color: Colors.white10),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Text('Transcribed Text:', style: TextStyle(fontWeight: FontWeight.bold, color: AppTheme.moonlitSilver)),
                            Text(_analysisResult!['transcription'] ?? '', style: const TextStyle(color: AppTheme.mutedSilver)),
                            const Divider(color: Colors.white10, height: 20),
                            const Text('AI Analysis:', style: TextStyle(fontWeight: FontWeight.bold, color: AppTheme.moonlitSilver)),
                            Text('Department: ${_analysisResult!['analysis']['detected_department']}', style: const TextStyle(color: AppTheme.mutedSilver)),
                            const SizedBox(height: 8),
                            ...(_analysisResult!['analysis']['possible_conditions'] as List).map((c) => 
                              Text('• ${c['name']} (${(c['confidence'] * 100).toStringAsFixed(0)}%)', style: const TextStyle(color: AppTheme.signalRed))
                            ),
                          ],
                        ),
                      ),
                      
                      const SizedBox(height: 20),
                      
                      // Next Step Buttons
                      if (_analysisResult!['analysis']['severity_level'] == 'severe') ...[
                        Container(
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            color: AppTheme.signalRed.withValues(alpha: 0.1),
                            border: Border.all(color: AppTheme.signalRed, width: 2),
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: const Column(
                            children: [
                              Icon(Icons.warning_amber_rounded, color: AppTheme.signalRed, size: 40),
                              SizedBox(height: 8),
                              Text(
                                'URGENT: Go to the Hospital',
                                style: TextStyle(color: AppTheme.signalRed, fontWeight: FontWeight.bold, fontSize: 18),
                                textAlign: TextAlign.center,
                              ),
                              SizedBox(height: 8),
                              Text(
                                'Your symptoms indicate a severe condition. Do NOT self-medicate. Please visit the nearest emergency room immediately.',
                                style: TextStyle(color: AppTheme.moonlitSilver, fontSize: 13),
                                textAlign: TextAlign.center,
                              ),
                            ],
                          ),
                        ),
                      ] else ...[
                        ElevatedButton.icon(
                          onPressed: () {
                            Navigator.push(context, MaterialPageRoute(builder: (_) => LabTestScreen(
                              condition: _analysisResult!['analysis']['possible_conditions'][0]['name'],
                              symptoms: _analysisResult!['transcription'],
                            )));
                          },
                          icon: const Icon(Icons.science, color: Colors.white, size: 20),
                          label: const Text('View Recommended Lab Tests'),
                          style: ElevatedButton.styleFrom(
                            backgroundColor: AppTheme.signalRed,
                            foregroundColor: Colors.white,
                            minimumSize: const Size(double.infinity, 48),
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                          ),
                        ),
                        const SizedBox(height: 8),
                        
                        OutlinedButton.icon(
                          onPressed: () {
                            Navigator.push(context, MaterialPageRoute(builder: (_) => MedicineScreen(
                              condition: _analysisResult!['analysis']['possible_conditions'][0]['name'],
                              symptoms: _analysisResult!['transcription'],
                            )));
                          },
                          icon: const Icon(Icons.medication, color: AppTheme.moonlitSilver, size: 20),
                          label: const Text('Skip Test & Get Basic Medicines'),
                          style: OutlinedButton.styleFrom(
                            foregroundColor: AppTheme.moonlitSilver,
                            side: const BorderSide(color: AppTheme.mutedSilver),
                            minimumSize: const Size(double.infinity, 48),
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                          ),
                        ),
                      ],
                      
                      const SizedBox(height: 16),
                      const Center(
                        child: Text(
                          "Already have the test results?",
                          style: TextStyle(fontSize: 12, color: AppTheme.mutedSilver, fontWeight: FontWeight.bold),
                        ),
                      ),
                      TextButton.icon(
                        onPressed: () {
                          context.push('/reports');
                        },
                        icon: const Icon(Icons.upload_file, size: 16),
                        label: const Text('Upload Lab Report for Final Medicine'),
                        style: TextButton.styleFrom(
                          foregroundColor: AppTheme.moonlitSilver,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}