// ignore_for_file: unused_import

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:dio/dio.dart';
import '../../features/auth/auth_provider.dart';
import '../../core/theme/app_theme.dart';

class HistoryScreen extends ConsumerStatefulWidget {
  const HistoryScreen({super.key});

  @override
  ConsumerState<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends ConsumerState<HistoryScreen> {
  bool _isLoading = true;
  List<dynamic> _history = [];
  String? _error;

  @override
  void initState() {
    super.initState();
    _fetchHistory();
  }

  Future<void> _fetchHistory() async {
    try {
      final apiClient = ref.read(apiClientProvider);
      final dio = await apiClient.dioWithToken;
      
      // Fetch symptom analysis history
      final response = await dio.get('/analysis/symptoms');
      setState(() {
        _history = response.data['items'];
        _isLoading = false;
      });
    } on DioException catch (e) {
      setState(() {
        _error = e.response?.data?['detail'] ?? 'Failed to load history';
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
      appBar: AppBar(
        title: const Text('Medical History', style: TextStyle(fontWeight: FontWeight.bold)),
        automaticallyImplyLeading: false, // No back button for bottom nav
      ),
      body: _isLoading
          ? ListView.builder(
              padding: const EdgeInsets.all(16), itemCount: 4,
              itemBuilder: (context, index) => const _HistorySkeleton(),
            )
          : _error != null
              ? Center(child: Text('Error: $_error', style: const TextStyle(color: AppTheme.danger)))
              : _history.isEmpty
                  ? const Center(child: Text('No past analyses found.'))
                  : ListView.builder(
                      padding: const EdgeInsets.all(16),
                      itemCount: _history.length,
                      itemBuilder: (context, index) {
                        final item = _history[index];
                        final rawSeverity = item['severity_level'];
                        final severity = rawSeverity?.toString().toLowerCase() ?? '';
                        final severityLabel = severity.isEmpty ? 'Not specified' : severity.toUpperCase();
                        final date = item['created_at'].toString().substring(0, 10);

                        return Card(
                          margin: const EdgeInsets.only(bottom: 12),
                          color: AppTheme.card,
                          elevation: 1.5,
                          shadowColor: AppTheme.text.withValues(alpha: 0.07),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
                          child: ListTile(
                            contentPadding: const EdgeInsets.all(16),
                            leading: CircleAvatar(
                              backgroundColor: _getSeverityColor(severity).withValues(alpha: 0.1),
                              child: Icon(Icons.medical_information, color: _getSeverityColor(severity)),
                            ),
                            title: Text(
                              item['symptoms_text'] ?? 'Unknown Symptoms',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(fontWeight: FontWeight.bold),
                            ),
                            subtitle: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const SizedBox(height: 4),
                                Text('Department: ${item['detected_department'] ?? 'N/A'}'),
                                Text('Date: $date', style: const TextStyle(color: Colors.grey, fontSize: 12)),
                              ],
                            ),
                            trailing: Container(
                              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                              decoration: BoxDecoration(
                                color: _getSeverityColor(severity).withValues(alpha: 0.12),
                                borderRadius: BorderRadius.circular(10),
                              ),
                              child: Text(
                                severityLabel,
                                style: TextStyle(color: _getSeverityColor(severity), fontSize: 10, fontWeight: FontWeight.bold),
                              ),
                            ),
                          ),
                        );
                      },
                    ),
    );
  }

  Color _getSeverityColor(String severity) {
    switch (severity) {
      case 'mild': return AppTheme.success;
      case 'moderate': return AppTheme.warning;
      case 'severe': return AppTheme.danger;
      default: return AppTheme.mutedText;
    }
  }
}

class _HistorySkeleton extends StatefulWidget {
  const _HistorySkeleton();
  @override State<_HistorySkeleton> createState() => _HistorySkeletonState();
}
class _HistorySkeletonState extends State<_HistorySkeleton> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(vsync: this, duration: const Duration(milliseconds: 1100))..repeat(reverse: true);
  @override void dispose() { _controller.dispose(); super.dispose(); }
  @override Widget build(BuildContext context) => AnimatedBuilder(animation: _controller, builder: (context, _) {
    final color = Color.lerp(const Color(0xFFEAF1F5), const Color(0xFFF7FAFC), _controller.value)!;
    return Card(color: Colors.white, child: Padding(padding: const EdgeInsets.all(18), child: Row(children: [
      CircleAvatar(backgroundColor: color, radius: 23), const SizedBox(width: 14), Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Container(height: 14, width: 160, decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(8))), const SizedBox(height: 10), Container(height: 11, width: 210, decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(8))), const SizedBox(height: 7), Container(height: 11, width: 90, decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(8)))])),
    ])));
  });
}
