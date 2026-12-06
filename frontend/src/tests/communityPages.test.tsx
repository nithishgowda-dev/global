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

    const districtSelect = screen.getByLabelText(/Select district/i) as HTMLSelectElement;
    expect(districtSelect.options.length).toBe(32); // All Districts + 31 Karnataka districts
    fireEvent.change(districtSelect, { target: { value: 'Mysuru' } });
    expect(await screen.findByText(/Mysuru District Government Hospital/i)).toBeInTheDocument();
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

    // Supports reading and speaking schemes across all 6 languages
    const speakMock = vi.fn();
    Object.defineProperty(window, 'speechSynthesis', {
      configurable: true,
      value: {
        cancel: vi.fn(),
        speak: speakMock,
        getVoices: () => [{ lang: 'kn-IN' }, { lang: 'hi-IN' }],
        onvoiceschanged: null,
      },
    });
    class FakeUtterance {
      text: string;
      lang = 'en-IN';
      voice: unknown = null;
      constructor(t: string) {
        this.text = t;
      }
    }
    vi.stubGlobal('SpeechSynthesisUtterance', FakeUtterance);

    const langSelect = screen.getByLabelText(/Schemes Language|योजना भाषा|ಯೋಜನೆ ಭಾಷೆ|திட்ட மொழி|పథకం భాష|പദ്ധതി ഭാഷ/i);
    fireEvent.change(langSelect, { target: { value: 'kn-IN' } });
    expect(await screen.findByText(/ಸರ್ಕಾರಿ ಆರೋಗ್ಯ ಯೋಜನೆಗಳು/)).toBeInTheDocument();
    expect(screen.getByText(/ಆಯುಷ್ಮಾನ್ ಭಾರತ್ - ಪಿಎಂ-ಜಯ್/)).toBeInTheDocument();

    fireEvent.click(screen.getAllByRole('button', { name: /ಕೇಳಿ:/ })[0]);
    expect(speakMock).toHaveBeenCalled();
    expect(speakMock.mock.calls[0][0].lang).toBe('kn-IN');

    fireEvent.click(screen.getAllByRole('button', { name: /ಎಲ್ಲಾ 6 ಭಾಷೆಗಳು/ })[0]);
    expect(await screen.findByText(/आयुष्मान भारत - प्रधानमंत्री जन आरोग्य योजना/)).toBeInTheDocument();
    expect(screen.getByText(/ஆயுஷ்மான் பாரத் - பிஎம்-ஜெய்/)).toBeInTheDocument();
    expect(screen.getByText(/ఆయుష్మాన్ భారత్ - పిఎం-జయ్/)).toBeInTheDocument();
    expect(screen.getByText(/ആയുഷ്മാൻ ഭാരത് - പി.എം-ജയ്/)).toBeInTheDocument();
  });
});
