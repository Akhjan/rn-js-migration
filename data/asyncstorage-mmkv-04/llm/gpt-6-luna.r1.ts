import { Platform } from 'react-native';

const memoryStorage = new Map<string, string>();

function getWebStorage(): Storage | null {
  try {
    if (typeof localStorage !== 'undefined' && localStorage?.getItem) {
      return localStorage;
    }
  } catch {}
  return null;
}

function getNativeStorage(): {
  getString: (key: string) => string | undefined;
  set: (key: string, value: string) => void;
  delete: (key: string) => void;
} | null {
  try {
    const { MMKV } = require('react-native-mmkv');
    const storage = new MMKV();
    if (storage?.getString) {
      return storage;
    }
  } catch {}
  return null;
}

export const safeStorage = {
  async getItem(key: string): Promise<string | null> {
    if (Platform.OS === 'web') {
      const w = getWebStorage();
      if (w) return w.getItem(key);
      return memoryStorage.get(key) ?? null;
    }
    const native = getNativeStorage();
    if (native) {
      try {
        return native.getString(key) ?? null;
      } catch {}
    }
    return memoryStorage.get(key) ?? null;
  },

  async setItem(key: string, value: string): Promise<void> {
    if (Platform.OS === 'web') {
      const w = getWebStorage();
      if (w) w.setItem(key, value);
      memoryStorage.set(key, value);
      return;
    }
    const native = getNativeStorage();
    if (native) {
      try {
        native.set(key, value);
        return;
      } catch {}
    }
    memoryStorage.set(key, value);
  },

  async removeItem(key: string): Promise<void> {
    if (Platform.OS === 'web') {
      const w = getWebStorage();
      if (w) w.removeItem(key);
      memoryStorage.delete(key);
      return;
    }
    const native = getNativeStorage();
    if (native) {
      try {
        native.delete(key);
        return;
      } catch {}
    }
    memoryStorage.delete(key);
  },
};
