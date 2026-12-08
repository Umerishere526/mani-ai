// ABOUTME: One line of help on the Get Help screen: its kind in small capitals, its name in the heading serif, and
// ABOUTME: Call and (where it has one) Text capsules at the right, each opening the phone or messages.

import { View } from 'react-native';
import { Text } from '@/components/shared';
import { fillTemplate } from '@/lib/utils';
import en from '@/dictionaries/en.json';
import { CrisisHelpLink } from './crisis-help-link';

export interface HelpResourceRowProps {
  label: string;
  name: string;
  phone: string;
  sms?: string | null;
  /** The word the line asks to be texted, e.g. START, put in the message ready to send. */
  smsBody?: string | null;
}

function smsUrl(number: string, body?: string | null): string {
  return body ? `sms:${number}?body=${encodeURIComponent(body)}` : `sms:${number}`;
}

export function HelpResourceRow({ label, name, phone, sms, smsBody }: HelpResourceRowProps) {
  const { getHelp } = en;
  return (
    <View className="flex-row items-center border-b border-pearl/10 py-3.5">
      <View className="flex-1 pr-3">
        <Text className="font-body text-[10px] uppercase tracking-[1.5px] text-sage">{label}</Text>
        <Text className="mt-0.5 font-serif text-[16px] leading-[22px] text-pearl">{name}</Text>
      </View>
      <View className="items-stretch gap-2">
        <CrisisHelpLink compact label={getHelp.call} url={`tel:${phone}`} accessibilityLabel={fillTemplate(getHelp.callLabel, { name })} />
        {sms ? (
          <CrisisHelpLink compact label={getHelp.text} url={smsUrl(sms, smsBody)} accessibilityLabel={fillTemplate(getHelp.textLabel, { name })} />
        ) : null}
      </View>
    </View>
  );
}
