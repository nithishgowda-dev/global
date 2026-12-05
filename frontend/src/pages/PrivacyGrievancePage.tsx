import React, { useState } from 'react';
import { ShieldCheck } from 'lucide-react';
import { BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';

export default function PrivacyGrievancePage() {
  const [message, setMessage] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;
    setSubmitted(true);
    setMessage('');
  };

  return (
    <div className="space-y-6">
      <Card>
        <PageHeader
          title="Privacy Notice & Grievance Redressal"
          subtitle="Designed to support DPDP Act 2023 principles; requires independent legal review before production."
          rightSlot={<ShieldCheck className="h-8 w-8 text-primary" />}
        />
        <ul className="list-disc pl-6 space-y-2 text-slate-800">
          <li><strong>Purpose Limitation:</strong> Health data is collected only with explicit, granular consent for care coordination and user-requested report explanations.</li>
          <li><strong>No Unconsented Sharing:</strong> Doctors and caregivers see records only through active, revocable, expiring ConsentRecords.</li>
          <li><strong>Security Controls:</strong> Sensitive fields and uploaded files are encrypted at rest; every PHI access is logged immutably.</li>
          <li><strong>Your Rights:</strong> Access, export (JSON/PDF), correct, erase your account, or nominate a representative via Profile & Settings.</li>
          <li><strong>Notice:</strong> No ABDM/ABHA integration or formal legal compliance certification is claimed.</li>
        </ul>
      </Card>

      <Card>
        <h2 className="text-xl font-bold text-primary">Data Protection Grievance Officer (Demo Contact)</h2>
        <p className="mt-1 text-slate-700">Email: grievance-demo@gramhealth.example · Response SLA target: 7 working days.</p>
        <form onSubmit={handleSubmit} className="mt-4 space-y-3">
          <label className="block font-bold" htmlFor="grievance-msg">Submit a Privacy Concern or Correction Request</label>
          <textarea
            id="grievance-msg"
            rows={3}
            required
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Describe your privacy concern..."
            className="w-full rounded-xl border border-slate-300 p-3"
          />
          <BigActionButton type="submit" label="Submit Grievance (Demo)" />
          {submitted && (
            <p role="status" className="font-semibold text-primary">
              Grievance recorded in Phase 1 demo state.
            </p>
          )}
        </form>
      </Card>
    </div>
  );
}
