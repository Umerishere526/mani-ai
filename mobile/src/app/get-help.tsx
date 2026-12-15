// ABOUTME: Get Help Now (Phase 2 lookbook, screen 25): the crisis lines to call or text — 911 and 988 from the
// ABOUTME: backend, the three other US lines from the dictionary — with Get Help as the active fourth tab.

import { ScrollView, View } from "react-native";
import { AppHeader, BottomNav, Text } from "@/components/shared";
import { HelpResourceRow } from "@/components/crisis";
import { useCrisisResources } from "@/hooks/useCrisisResources";
import en from "@/dictionaries/en.json";

export default function GetHelpScreen() {
  const { emergency, support } = useCrisisResources();
  const copy = en.getHelp;

  return (
    // Solid mani green, with no glow or grain, for the screen's serious tone (Manasa, 2026-12-15).
    <View className="flex-1 bg-primary-900">
      <AppHeader transparent showGetHelp={false} />
      {/* The text starts well under the bar, so the screen sits balanced rather than high, as Manasa asked. */}
      <ScrollView className="flex-1 px-5 pt-10" contentContainerStyle={{ paddingBottom: 28 }}>
        <Text className="font-serif text-[26px] leading-[34px] text-pearl" accessibilityRole="header">
          {copy.title}
        </Text>
        <Text className="mb-5 mt-4 font-body text-[13px] leading-[19px] text-sage">{copy.intro}</Text>
        {emergency?.phone ? <HelpResourceRow label={copy.emergency.label} name={copy.emergency.name} phone={emergency.phone} /> : null}
        {support?.phone ? <HelpResourceRow label={copy.support.label} name={copy.support.name} phone={support.phone} sms={support.sms} /> : null}
        {copy.resources.map((line) => (
          <HelpResourceRow key={line.name} label={line.label} name={line.name} phone={line.phone} sms={line.sms} smsBody={line.smsBody} />
        ))}
      </ScrollView>
      <BottomNav active="help" />
    </View>
  );
}
