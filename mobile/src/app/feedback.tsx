// ABOUTME: The Feedback page the menu opens. Contact MANI opens a pre-addressed email to MANI's inbox (Manasa,
// ABOUTME: 2026-12-15), with the address shown under it for a phone that has no mail app.

import { Linking, View } from "react-native";
import { MenuPage } from "@/components/menu";
import { CapsuleButton } from "@/components/onboarding";
import en from "@/dictionaries/en.json";

export default function FeedbackScreen() {
  const copy = en.menuPages.feedback;
  // A phone with no mail app rejects the link; the address stays on screen to write to.
  const contact = () =>
    Linking.openURL(`mailto:${copy.contactAddress}?subject=${encodeURIComponent(copy.contactSubject)}`).catch(() => undefined);

  return (
    <MenuPage title={copy.title} body={copy.body}>
      <View className="mt-8">
        <CapsuleButton
          label={copy.contact}
          logoAfterLabel
          detail={copy.contactAddress}
          accessibilityLabel={`${copy.contactSpoken}. ${copy.contactAddress}`}
          onPress={contact}
        />
      </View>
    </MenuPage>
  );
}
