import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import i18n from '../i18n';
import { AuthProvider } from '../context/AuthContext';
import { AppProvider } from '../context/AppContext';
import { AppShell } from '../components/layout/AppShell';
import { AppRoutes } from '../App';

describe('Phase 9 Emergency SOS, Appointments & Dashboards', () => {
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

  it('displays 112/108/102 call links, no-dispatch disclaimer, and SMS consent toggle on EmergencyPage', async () => {
    render(
      <MemoryRouter initialEntries={['/emergency']}>
        <AuthProvider>
          <AppProvider>
            <AppShell>
              <AppRoutes />
            </AppShell>
          </AppProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText(/cannot dispatch help/i)).toBeInTheDocument();
    const allLinks = screen.getAllByRole('link');
    expect(allLinks.some((a) => a.getAttribute('href') === 'tel:112')).toBe(true);
    expect(allLinks.some((a) => a.getAttribute('href') === 'tel:108')).toBe(true);
    expect(allLinks.some((a) => a.getAttribute('href') === 'tel:102')).toBe(true);
    const smsLinkBefore = screen.getByRole('link', { name: /Send SMS/i });
    expect(smsLinkBefore.getAttribute('href')).not.toContain('Mandya');

    const consentCheckbox = screen.getByRole('checkbox');
    fireEvent.click(consentCheckbox);
    const smsLinkAfter = screen.getByRole('link', { name: /Send SMS/i });
    expect(smsLinkAfter.getAttribute('href')).toContain('Mandya');
  });

  it('queues offline appointment requests with Pending Sync status on AppointmentsPage', async () => {
    render(
      <MemoryRouter initialEntries={['/appointments']}>
        <AuthProvider>
          <AppProvider>
            <AppShell>
              <AppRoutes />
            </AppShell>
          </AppProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    const reasonInput = await screen.findByLabelText(/Reason for Visit/i);
    fireEvent.change(reasonInput, { target: { value: 'Follow-up BP check' } });
    fireEvent.click(screen.getByRole('button', { name: /Request Appointment/i }));

    expect(await screen.findByText(/Follow-up BP check/i)).toBeInTheDocument();
    expect(screen.getByText(/^pending_sync$/i)).toBeInTheDocument();
  });
});
