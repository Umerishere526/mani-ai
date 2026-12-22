// ABOUTME: The legal documents in force (Terms & Conditions, Privacy Policy), readable before an account exists,
// ABOUTME: and the record of the versions a signed-in person accepted.

import type { DocumentAcceptance, LegalDocument } from '@/types/api';
import { api } from './index';

export function getDocuments(): Promise<LegalDocument[]> {
  return api.request<LegalDocument[]>('GET', '/v1/documents');
}

export function acceptDocuments(documents: DocumentAcceptance[]): Promise<void> {
  return api.request<void>('POST', '/v1/account/acceptances', { body: { documents } });
}
