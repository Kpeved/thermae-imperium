import { SaveSnapshot } from '../types';

const SAVE_KEY = 'thermae_imperium_save_v1';

export function createDefaultSave(): SaveSnapshot {
  return {
    version: 1,
    day: 1,
    denarii: 120,
    reputation: 55,
    hemlockDoses: 2,
    skills: {
      craft: 0,
      hospitality: 0,
      subterfuge: 0,
    },
    upgrades: {
      aqueductFilter: 0,
      furnaceBellows: 0,
      oilAlcoves: 0,
      latchReinforce: 0,
      servusCount: 0,
    },
    crassusOutcome: 'pending',
    totalKills: 0,
    totalCleanKills: 0,
    totalGuestsServed: 0,
    activeContract: null,
    servusOrders: ['atrium', 'tepidarium'],
    graphicsQuality: 'high',
  };
}

export function saveGameToStorage(snapshot: SaveSnapshot): void {
  try {
    localStorage.setItem(SAVE_KEY, JSON.stringify(snapshot));
  } catch {
    // Ignore private-mode storage errors
  }
}

export function loadGameFromStorage(): SaveSnapshot | null {
  try {
    const raw = localStorage.getItem(SAVE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as Partial<SaveSnapshot>;
    if (typeof parsed.day !== 'number' || typeof parsed.denarii !== 'number') return null;
    const def = createDefaultSave();
    return {
      ...def,
      ...parsed,
      skills: { ...def.skills, ...(parsed.skills || {}) },
      upgrades: { ...def.upgrades, ...(parsed.upgrades || {}) },
    };
  } catch {
    return null;
  }
}

export function clearSavedGame(): void {
  try {
    localStorage.removeItem(SAVE_KEY);
  } catch {
    // ignore
  }
}

export function exportSaveJson(snapshot: SaveSnapshot): void {
  const blob = new Blob([JSON.stringify(snapshot, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `thermae_imperium_day_${snapshot.day}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function parseImportedSave(text: string): SaveSnapshot | null {
  try {
    const parsed = JSON.parse(text) as Partial<SaveSnapshot>;
    if (typeof parsed.day !== 'number' || typeof parsed.denarii !== 'number') return null;
    const def = createDefaultSave();
    return {
      ...def,
      ...parsed,
      skills: { ...def.skills, ...(parsed.skills || {}) },
      upgrades: { ...def.upgrades, ...(parsed.upgrades || {}) },
    };
  } catch {
    return null;
  }
}
