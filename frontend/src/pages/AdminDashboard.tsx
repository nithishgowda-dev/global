import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_ANALYTICS_AGGREGATES } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';

interface AdminUserRow {
  id: string;
  role: string;
  full_name: string;
  is_verified: boolean;
  is_active: boolean;
}

interface AuditLogRow {
  id: string;
  actor_role: string;
  action: string;
  resource_type: string;
  reason: string;
  outcome: string;
  occurred_at: string;
}

export default function AdminDashboard() {
  const { user } = useAuth();
  const [users, setUsers] = useState<AdminUserRow[]>([]);
  const [logs, setLogs] = useState<AuditLogRow[]>([]);
  const [apiError, setApiError] = useState('');

  const loadAdminData = async () => {
    if (!user || user.role !== 'admin') return;
    setApiError('');
    try {
      const [u, l] = await Promise.all([
        apiFetch<AdminUserRow[]>('/api/v1/admin/users'),
        apiFetch<AuditLogRow[]>('/api/v1/admin/audit-logs?limit=25'),
      ]);
      setUsers(u);
      setLogs(l);
    } catch (err) {
      setApiError(err instanceof Error ? err.message : 'Unable to load admin API');
    }
  };

  useEffect(() => {
    loadAdminData();
  }, [user]);

  const verifyUser = async (id: string) => {
    try {
      await apiFetch(`/api/v1/admin/users/${id}/verify`, { method: 'PATCH' });
      await loadAdminData();
    } catch (err) {
      setApiError(err instanceof Error ? err.message : 'Verification failed');
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <PageHeader
          title="Admin Operations Desk"
          subtitle="Strict privacy boundary: Admins view ONLY k-anonymized aggregates (k >= 10), user verification status, and metadata audit logs — zero patient PHI."
          rightSlot={<Badge tone="red">No PHI Access</Badge>}
        />
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Link to="/analytics" className="rounded-2xl bg-primary p-4 font-bold text-white">
            k-Anonymized Analytics
          </Link>
          <Link to="/facilities" className="rounded-2xl bg-mint p-4 font-bold text-primary">
            Verify Facilities
          </Link>
          <Link to="/library" className="rounded-2xl bg-mint p-4 font-bold text-primary">
            Knowledge Approvals
          </Link>
          <Link to="/schemes" className="rounded-2xl bg-mint p-4 font-bold text-primary">
            Manage Schemes
          </Link>
        </div>
      </Card>

      {user?.role === 'admin' ? (
        <>
          {apiError && <p role="alert" className="rounded-xl bg-red-100 p-3 font-semibold text-red-900">{apiError}</p>}

          <Card>
            <h2 className="text-xl font-bold text-primary mb-3">Staff & User Verification (Live API)</h2>
            <div className="space-y-2">
              {users.map((u) => (
                <div key={u.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-3">
                  <div>
                    <p className="font-bold">{u.full_name}</p>
                    <p className="text-sm text-slate-700">Role: {u.role}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge tone={u.is_verified ? 'green' : 'amber'}>
                      {u.is_verified ? 'Verified' : 'Pending'}
                    </Badge>
                    {!u.is_verified && (
                      <BigActionButton label="Verify Account" onClick={() => verifyUser(u.id)} />
                    )}
                  </div>
                </div>
              ))}
            </div>
          </Card>

          <Card>
            <h2 className="text-xl font-bold text-primary mb-3">Immutable Audit Log (Metadata Only)</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200">
                    <th className="py-2 pr-3">Actor Role</th>
                    <th className="py-2 pr-3">Action</th>
                    <th className="py-2 pr-3">Outcome</th>
                    <th className="py-2">Reason</th>
                  </tr>
                </thead>
                <tbody>
                  {logs.map((l) => (
                    <tr key={l.id} className="border-b border-slate-100">
                      <td className="py-2 pr-3 font-semibold">{l.actor_role}</td>
                      <td className="py-2 pr-3">{l.action}</td>
                      <td className="py-2 pr-3">
                        <Badge tone={l.outcome === 'allowed' ? 'green' : 'red'}>{l.outcome}</Badge>
                      </td>
                      <td className="py-2">{l.reason}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      ) : (
        <Card>
          <p className="font-semibold text-slate-800">
            Sign in as an <strong>Admin</strong> on <Link to="/login" className="text-primary underline">Login</Link> to manage user verifications and view live audit logs.
          </p>
        </Card>
      )}

      <Card>
        <h2 className="text-xl font-bold text-primary mb-3">Community Aggregates Preview (k &ge; 10)</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200 text-sm text-slate-700">
                <th className="py-2 pr-4">Cohort</th>
                <th className="py-2 pr-4">Elevated BP %</th>
                <th className="py-2 pr-4">Elevated Sugar %</th>
                <th className="py-2">Total Visits</th>
              </tr>
            </thead>
            <tbody>
              {MOCK_ANALYTICS_AGGREGATES.map((row) => (
                <tr key={row.group} className="border-b border-slate-100">
                  <td className="py-3 pr-4 font-semibold">{row.group}</td>
                  <td className="py-3 pr-4">{row.suppressed ? 'Suppressed (k<10)' : `${row.highBpPct}%`}</td>
                  <td className="py-3 pr-4">{row.suppressed ? 'Suppressed (k<10)' : `${row.highSugarPct}%`}</td>
                  <td className="py-3">{row.suppressed ? 'Suppressed (k<10)' : row.visits}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
