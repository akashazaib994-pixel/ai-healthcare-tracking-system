import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:file_picker/file_picker.dart';
import 'package:dio/dio.dart';
import '../../core/theme/app_theme.dart';
import '../../shared/widgets/custom_button.dart';
import '../auth/auth_provider.dart';
import '../symptoms/medicine_screen.dart'; 

class ReportUploadScreen extends ConsumerStatefulWidget {
  const ReportUploadScreen({super.key});

  @override
  ConsumerState<ReportUploadScreen> createState() => _ReportUploadScreenState();
}

class _ReportUploadScreenState extends ConsumerState<ReportUploadScreen> {
  PlatformFile? _selectedFile;
  bool _isLoading = false;
  Map<String, dynamic>? _analysisResult;

  Future<void> _pickFile() async {
    try {
      // In the newest file_picker version, this returns a List<PlatformFile>?
      final result = await FilePicker.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['pdf', 'jpg', 'jpeg', 'png'],
      );

      // ✅ Check if result is not null and the list is not empty
      if (result.isNotEmpty) {
        setState(() {
          _selectedFile = result.first; // Access the first file directly
          _analysisResult = null;
        });
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error picking file: $e'), backgroundColor: Colors.red),
        );
      }
    }
  }

  Future<void> _uploadAndAnalyze() async {
    if (_selectedFile == null) return;

    setState(() => _isLoading = true);

    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;

      final fileBytes = await _selectedFile!.readAsBytes();

      final multipartFile = MultipartFile.fromBytes(
        fileBytes,
        filename: _selectedFile!.name,
      );

      final formData = FormData.fromMap({
        'file': multipartFile,
        'report_type': 'lab',
      });

      final uploadResponse = await dio.post(
        '/reports/upload',
        data: formData,
        options: Options(headers: {'Content-Type': 'multipart/form-data'}),
      );

      final reportId = uploadResponse.data['id'];

      final analysisResponse = await dio.post(
        '/reports/$reportId/analyze',
        data: {'report_type': 'lab', 'language': 'en'},
      );

      setState(() {
        _analysisResult = analysisResponse.data;
        _isLoading = false;
      });
    } on DioException catch (e) {
      setState(() => _isLoading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(e.response?.data?['detail'] ?? 'Upload failed. Check backend.'),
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
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Upload Report', style: TextStyle(fontWeight: FontWeight.bold)),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          children: [
            const SizedBox(height: 20),
            const Icon(Icons.cloud_upload_outlined, size: 80, color: AppTheme.primary),
            const SizedBox(height: 20),
            const Text(
              'Upload Medical Report',
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 10),
            const Text(
              'Select a PDF or Image (JPG, PNG) for AI analysis.',
              style: TextStyle(color: AppTheme.mutedText),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 30),

            InkWell(
              onTap: _pickFile,
              borderRadius: BorderRadius.circular(16),
              child: Container(
                padding: const EdgeInsets.all(20),
                width: double.infinity,
                decoration: BoxDecoration(
                  color: AppTheme.primary.withValues(alpha: 0.05),
                  border: Border.all(color: AppTheme.primary.withValues(alpha: 0.5), style: BorderStyle.solid),
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Column(
                  children: [
                    const Icon(Icons.insert_drive_file, size: 40, color: AppTheme.primary),
                    const SizedBox(height: 10),
                    Text(
                      _selectedFile?.name ?? 'Tap to select file',
                      style: const TextStyle(fontWeight: FontWeight.bold),
                      textAlign: TextAlign.center,
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 20),

            if (_selectedFile != null)
              CustomButton(
                text: _isLoading ? 'Analyzing with AI...' : 'Upload & Analyze',
                isLoading: _isLoading,
                onPressed: _uploadAndAnalyze,
              ),

            const SizedBox(height: 30),

            // Analysis Result Area
            if (_analysisResult != null)
              Expanded(
                child: SingleChildScrollView(
                  child: Card(
                    elevation: 2,
                    child: Padding(
                      padding: const EdgeInsets.all(16.0),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('AI Summary:', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: AppTheme.primaryDark)),
                          const SizedBox(height: 8),
                          Text(_analysisResult!['summary'] ?? 'No summary available.'),
                          const Divider(height: 30),
                          const Text('Key Findings:', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: AppTheme.primaryDark)),
                          const SizedBox(height: 8),
                          ...(_analysisResult!['key_findings'] as List?)?.map((f) => 
                            Padding(
                              padding: const EdgeInsets.only(bottom: 8.0),
                              child: Text('• ${f['parameter']}: ${f['value']} (${f['status']})'),
                            )
                          ) ?? [const Text('No findings available')],
                          
                          // 🟠 NEW BUTTON: Get Medicines Based on Report
                          const SizedBox(height: 20),
                          ElevatedButton.icon(
                            onPressed: () {
                              Navigator.push(
                                context,
                                MaterialPageRoute(
                                  builder: (context) => MedicineScreen(
                                    condition: "Based on lab report: ${_analysisResult!['summary']}",
                                    symptoms: "Results of uploaded medical report",
                                  ),
                                ),
                              );
                            },
                            icon: const Icon(Icons.medication),
                            label: const Text('Get Medicines Based on Report'),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: AppTheme.primaryDark,
                              foregroundColor: Colors.white,
                              minimumSize: const Size(double.infinity, 50),
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(12),
                              ),
                            ),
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
