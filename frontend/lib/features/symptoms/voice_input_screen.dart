// ignore_for_file: unused_import

import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:record/record.dart';
import 'package:dio/dio.dart';
import '../../core/api/api_client.dart';
import '../../core/theme/app_theme.dart';
import '../../shared/widgets/custom_button.dart';
import '../auth/auth_provider.dart';

class VoiceInputScreen extends ConsumerStatefulWidget {
  const VoiceInputScreen({super.key});

  @override
  ConsumerState<VoiceInputScreen> createState() => _VoiceInputScreenState();
}

class _VoiceInputScreenState extends ConsumerState<VoiceInputScreen> {
  final AudioRecorder _audioRecorder = AudioRecorder();
  bool _isRecording = false;
  bool _isLoading = false;
  
  // For Web, this will be a Blob URL. For Mobile, a file path.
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
          SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
        );
      }
    }
  }

  Future<void> _stopRecording() async {
    try {
      // In newer record versions, stop() returns a String? (path on mobile, blob URL on web)
      final path = await _audioRecorder.stop();
      
      setState(() {
        _audioPathOrUrl = path;
        _isRecording = false;
      });
    } catch (e) {
      setState(() => _isRecording = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
        );
      }
    }
  }

  Future<void> _analyzeAudio() async {
    if (_audioPathOrUrl == null) return;

    setState(() {
      _isLoading = true;
    });

    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;

      MultipartFile multipartFile;

      // Handle Web vs Mobile
      if (_audioPathOrUrl!.startsWith('blob:')) {
        // Web: Fetch the blob URL and convert to bytes
        final response = await Dio().get(
          _audioPathOrUrl!,
          options: Options(responseType: ResponseType.bytes),
        );
        multipartFile = MultipartFile.fromBytes(
          response.data,
          filename: 'audio.webm',
        );
      } else {
        // Mobile: Use the file path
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
            backgroundColor: Colors.red,
          ),
        );
      }
    } catch (e) {
      setState(() => _isLoading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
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
            const SizedBox(height: 40),
            const Text(
              'Speak your symptoms',
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 10),
            const Text(
              'Tap the microphone and describe how you feel.',
              style: TextStyle(color: Colors.grey),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 60),

            GestureDetector(
              onTap: _isRecording ? _stopRecording : _startRecording,
              child: Container(
                width: 120,
                height: 120,
                decoration: BoxDecoration(
                  color: _isRecording ? Colors.red : AppTheme.primaryColor,
                  shape: BoxShape.circle,
                  boxShadow: [
                    BoxShadow(
                      color: (_isRecording ? Colors.red : AppTheme.primaryColor).withOpacity(0.4),
                      blurRadius: 20,
                      spreadRadius: 5,
                    )
                  ],
                ),
                child: Icon(
                  _isRecording ? Icons.stop : Icons.mic,
                  size: 60,
                  color: Colors.white,
                ),
              ),
            ),
            const SizedBox(height: 20),
            
            Text(
              _isRecording ? 'Recording... Tap to stop' : 'Tap to record',
              style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
                color: _isRecording ? Colors.red : Colors.grey,
              ),
            ),

            const SizedBox(height: 40),

            if (_audioPathOrUrl != null && !_isRecording)
              CustomButton(
                text: _isLoading ? 'Analyzing...' : 'Analyze Recording',
                isLoading: _isLoading,
                onPressed: _analyzeAudio,
              ),

            const SizedBox(height: 30),

            if (_analysisResult != null)
              Expanded(
                child: SingleChildScrollView(
                  child: Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16.0),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Transcribed Text:', style: TextStyle(fontWeight: FontWeight.bold)),
                          Text(_analysisResult!['transcription'] ?? ''),
                          const Divider(),
                          const Text('AI Analysis:', style: TextStyle(fontWeight: FontWeight.bold)),
                          Text('Detected Department: ${_analysisResult!['analysis']['detected_department']}'),
                          const SizedBox(height: 8),
                          ...(_analysisResult!['analysis']['possible_conditions'] as List).map((c) => 
                            Text('• ${c['name']} (${(c['confidence'] * 100).toStringAsFixed(0)}%)')
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}