// ABOUTME: The Feedback page the menu opens. Contact MANI opens a pre-addressed email to MANI's inbox (Manasa,
// ABOUTME: 2026-12-15), with the address shown under it for a phone that has no mail app.

import { View } from "react-native";
import { MenuPage } from "@/components/menu";
import { CapsuleButton } from "@/components/onboarding";
import en from "@/dictionaries/en.json";
import { contactMani } from "@/lib/contact-mani";

export default function FeedbackScreen() {
  const copy = en.menuPages.feedback;
  return (
    <MenuPage title={copy.title} body={copy.body}>
      <View className="mt-8">
        <CapsuleButton
          label={copy.contact}
          logoAfterLabel
          detail={copy.contactAddress}
          accessibilityLabel={`${copy.contactSpoken}. ${copy.contactAddress}`}
          onPress={contactMani}
        />
      </View>
    </MenuPage>
  );
}
