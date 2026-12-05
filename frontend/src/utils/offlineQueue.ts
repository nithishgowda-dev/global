export interface QueuedSyncItem {
  id: string;
  kind: 'measurement' | 'appointment';
  patientId: string;
  payload: Record<string, unknown>;
  createdAt: string;
}

const DB_NAME = 'gramhealth-sync-db';
const STORE_NAME = 'pending_sync';

function hasIndexedDb(): boolean {
  return typeof indexedDB !== 'undefined';
}

function openSyncDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, 1);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { keyPath: 'id' });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

let memoryFallbackQueue: QueuedSyncItem[] = [];

export async function enqueueOfflineItem(item: QueuedSyncItem): Promise<void> {
  if (!hasIndexedDb()) {
    memoryFallbackQueue = [...memoryFallbackQueue.filter((q) => q.id !== item.id), item];
    return;
  }
  const db = await openSyncDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    tx.objectStore(STORE_NAME).put(item);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
  db.close();
}

export async function listOfflineItems(kind?: QueuedSyncItem['kind']): Promise<QueuedSyncItem[]> {
  if (!hasIndexedDb()) {
    return kind ? memoryFallbackQueue.filter((i) => i.kind === kind) : [...memoryFallbackQueue];
  }
  const db = await openSyncDb();
  const rows = await new Promise<QueuedSyncItem[]>((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readonly');
    const req = tx.objectStore(STORE_NAME).getAll();
    req.onsuccess = () => resolve((req.result as QueuedSyncItem[]) || []);
    req.onerror = () => reject(req.error);
  });
  db.close();
  return kind ? rows.filter((r) => r.kind === kind) : rows;
}

export async function removeOfflineItems(ids: string[]): Promise<void> {
  if (!ids.length) return;
  if (!hasIndexedDb()) {
    memoryFallbackQueue = memoryFallbackQueue.filter((i) => !ids.includes(i.id));
    return;
  }
  const db = await openSyncDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    const store = tx.objectStore(STORE_NAME);
    for (const id of ids) store.delete(id);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
  db.close();
}

export async function clearOfflineQueue(): Promise<void> {
  memoryFallbackQueue = [];
  if (!hasIndexedDb()) return;
  const db = await openSyncDb();
  await new Promise<void>((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    tx.objectStore(STORE_NAME).clear();
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
  db.close();
}
