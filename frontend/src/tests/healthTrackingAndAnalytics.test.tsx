import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import i18n from '../i18n';
import { AuthProvider } from '../context/AuthContext';
import { AppProvider } from '../context/AppContext';
import { AppShell } from '../components/layout/AppShell';
import { AppRoutes } from '../App';

describe('Phase 7 Health Tracking & k-Anonymized Analytics', () => {
  beforeEach(async () => {
    await i18n.changeLanguage('en-IN');
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'preview' }),
      })
    );
  });

  it('evaluates urgent BP thresholds with doctor disclaimer and queues Pending Sync', async () => {
    render(
      <MemoryRouter initialEntries={['/tracking']}>
        <AuthProvider>
          <AppProvider>
            <AppShell>
              <AppRoutes />
            </AppShell>
          </AppProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    const sysInput = await screen.findByLabelText(/Systolic \(mmHg\)/i, {}, { timeout: 3000 });
    const diaInput = screen.getByLabelText(/Diastolic \(mmHg\)/i);
    fireEvent.change(sysInput, { target: { value: '182' } });
    fireEvent.change(diaInput, { target: { value: '94' } });
    fireEvent.click(screen.getByRole('button', { name: /Save Reading/i }));

    expect(await screen.findByText(/^Pending Sync$/i)).toBeInTheDocument();
    expect(screen.getAllByText(/urgent_review/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/above the 180\/120 urgent-review threshold/i)).toBeInTheDocument();
  });

  it('renders k-anonymized analytics suppression badges without exposing suppressed counts', async () => {
    render(
      <MemoryRouter initialEntries={['/analytics']}>
        <AuthProvider>
          <AppProvider>
            <AppShell>
              <AppRoutes />
            </AppShell>
          </AppProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText(/k-Anonymized Analytics/i)).toBeInTheDocument();
    expect(screen.getByText(/^Suppressed$/i)).toBeInTheDocument();
    expect(screen.getAllByText(/k >= 10/i).length).toBeGreaterThanOrEqual(1);
  });
});
