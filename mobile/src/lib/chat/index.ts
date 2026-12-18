// ABOUTME: Barrel for the chat's state and mappers between the backend's chat bodies and the UI's shapes.
// ABOUTME: Import from "@/lib/chat" rather than reaching into individual files.

export { chatReducer, hasStarted, initialChatState, type ChatAction, type ChatState, type PendingSend } from './chat-reducer';
export { FALLBACK_RESOURCES, helpLines, type HelpLines } from './help-lines';
export {
  helpLead,
  isPauseActive,
  isTestingPause,
  opensCrisisScreen,
  pauseFromError,
  pauseIn,
  pauseLength,
  type ChatPause,
  type HelpLead,
  type PauseUnit,
} from './pause';
export { openConversation } from './open-conversation';
export { openingMessages } from './opening';
export { promptAction, type PromptAction } from './prompt-action';
export { themeOpener } from './theme-opener';
export { errorText, messageFromTurn, messageFromWire, messagesFromWire, threadFromWire } from './to-ui';
