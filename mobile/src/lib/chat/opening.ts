// ABOUTME: A new conversation's first messages as the backend stores them: mani's greeting, the style the person tapped
// ABOUTME: (their own message, in the option's label) and that style's opener, so the chat shows what was said.

import type { ConversationStyle, Message } from '@/types/chat';
import type { OpeningOut } from '@/types/chat-api';

export function openingMessages(opening: OpeningOut, style: ConversationStyle, ids: () => string, now: string): Message[] {
  const label = opening.style_options.find((option) => option.style === style)?.label;
  const opener = opening.openers[style];
  const message = (role: Message['role'], content: string): Message => ({ id: ids(), threadId: '', role, content, createdAt: now });

  return [
    message('mani', opening.greeting),
    ...(label ? [message('user', label)] : []),
    ...(opener ? [message('mani', opener)] : []),
  ];
}
