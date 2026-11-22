import { MMKV } from 'react-native-mmkv';

const storageInstance = new MMKV();

const KEYS = {
  TOKEN: '@rc_token',
  USER: '@rc_user',
  REMEMBER_ME: '@rc_remember',
} as const;

export const storage = {
  async getToken(): Promise<string | null> {
    return storageInstance.getString(KEYS.TOKEN) ?? null;
  },

  async setToken(token: string): Promise<void> {
    storageInstance.set(KEYS.TOKEN, token);
  },

  async removeToken(): Promise<void> {
    storageInstance.delete(KEYS.TOKEN);
  },

  async getUser(): Promise<any | null> {
    const data = storageInstance.getString(KEYS.USER);
    return data ? JSON.parse(data) : null;
  },

  async setUser(user: any): Promise<void> {
    storageInstance.set(KEYS.USER, JSON.stringify(user));
  },

  async clear(): Promise<void> {
    storageInstance.delete(KEYS.TOKEN);
    storageInstance.delete(KEYS.USER);
    storageInstance.delete(KEYS.REMEMBER_ME);
  },
};
