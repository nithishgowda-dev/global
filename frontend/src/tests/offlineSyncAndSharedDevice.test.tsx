import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import {
  clearOfflineQueue,
  enqueueOfflineItem,
  listOfflineItems,
} from '../utils/offlineQueue';
import { AppProvider, useApp } from '../context/AppContext';

function SharedDeviceHarness() {
  const { sharedDeviceMode, setSharedDeviceMode, clearLocalSession } = useApp();
  return (
    <div>
      <span data-testid="shared-flag">{sharedDeviceMode ? 'on' : 'off'}</span>
      <button type="button" onClick={() => setSharedDeviceMode(true)}>
        Enable Shared Mode
      </button>
      <button type="button" onClick={() => clearLocalSession()}>
        Clear Local Session
      </button>
    </div>
  );
}

describe('Phase 10 Offline IndexedDB Queue & Shared-Device Privacy', () => {
  beforeEach(async () => {
    await clearOfflineQueue();
    localStorage.clear();
    sessionStorage.clear();
  });

  it('queues idempotent measurements in IndexedDB without touching localStorage and wipes on Shared-Device toggle / Clear', async () => {
    await enqueueOfflineItem({
      id: '11111111-1111-1111-1111-111111111111',
      kind: 'measurement',
      patientId: 'pat-1',
      payload: {
        measurement_type: 'blood_pressure',
        systolic_mmhg: 142,
        diastolic_mmhg: 90,
        client_idempotency_key: '11111111-1111-1111-1111-111111111111',
      },
      createdAt: '2026-12-05T12:00:00Z',
    });

    // Zero PHI stored in localStorage
    expect(localStorage.length).toBe(0);
    const queued = await listOfflineItems('measurement');
    expect(queued).toHaveLength(1);
    expect(queued[0].payload.client_idempotency_key).toBe('11111111-1111-1111-1111-111111111111');

    render(
      <MemoryRouter>
        <AppProvider>
          <SharedDeviceHarness />
        </AppProvider>
      </MemoryRouter>
    );

    // Enabling Shared-Device Mode clears offline queue immediately
    fireEvent.click(screen.getByRole('button', { name: /Enable Shared Mode/i }));
    expect(screen.getByTestId('shared-flag')).toHaveTextContent('on');
    expect(await listOfflineItems()).toHaveLength(0);

    // Log out & clear clears sessionStorage and offline queue
    sessionStorage.setItem('temp_ui', '1');
    fireEvent.click(screen.getByRole('button', { name: /Clear Local Session/i }));
    expect(sessionStorage.length).toBe(0);
    expect(await listOfflineItems()).toHaveLength(0);
  });
});
