// ABOUTME: The standing disclosure that MANI™ is an AI companion and not a therapist, its ™ small and raised, shown
// ABOUTME: wherever the person chooses how MANI talks to them and in Settings.

import { cn } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import { TrademarkText } from './trademark-text';

const TEXT_SIZE = 12;
const LINE_HEIGHT = 18;
// A small ™ after mani (Manasa, 2026-12-16).
const MARK_SIZE = 8;

export interface AiDisclosureProps {
  className?: string;
}

export function AiDisclosure({ className }: AiDisclosureProps) {
  return (
    <TrademarkText
      text={en.disclosure.aiCompanion}
      textSize={TEXT_SIZE}
      lineHeight={LINE_HEIGHT}
      markSize={MARK_SIZE}
      markClassName="font-body text-sage"
      className={cn('text-center font-body text-[12px] leading-[18px] text-sage', className)}
    />
  );
}
