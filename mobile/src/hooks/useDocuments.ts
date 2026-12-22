// ABOUTME: The legal documents in force, from GET /v1/documents: each one's version and public address.
// ABOUTME: Empty until they load, when they cannot be read, and while none is published.

import { getDocuments } from '@/lib/api/documents';
import type { LegalDocument } from '@/types/api';
import { useLoad } from './useLoad';

export function useDocuments(): LegalDocument[] {
  return useLoad('documents', getDocuments).data ?? [];
}
