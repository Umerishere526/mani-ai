// ABOUTME: Admin page showing one chat thread's header info and full transcript.
// ABOUTME: Reads the transcript from the backend for the purpose in the address; without one that holds, asks for a support note.

import { notFound } from "next/navigation";
import { BackLink, Badge } from "@/components/shared";
import { ChatTranscript } from "@/components/admin/chat-transcript";
import { SupportAccessForm } from "@/components/admin/support-access-form";
import { getTranscript } from "@/lib/api/threads";
import type { ReadPurpose } from "@/types";
import dictionary from "@/dictionaries/en.json";

const STRINGS = dictionary.admin.pages.chats;

const PURPOSES: readonly ReadPurpose[] = ["test_review", "safety_alert", "support_request"];

export default async function ChatDetailPage({ params, searchParams }: PageProps<"/admin/chats/[id]">) {
  const { id } = await params;
  const { purpose, note } = await searchParams;
  const asked = PURPOSES.find((known) => known === purpose);
  const transcript = asked ? await getTranscript(id, asked, typeof note === "string" ? note : undefined) : "refused";

  if (!transcript) {
    notFound();
  }
  if (transcript === "refused") {
    return (
      <div>
        <BackLink href="/admin/chats">{STRINGS.backToChats}</BackLink>
        <SupportAccessForm threadId={id} refused={asked !== undefined} />
      </div>
    );
  }
  const { thread, messages } = transcript;

  return (
    <div>
      <BackLink href="/admin/chats">{STRINGS.backToChats}</BackLink>

      <div className="rounded-mani-lg bg-mani-bg-card p-8 shadow-mani-card">
        <div className="mb-8 flex items-start justify-between">
          <div>
            <h1 className="text-[1.75rem] font-semibold tracking-tight text-mani-text">
              {thread.title ?? STRINGS.untitled}
            </h1>
            <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1">
              <p className="text-sm text-mani-text-muted">
                {STRINGS.userPrefix}
                {thread.userNickname ?? STRINGS.anonymous} ({thread.userEmail ?? thread.userId})
              </p>
              <span className="text-mani-border">|</span>
              <p className="text-sm text-mani-text-muted">
                {thread.messageCount}
                {STRINGS.messageCountSuffix}
              </p>
              <span className="text-mani-border">|</span>
              <p className="text-sm text-mani-text-muted">
                {STRINGS.startedPrefix}
                {new Date(thread.createdAt).toLocaleDateString()}
              </p>
            </div>
          </div>
          {thread.crisisDetected && <Badge variant="danger">{STRINGS.crisisDetected}</Badge>}
        </div>

        <div className="border-t border-mani-border">
          <ChatTranscript messages={messages} />
        </div>
      </div>
    </div>
  );
}
