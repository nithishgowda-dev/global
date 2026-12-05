import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import i18n from '../i18n';
import { AppProvider } from '../context/AppContext';
import { AuthProvider } from '../context/AuthContext';
import { AppShell } from '../components/layout/AppShell';
import { AppRoutes } from '../App';

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <AppProvider>
          <AppShell>
            <AppRoutes />
          </AppShell>
        </AppProvider>
      </AuthProvider>
    </MemoryRouter>
  );
}

describe('GRAMHEALTH AI Phase 1 & 2 UI Shell, Auth & Safety Checks', () => {
  beforeEach(async () => {
    await i18n.changeLanguage('en-IN');
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        json: async () => ({ detail: 'Not logged in' }),
      })
    );
  });

  it('renders landing page with demo badge and switches language to Hindi', async () => {
    renderAt('/');
    expect(await screen.findByText(/Demo mode: not real AI/i)).toBeInTheDocument();
    expect(await screen.findByText(/Trusted Health Guidance/i)).toBeInTheDocument();

    const langSelect = screen.getByLabelText(/Language/i);
    fireEvent.change(langSelect, { target: { value: 'hi-IN' } });
    expect(await screen.findByText(/विश्वसनीय स्वास्थ्य मार्गदर्शन/)).toBeInTheDocument();
  });

  it('triggers red-flag warning in chatbot before AI and refuses unverified topics', async () => {
    renderAt('/chat');
    const input = await screen.findByPlaceholderText(/Ask a question/i);
    fireEvent.change(input, { target: { value: 'I have severe chest pain' } });
    fireEvent.submit(input.closest('form')!);
    expect(await screen.findByText(/RED FLAG DETECTED/i)).toBeInTheDocument();

    fireEvent.change(input, { target: { value: 'random unverified topic xyz' } });
    fireEvent.submit(input.closest('form')!);
    expect(
      await screen.findByText(/I don't have verified information on this, please ask a doctor or health worker/i)
    ).toBeInTheDocument();
  });

  it('displays emergency numbers and non-dispatch notice', async () => {
    renderAt('/emergency');
    expect(await screen.findByText(/This app cannot dispatch help/i)).toBeInTheDocument();
    expect(screen.getByText(/Call 112/i)).toBeInTheDocument();
    expect(screen.getByText(/Call 108/i)).toBeInTheDocument();
    expect(screen.getByText(/Call 102/i)).toBeInTheDocument();
  });

  it('requires user confirmation before showing report explanation', async () => {
    renderAt('/reports');
    expect(await screen.findByText(/Step 1: Review & Edit Extracted Values/i)).toBeInTheDocument();
    expect(screen.queryByText(/5 Suggested Questions for Your Doctor/i)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Confirm Values/i }));
    await waitFor(() => {
      expect(screen.getByText(/5 Suggested Questions for Your Doctor/i)).toBeInTheDocument();
    });
  });

  it('shows k-anonymity suppression on analytics page', async () => {
    renderAt('/analytics');
    expect(await screen.findByText(/Suppressed under k-anonymity rule/i)).toBeInTheDocument();
  });

  it('denies patient role access to admin dashboard when authenticated', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({
          id: 'u1',
          role: 'patient',
          full_name: 'Lakshmi',
          preferred_language: 'en-IN',
          is_verified: true,
          is_active: true,
          totp_enabled: false,
          shared_device_mode: false,
          patient_profile_id: 'p1',
        }),
      })
    );
    renderAt('/dashboard/admin');
    expect(await screen.findByText(/Access Denied \(403\)/i)).toBeInTheDocument();
  });

  it('renders Register and Login pages with PIN/password fields and no OTP boxes', async () => {
    renderAt('/register');
    expect(await screen.findByLabelText(/Create PIN or Password/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Send OTP/i })).not.toBeInTheDocument();
    expect(screen.queryByLabelText(/Enter 6-Digit OTP/i)).not.toBeInTheDocument();

    renderAt('/login');
    expect(await screen.findByLabelText(/PIN or Password/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Send OTP/i })).not.toBeInTheDocument();
  });

  it('supports all 6 Indian languages in ChatbotPage AI module', async () => {
    renderAt('/chat');
    const aiLangSelect = await screen.findByLabelText(/AI Language|AI भाषा|AI ಭಾಷೆ|AI மொழி|AI భాష|AI ഭാഷ/i);

    const cases: Array<{
      code: string;
      heading: RegExp;
      bpPrompt: string;
      bpReply: RegExp;
      redFlagPrompt: string;
      redFlagReply: RegExp;
      refusalReply: RegExp;
    }> = [
      {
        code: 'hi-IN',
        heading: /सत्यापित स्वास्थ्य सहायक/,
        bpPrompt: 'बीपी कैसे कम करें',
        bpReply: /डेमो मोड.*नमक/,
        redFlagPrompt: 'मुझे सीने में दर्द है',
        redFlagReply: /खतरे का संकेत मिला/,
        refusalReply: /मेरे पास इस विषय पर सत्यापित जानकारी नहीं है/,
      },
      {
        code: 'kn-IN',
        heading: /ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಸಹಾಯಕ/,
        bpPrompt: 'ರಕ್ತದೊತ್ತಡ ಕಡಿಮೆ ಮಾಡುವುದು ಹೇಗೆ',
        bpReply: /ಡೆಮೊ ಮೋಡ್.*ಉಪ್ಪು/,
        redFlagPrompt: 'ನನಗೆ ಎದೆ ನೋವು ಇದೆ',
        redFlagReply: /ತುರ್ತು ಅಪಾಯದ ಸೂಚನೆ/,
        refusalReply: /ನನ್ನ ಬಳಿ ಈ ವಿಷಯದ ಬಗ್ಗೆ ಪರಿಶೀಲಿಸಿದ ಮಾಹಿತಿ ಇಲ್ಲ/,
      },
      {
        code: 'ta-IN',
        heading: /சரிபார்க்கப்பட்ட சுகாதார உதவியாளர்/,
        bpPrompt: 'இரத்த அழுத்தம் குறைப்பது எப்படி',
        bpReply: /டெமோ நிலை.*உப்பு/,
        redFlagPrompt: 'எனக்கு நெஞ்சு வலி',
        redFlagReply: /AI அழைக்கப்படவில்லை/,
        refusalReply: /இதைப் பற்றி சரிபார்க்கப்பட்ட தகவல் என்னிடம் இல்லை/,
      },
      {
        code: 'te-IN',
        heading: /ధృవీకరించబడిన ఆరోగ్య సహాయకుడు/,
        bpPrompt: 'రక్తపోటు తగ్గించడం ఎలా',
        bpReply: /డెమో మోడ్.*ఉప్పు/,
        redFlagPrompt: 'నాకు ఛాతీ నొప్పి ఉంది',
        redFlagReply: /ప్రమాద హెచ్చరిక గుర్తించబడింది/,
        refusalReply: /దీనిపై నా వద్ద ధృవీకరించబడిన సమాచారం లేదు/,
      },
      {
        code: 'ml-IN',
        heading: /പരിശോധിച്ച ആരോഗ്യ സഹായി/,
        bpPrompt: 'രക്തസമ്മർദ്ദം എങ്ങനെ കുറയ്ക്കാം',
        bpReply: /ഡെമോ മോഡ്.*ഉപ്പ്/,
        redFlagPrompt: 'എനിക്ക് നെഞ്ചുവേദന ഉണ്ട്',
        redFlagReply: /അടിയന്തര അപകട സൂചന/,
        refusalReply: /ഇതിനെക്കുറിച്ച് എന്റെ പക്കൽ പരിശോധിച്ച വിവരങ്ങളില്ല/,
      },
      {
        code: 'en-IN',
        heading: /Verified Health Assistant/,
        bpPrompt: 'how to reduce blood pressure',
        bpReply: /Demo mode.*salt/i,
        redFlagPrompt: 'chest pain',
        redFlagReply: /RED FLAG DETECTED/,
        refusalReply: /I don't have verified information on this/,
      },
    ];

    for (const tc of cases) {
      fireEvent.change(aiLangSelect, { target: { value: tc.code } });
      expect(await screen.findByText(tc.heading)).toBeInTheDocument();

      const inputBox = screen.getByRole('textbox');
      fireEvent.change(inputBox, { target: { value: tc.bpPrompt } });
      fireEvent.submit(inputBox.closest('form')!);
      expect((await screen.findAllByText(tc.bpReply)).length).toBeGreaterThanOrEqual(1);

      fireEvent.change(inputBox, { target: { value: tc.redFlagPrompt } });
      fireEvent.submit(inputBox.closest('form')!);
      expect((await screen.findAllByText(tc.redFlagReply)).length).toBeGreaterThanOrEqual(1);

      fireEvent.change(inputBox, { target: { value: `unknown topic xyz ${tc.code}` } });
      fireEvent.submit(inputBox.closest('form')!);
      expect((await screen.findAllByText(tc.refusalReply)).length).toBeGreaterThanOrEqual(1);
    }

    // Re-switching language immediately re-renders existing answers + toggling "All 6 Languages" displays every language
    fireEvent.change(aiLangSelect, { target: { value: 'en-IN' } });
    fireEvent.change(screen.getByRole('textbox'), { target: { value: 'i have fever' } });
    fireEvent.submit(screen.getByRole('textbox').closest('form')!);
    expect(await screen.findByText(/Empty stagnant water weekly/i)).toBeInTheDocument();

    fireEvent.change(aiLangSelect, { target: { value: 'kn-IN' } });
    expect(await screen.findByText(/ವಾರಕ್ಕೊಮ್ಮೆ ನಿಂತಿರುವ ನೀರನ್ನು ಖಾಲಿ ಮಾಡಿ/)).toBeInTheDocument();

    fireEvent.click(screen.getAllByRole('button', { name: /ಎಲ್ಲಾ 6 ಭಾಷೆಗಳು/ })[0]);
    expect((await screen.findAllByText(/मच्छरदानी का उपयोग करें/)).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/கொசுவலை பயன்படுத்தவும்/).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/దోమతెరలు వాడండి/).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/കൊതുകുവല ഉപയോഗിക്കുക/).length).toBeGreaterThanOrEqual(1);

    // Clicking a 1-tap localized quick question chip works directly and auto-detects typed regional script
    fireEvent.click(screen.getByRole('button', { name: /ಅತಿಸಾರಕ್ಕೆ ORS ತಯಾರಿಸುವುದು ಹೇಗೆ\?/ }));
    expect((await screen.findAllByText(/WHO-ORS ಪ್ಯಾಕೆಟ್/)).length).toBeGreaterThanOrEqual(1);

    fireEvent.change(screen.getByRole('textbox'), { target: { value: 'मुझे बुखार है' } });
    fireEvent.submit(screen.getByRole('textbox').closest('form')!);
    expect((await screen.findAllByText(/मच्छरदानी का उपयोग करें/)).length).toBeGreaterThanOrEqual(1);
  });
});
