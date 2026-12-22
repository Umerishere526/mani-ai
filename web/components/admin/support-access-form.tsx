// ABOUTME: Asks an admin how the person authorized a support review before a private conversation is opened.
// ABOUTME: A plain GET form: the note travels to the page, and from there to the backend, which records it.

import dictionary from "@/dictionaries/en.json";
import { FORM_ERROR_CLASSES, FORM_INPUT_CLASSES, FORM_LABEL_CLASSES } from "./form-field-classes";

const STRINGS = dictionary.admin.pages.chats;
const MAX_NOTE = 300;

interface SupportAccessFormProps {
  threadId: string;
  refused?: boolean;
}

export function SupportAccessForm({ threadId, refused = false }: SupportAccessFormProps) {
  return (
    <form method="get" action={`/admin/chats/${threadId}`} className="rounded-mani-lg bg-mani-bg-card p-8 shadow-mani-card">
      <h1 className="text-[1.75rem] font-semibold tracking-tight text-mani-text">{STRINGS.supportTitle}</h1>
      {refused && (
        <p role="alert" className={FORM_ERROR_CLASSES}>
          {STRINGS.refused}
        </p>
      )}
      <p className="mt-4 max-w-2xl text-sm text-mani-text-muted">{STRINGS.supportBody}</p>
      <input type="hidden" name="purpose" value="support_request" />
      <label htmlFor="note" className={`mt-6 ${FORM_LABEL_CLASSES}`}>
        {STRINGS.supportNoteLabel}
      </label>
      <input
        id="note"
        name="note"
        required
        maxLength={MAX_NOTE}
        type="text"
        className={`max-w-2xl ${FORM_INPUT_CLASSES}`}
      />
      <button
        type="submit"
        className="mt-6 block rounded-mani-md bg-mani-accent px-3 py-1.5 text-sm font-medium text-white transition-colors duration-200 hover:bg-mani-accent-hover"
      >
        {STRINGS.supportSubmit}
      </button>
    </form>
  );
}
