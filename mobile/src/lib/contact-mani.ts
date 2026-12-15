// ABOUTME: Contact MANI: opens a pre-addressed email to MANI's inbox with Manasa's subject (2026-12-15), from the
// ABOUTME: Feedback page and the menu alike; a phone with no mail app rejects it, and the address is shown to write to.

import { Linking } from 'react-native';
import en from '@/dictionaries/en.json';

const copy = en.menuPages.feedback;

export function contactMani(): void {
  Linking.openURL(`mailto:${copy.contactAddress}?subject=${encodeURIComponent(copy.contactSubject)}`).catch(() => undefined);
}
