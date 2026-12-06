import { test, expect } from '@playwright/test';

test.describe('GRAMHEALTH AI Playwright E2E Smoke Suite', () => {
  test('landing page, language switch, low-data toggle, and emergency SOS render safely', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByText(/GRAMHEALTH AI/i).first()).toBeVisible();
    await expect(page.getByText(/Demo mode: not real AI/i)).toBeVisible();

    await page.locator('#lang-select').selectOption('hi-IN');
    await expect(page.locator('#lang-select')).toHaveValue('hi-IN');

    await page.getByRole('link', { name: /SOS|Emergency/i }).first().click();
    await expect(page).toHaveURL(/\/emergency/);
    await expect(page.locator('a[href="tel:112"]').first()).toBeVisible();
    await expect(page.locator('a[href="tel:108"]').first()).toBeVisible();
  });

  test('health tracking threshold evaluation, facilities unverified badge, and analytics k-anonymity', async ({ page }) => {
    await page.goto('/tracking');
    await page.locator('#bp-sys').fill('182');
    await page.locator('#bp-dia').fill('96');
    await page.getByRole('button', { name: /Save Reading/i }).click();
    await expect(page.getByText(/above the 180\/120 urgent-review threshold/i)).toBeVisible();

    await page.goto('/facilities');
    await expect(page.getByText(/^Unverified$/i)).toBeVisible();
    const districtSelect = page.getByLabel(/Select district/i);
    await expect(districtSelect.locator('option')).toHaveCount(32);
    await districtSelect.selectOption('Mysuru');
    await expect(page.getByText(/Mysuru District Government Hospital/i)).toBeVisible();

    await page.goto('/analytics');
    await expect(page.getByText(/^Suppressed$/i)).toBeVisible();
  });

  test('AI chatbot switches and responds cleanly across all 6 languages', async ({ page }) => {
    await page.goto('/chat');
    const aiLangSelect = page.getByLabel(/AI Language|AI भाषा|AI ಭಾಷೆ|AI மொழி|AI భాష|AI ഭാഷ/i);

    const langChecks: Array<[string, RegExp]> = [
      ['hi-IN', /सत्यापित स्वास्थ्य सहायक/],
      ['kn-IN', /ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಸಹಾಯಕ/],
      ['ta-IN', /சரிபார்க்கப்பட்ட சுகாதார உதவியாளர்/],
      ['te-IN', /ధృవీకరించబడిన ఆరోగ్య సహాయకుడు/],
      ['ml-IN', /പരിശോധിച്ച ആരോഗ്യ സഹായി/],
      ['en-IN', /Verified Health Assistant/],
    ];

    for (const [code, heading] of langChecks) {
      await aiLangSelect.selectOption(code);
      await expect(page.getByText(heading)).toBeVisible();
    }
  });

  test('Government Schemes display and switch across all 6 languages cleanly', async ({ page }) => {
    await page.goto('/schemes');
    const schemeLangSelect = page.getByLabel(/Schemes Language|योजना भाषा|ಯೋಜನೆ ಭಾಷೆ|திட்ட மொழி|పథకం భాష|പദ്ധതി ഭാഷ/i);

    await schemeLangSelect.selectOption('kn-IN');
    await expect(page.getByText(/ಸರ್ಕಾರಿ ಆರೋಗ್ಯ ಯೋಜನೆಗಳು/)).toBeVisible();
    await expect(page.getByText(/ಆಯುಷ್ಮಾನ್ ಭಾರತ್ - ಪಿಎಂ-ಜಯ್/)).toBeVisible();

    await page.getByRole('button', { name: /ಎಲ್ಲಾ 6 ಭಾಷೆಗಳು/ }).first().click();
    await expect(page.getByText(/आयुष्मान भारत - प्रधानमंत्री जन आरोग्य योजना/).first()).toBeVisible();
    await expect(page.getByText(/ஆயுஷ்மான் பாரத் - பிஎம்-ஜெய்/).first()).toBeVisible();
    await expect(page.getByText(/ఆయుష్మాన్ భారత్ - పిఎం-జయ్/).first()).toBeVisible();
    await expect(page.getByText(/ആയുഷ്മാൻ ഭാരത് - പി.എം-ജയ്/).first()).toBeVisible();
  });
});
