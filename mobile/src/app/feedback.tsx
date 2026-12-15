// ABOUTME: The Feedback page the menu opens, with Contact MANI in place of a separate Get in Touch item (Manasa,
// ABOUTME: 2026-12-15); Contact MANI waits for the address it will write to.

import { View } from "react-native";
import { MenuPage } from "@/components/menu";
import { CapsuleButton } from "@/components/onboarding";
import en from "@/dictionaries/en.json";

export default function FeedbackScreen() {
  const copy = en.menuPages.feedback;
  return (
    <MenuPage title={copy.title} body={copy.body}>
      <View className="mt-8">
        <CapsuleButton
          label={copy.contact}
          logoAfterLabel
          detail={copy.contactPending}
          accessibilityLabel={`${copy.contactSpoken}. ${copy.contactPending}`}
          disabled
        />
      </View>
    </MenuPage>
  );
}
