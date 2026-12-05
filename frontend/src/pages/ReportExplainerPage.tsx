import React, { useState } from 'react';
import { Upload, CheckCircle2 } from 'lucide-react';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_REPORT_ITEMS } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';

interface EditableRow {
  id: string;
  rawName: string;
  value: string;
  unit: string;
  refRange: string;
  status: string;
  confidence: number;
  source: string;
}

interface ReportDetailApi {
  id: string;
  ocr_status: string;
  ocr_progress_pct: number;
  explanation_lines: string[];
  suggested_questions: string[];
  results: Array<{
    id: string;
    raw_test_name: string;
    extracted_value_raw: string;
    unit: string | null;
    ocr_confidence: number;
    interpretation_status: string;
    plain_language_note: string | null;
  }>;
}

export default function ReportExplainerPage() {
  const { user } = useAuth();
  const [fileName, setFileName] = useState('sample-blood-report-demo.pdf');
  const [reportId, setReportId] = useState<string | null>(null);
  const [ocrStatus, setOcrStatus] = useState<string>('idle');
  const [ocrProgress, setOcrProgress] = useState<number>(0);
  const [rows, setRows] = useState<EditableRow[]>(MOCK_REPORT_ITEMS);
  const [explanations, setExplanations] = useState<string[]>([]);
  const [questions, setQuestions] = useState<string[]>([]);
  const [confirmed, setConfirmed] = useState(false);
  const [error, setError] = useState('');

  const pollUntilReady = async (id: string) => {
    for (let i = 0; i < 20; i++) {
      const st = await apiFetch<{ ocr_status: string; ocr_progress_pct: number; ocr_error_code: string | null }>(
        `/api/v1/reports/${id}/status`
      );
      setOcrStatus(st.ocr_status);
      setOcrProgress(st.ocr_progress_pct);
      if (st.ocr_status === 'awaiting_confirmation' || st.ocr_status === 'confirmed') {
        const detail = await apiFetch<ReportDetailApi>(`/api/v1/reports/${id}`);
        setRows(
          detail.results.map((r) => ({
            id: r.id,
            rawName: r.raw_test_name,
            value: r.extracted_value_raw,
            unit: r.unit || '',
            refRange: 'Checked on confirm',
            status: r.interpretation_status,
            confidence: r.ocr_confidence,
            source: 'ReferenceRanges Table',
          }))
        );
        return;
      }
      if (st.ocr_status === 'failed') {
        setError(`OCR failed: ${st.ocr_error_code || 'Unknown error'}`);
        return;
      }
      await new Promise((res) => setTimeout(res, 400));
    }
  };

  const handleFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    setError('');
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.size > 10 * 1024 * 1024) {
      setError('File exceeds 10 MB maximum.');
      return;
    }
    const ok = ['application/pdf', 'image/jpeg', 'image/png'].includes(file.type);
    if (!ok) {
      setError('Only PDF, JPG, or PNG files are allowed.');
      return;
    }
    setFileName(file.name);
    setConfirmed(false);

    if (user && user.role !== 'admin') {
      try {
        const form = new FormData();
        form.append('file', file);
        const res = await apiFetch<{ id: string; ocr_status: string; ocr_progress_pct: number }>(
          '/api/v1/reports/upload',
          { method: 'POST', body: form }
        );
        setReportId(res.id);
        setOcrStatus(res.ocr_status);
        setOcrProgress(res.ocr_progress_pct);
        await pollUntilReady(res.id);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Upload failed');
      }
    }
  };

  const updateValue = (id: string, val: string) => {
    setRows((prev) => prev.map((r) => (r.id === id ? { ...r, value: val } : r)));
    setConfirmed(false);
  };

  const handleConfirm = async () => {
    setError('');
    if (user && reportId) {
      try {
        const detail = await apiFetch<ReportDetailApi>(`/api/v1/reports/${reportId}/confirm`, {
          method: 'POST',
          body: JSON.stringify({
            items: rows.map((r) => ({
              id: r.id,
              raw_test_name: r.rawName,
              value: r.value,
              unit: r.unit || null,
            })),
          }),
        });
        setRows(
          detail.results.map((r) => ({
            id: r.id,
            rawName: r.raw_test_name,
            value: r.extracted_value_raw,
            unit: r.unit || '',
            refRange: 'Versioned DB Range',
            status: r.interpretation_status,
            confidence: r.ocr_confidence,
            source: r.plain_language_note || 'ReferenceRanges',
          }))
        );
        setExplanations(detail.explanation_lines);
        setQuestions(detail.suggested_questions);
        setConfirmed(true);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Confirmation failed');
      }
      return;
    }

    setExplanations([
      `Hemoglobin (${rows[0]?.value} g/dL) is below the adult female reference range (12.0–15.5 g/dL). Discuss iron/nutrition testing with your doctor.`,
      `Fasting Blood Glucose (${rows[1]?.value} mg/dL) is above the standard 70–99 mg/dL range. Discuss repeat testing with your doctor.`,
      'XYZ-Lab-Code-99 is listed as not interpreted — ask your lab or doctor.',
    ]);
    setQuestions([
      'Do I need a repeat fasting blood sugar or HbA1c test?',
      'What could explain my lower hemoglobin level?',
      'Should I adjust my diet or take any supplements?',
      'When should I re-test these values?',
      'What does the unrecognized test code XYZ-Lab-Code-99 measure?',
    ]);
    setConfirmed(true);
  };

  return (
    <div className="space-y-6">
      <Card>
        <PageHeader
          title="Lab Report Explainer"
          subtitle="Upload PDF/JPG/PNG (max 10 MB). Verify extracted values before seeing plain-language explanations."
        />
        <label className="inline-flex min-h-[52px] cursor-pointer items-center gap-2 rounded-2xl bg-primary px-5 py-3 font-bold text-white hover:bg-primary-dark">
          <Upload className="h-5 w-5" />
          <span>Select Report File</span>
          <input type="file" accept=".pdf,.jpg,.jpeg,.png" onChange={handleFile} className="sr-only" />
        </label>
        <p className="mt-2 text-sm text-slate-700">
          Active file: <strong>{fileName}</strong>
          {ocrStatus !== 'idle' && ` · OCR: ${ocrStatus} (${ocrProgress}%)`}
        </p>
        {error && <p role="alert" className="mt-2 text-red-700 font-semibold">{error}</p>}
      </Card>

      <Card>
        <h2 className="text-xl font-bold text-primary mb-2">Step 1: Review & Edit Extracted Values</h2>
        <p className="text-sm text-slate-700 mb-4">Check numbers against your paper report. Unrecognized tests are marked "not interpreted".</p>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200 text-sm">
                <th className="py-2 pr-3">Test</th>
                <th className="py-2 pr-3">Value (Editable)</th>
                <th className="py-2 pr-3">Reference Range</th>
                <th className="py-2 pr-3">OCR Confidence</th>
                <th className="py-2">Status</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id} className="border-b border-slate-100">
                  <td className="py-3 pr-3 font-semibold">{r.rawName}</td>
                  <td className="py-3 pr-3">
                    <input
                      aria-label={`Value for ${r.rawName}`}
                      value={r.value}
                      onChange={(e) => updateValue(r.id, e.target.value)}
                      className="w-24 rounded-lg border border-slate-300 px-2 py-1"
                    />{' '}
                    <span className="text-sm text-slate-600">{r.unit}</span>
                  </td>
                  <td className="py-3 pr-3 text-sm">{r.refRange} <br /><span className="text-xs text-slate-500">{r.source}</span></td>
                  <td className="py-3 pr-3">{Math.round(r.confidence * 100)}%</td>
                  <td className="py-3">
                    <Badge tone={r.status === 'normal' ? 'green' : r.status === 'not_interpreted' ? 'slate' : 'amber'}>
                      {r.status === 'not_interpreted' ? 'not interpreted' : r.status}
                    </Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="mt-4">
          <BigActionButton
            icon={<CheckCircle2 className="h-5 w-5" />}
            label="Confirm Values & Show Plain-Language Summary"
            onClick={handleConfirm}
          />
        </div>
      </Card>

      {confirmed && (
        <Card className="border-2 border-primary">
          <h2 className="text-xl font-bold text-primary">Plain-Language Explanation (Not a Diagnosis)</h2>
          <ul className="mt-2 list-disc pl-6 space-y-1">
            {explanations.map((line, i) => (
              <li key={i}>{line}</li>
            ))}
          </ul>
          <h3 className="mt-4 font-bold text-primary">5 Suggested Questions for Your Doctor</h3>
          <ol className="mt-1 list-decimal pl-6 space-y-1 text-slate-800">
            {questions.map((q, i) => (
              <li key={i}>{q}</li>
            ))}
          </ol>
        </Card>
      )}
    </div>
  );
}
