// ABOUTME: One safety alert in the admin Crisis events table — when, the kind of danger, the number shown, the
// ABOUTME: restriction and its reassessment, the conversation link and the resolve form. Never the person's words.

import { ActionLink, Badge, TableCell } from "@/components/shared";
import type { CrisisEvent } from "@/types";
import dictionary from "@/dictionaries/en.json";
import { ResolveCrisisForm } from "./resolve-crisis-form";

const STRINGS = dictionary.admin.pages.crisisEvents;
const DANGER_KINDS: Record<string, string> = STRINGS.dangerKinds;
const OCCURRENCES: Record<string, string> = STRINGS.occurrences;

interface CrisisEventRowProps {
  event: CrisisEvent;
}

function restrictionLabel(event: CrisisEvent): string {
  if (!event.restricted) return STRINGS.restrictionNone;
  return event.restrictionActive ? STRINGS.restrictionActive : STRINGS.restrictionEnded;
}

export function CrisisEventRow({ event }: CrisisEventRowProps) {
  const kind = event.dangerKind ? (DANGER_KINDS[event.dangerKind] ?? event.dangerKind) : event.reason;
  const occurrence = event.occurrence ? (OCCURRENCES[event.occurrence] ?? event.occurrence) : STRINGS.notRecorded;

  return (
    <tr>
      <TableCell className="text-sm whitespace-nowrap text-mani-text">
        {new Date(event.detectedAt).toLocaleString()}
      </TableCell>
      <TableCell className="text-sm text-mani-text">{kind}</TableCell>
      <TableCell className="text-sm text-mani-text-muted">{occurrence}</TableCell>
      <TableCell className="text-sm text-mani-text">{event.resourceShown ?? STRINGS.notRecorded}</TableCell>
      <TableCell>
        <Badge variant={event.restrictionActive ? "danger" : "neutral"}>{restrictionLabel(event)}</Badge>
      </TableCell>
      <TableCell className="text-sm text-mani-text-muted">
        {event.reassessed ? STRINGS.reassessedYes : STRINGS.reassessedNo}
      </TableCell>
      <TableCell className="text-sm text-mani-text-muted">
        {event.threadId ? (
          <ActionLink href={`/admin/chats/${event.threadId}?purpose=safety_alert`}>{STRINGS.viewConversation}</ActionLink>
        ) : (
          STRINGS.conversationDeleted
        )}
      </TableCell>
      <TableCell className="text-right">
        <ResolveCrisisForm eventId={event.id} />
      </TableCell>
    </tr>
  );
}
