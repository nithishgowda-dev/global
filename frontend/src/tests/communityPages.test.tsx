import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import i18n from '../i18n';
import { AuthProvider } from '../context/AuthContext';
import { AppProvider } from '../context/AppContext';
import { AppShell } from '../components/layout/AppShell';
import { AppRoutes } from '../App';

describe('Phase 8 Facilities, Camps & Government Schemes', () => {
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

  it('shows Verified and Unverified facility badges and OpenStreetMap direction links', async () => {
    render(
      <MemoryRouter initialEntries={['/facilities']}>
        <AuthProvider>
          <AppProvider>
            <AppShell>
              <AppRoutes />
            </AppShell>
          </AppProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText(/Nearby Healthcare Facilities/i)).toBeInTheDocument();
    expect(screen.getByText(/^Unverified$/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Verified \(2026-11-15\)/i).length).toBeGreaterThanOrEqual(1);
    const links = screen.getAllByRole('link', { name: /Directions/i });
    expect(links[0]).toHaveAttribute('href', expect.stringContaining('openstreetmap.org'));
  });

  it('supports camp registration button transition and renders verified scheme portal links', async () => {
    render(
      <MemoryRouter initialEntries={['/camps']}>
        <AuthProvider>
          <AppProvider>
            <AppShell>
              <AppRoutes />
            </AppShell>
          </AppProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    const regButtons = await screen.findAllByRole('button', { name: /Register for Camp/i });
    fireEvent.click(regButtons[0]);
    expect(await screen.findByRole('button', { name: /^Registered$/i })).toBeInTheDocument();

    render(
      <MemoryRouter initialEntries={['/schemes']}>
        <AuthProvider>
          <AppProvider>
            <AppShell>
              <AppRoutes />
            </AppShell>
          </AppProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText(/Government Healthcare Schemes/i)).toBeInTheDocument();
    expect(screen.getAllByRole('link', { name: /Official Scheme Portal/i }).length).toBeGreaterThanOrEqual(1);
  });
});
