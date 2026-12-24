// ABOUTME: Backend request and response bodies the app sends and reads, named from the types generated from the
// ABOUTME: backend's OpenAPI schema (backend.d.ts, `npm run types:api`).

import type { components } from './backend';

type Schemas = components['schemas'];

export type ProfileOut = Schemas['ProfileOut'];

/** A legal document in force: the version a person accepts and the public address it is read at. */
export type LegalDocument = Schemas['DocumentOut'];

/** The version of a document a person accepted. */
export type DocumentAcceptance = Schemas['AcceptanceIn'];

// Partial by design: a field left out keeps its stored value.
export type ProfileIn = Schemas['ProfileIn'];

export type ExerciseOut = Schemas['ExerciseOut'];

export type TopicOut = Schemas['TopicOut'];
