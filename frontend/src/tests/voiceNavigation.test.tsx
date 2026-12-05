import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import i18n from '../i18n';
import { parseVoiceCommand } from '../utils/voiceCommands';
import { AuthProvider } from '../context/AuthContext';
import { AppProvider } from '../context/AppContext';
import { AppShell } from '../components/layout/AppShell';
import { AppRoutes } from '../App';

describe('Phase 6 Voice Navigation & Capability Fallbacks', () => {
  beforeEach(async () => {
    await i18n.changeLanguage('en-IN');
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'offline' }),
      })
    );
  });

  it('parses multilingual voice commands across all 6 languages', () => {
    expect(parseVoiceCommand('go to reports')).toMatchObject({ type: 'navigate', route: '/reports' });
    expect(parseVoiceCommand('find hospital')).toMatchObject({ type: 'navigate', route: '/facilities' });
    expect(parseVoiceCommand('अस्पताल खोजें')).toMatchObject({ type: 'navigate', route: '/facilities' });
    expect(parseVoiceCommand('ವರದಿ ತೆರೆಯಿರಿ')).toMatchObject({ type: 'navigate', route: '/reports' });
    expect(parseVoiceCommand('அவசரம் திற')).toMatchObject({ type: 'navigate', route: '/emergency' });
    expect(parseVoiceCommand('ఆసుపత్రి వెతకండి')).toMatchObject({ type: 'navigate', route: '/facilities' });
    expect(parseVoiceCommand('റിപ്പോർട്ട് തുറക്കുക')).toMatchObject({ type: 'navigate', route: '/reports' });
    expect(parseVoiceCommand('switch to hindi')).toMatchObject({ type: 'language', lang: 'hi-IN' });
  });

  it('detects missing Web Speech API and shows typed fallback banner on VoiceAssistantPage', async () => {
    render(
      <MemoryRouter initialEntries={['/voice']}>
        <AuthProvider>
          <AppProvider>
            <AppShell>
              <AppRoutes />
            </AppShell>
          </AppProvider>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText(/Mic Unavailable \(Typed Fallback\)/i)).toBeInTheDocument();
    const input = screen.getByLabelText(/Typed voice command fallback/i);
    fireEvent.change(input, { target: { value: 'go to reports' } });
    fireEvent.click(screen.getByRole('button', { name: /Run Command/i }));

    expect(await screen.findByText(/Step 1: Review & Edit Extracted Values/i)).toBeInTheDocument();
  });
});
