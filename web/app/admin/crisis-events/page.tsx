// ABOUTME: Admin Crisis events — every safety alert no admin has resolved yet, newest first, each with a resolve form.
// ABOUTME: Reads from the backend on each request; the conversation link opens the logged transcript.

import { EmptyState, PageHeader, TableCard, TableHeadCell } from "@/components/shared";
import { CrisisEventRow } from "@/components/admin/crisis-event-row";
import { listUnresolvedCrisisEvents } from "@/lib/api/crisis-events";
import dictionary from "@/dictionaries/en.json";

const STRINGS = dictionary.admin.pages.crisisEvents;

export default async function CrisisEventsPage() {
  const events = await listUnresolvedCrisisEvents();

  return (
    <div>
      <PageHeader title={STRINGS.title} />
      <p className="mb-6 text-sm text-mani-text-muted">{STRINGS.description}</p>

      {events.length === 0 ? (
        <EmptyState message={STRINGS.empty} />
      ) : (
        <TableCard>
          <thead>
            <tr>
              <TableHeadCell>{STRINGS.colDetected}</TableHeadCell>
              <TableHeadCell>{STRINGS.colDanger}</TableHeadCell>
              <TableHeadCell>{STRINGS.colOccurrence}</TableHeadCell>
              <TableHeadCell>{STRINGS.colNumber}</TableHeadCell>
              <TableHeadCell>{STRINGS.colRestriction}</TableHeadCell>
              <TableHeadCell>{STRINGS.colReassessed}</TableHeadCell>
              <TableHeadCell>{STRINGS.colConversation}</TableHeadCell>
              <TableHeadCell align="right">{STRINGS.colResolve}</TableHeadCell>
            </tr>
          </thead>
          <tbody>
            {events.map((event) => (
              <CrisisEventRow key={event.id} event={event} />
            ))}
          </tbody>
        </TableCard>
      )}
    </div>
  );
}
