// ABOUTME: The device's own protected store (the iOS Keychain, the Android Keystore) as the key-value storage the
// ABOUTME: session is kept in: encrypted on the device, and never copied to a backup or to another device.

import * as SecureStore from 'expo-secure-store';
import type { KeyValueStorage } from './session-manager';

// Readable once the phone has been unlocked since it started, so a request made while it is locked can still renew
// the token, and bound to this device, so no backup carries it.
const OPTIONS = { keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY };

export const secureStorage: KeyValueStorage = {
  getItem: (key) => SecureStore.getItemAsync(key, OPTIONS),
  setItem: (key, value) => SecureStore.setItemAsync(key, value, OPTIONS),
  removeItem: (key) => SecureStore.deleteItemAsync(key, OPTIONS),
};
