// ABOUTME: The backend chat routes' bodies, snake_case as sent, named from the types generated from the backend's
// ABOUTME: OpenAPI schema (backend.d.ts, `npm run types:api`); lib/chat maps them to the UI's shapes.

import type { components } from './backend';

type Schemas = components['schemas'];

export type PromptOut = Schemas['SmartPrompt'];
export type ThreadOut = Schemas['ThreadOut'];
export type ThreadListOut = Schemas['ThreadListOut'];
export type MessageOut = Schemas['MessageOut'];
export type MessageListOut = Schemas['MessageListOut'];
export type SendMessageIn = Schemas['SendMessageIn'];
export type ThreadStartIn = Schemas['ThreadStartIn'];
export type TurnOut = Schemas['TurnOut'];
export type ThreadStartedOut = Schemas['ThreadStartedOut'];
export type StyleOption = Schemas['StyleOption'];
export type OpeningOut = Schemas['OpeningOut'];
export type CrisisResource = Schemas['Resource'];
