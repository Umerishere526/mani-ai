// ABOUTME: The FAQ page the menu opens: each of the website's questions in the heading serif with its answer under it,
// ABOUTME: in the copy Manasa sent on 2026-12-15.

import { View } from "react-native";
import { FaqQuestion, MenuPage } from "@/components/menu";
import { Text } from "@/components/shared";
import en from "@/dictionaries/en.json";

export default function FaqScreen() {
  return (
    <MenuPage title={en.menuPages.faq.title}>
      {/* The entries start well under the title, as Get Help's lines do under its intro (Manasa, 2026-12-16). */}
      <View className="mt-9">
        {en.menuPages.faq.items.map(({ question, answer }) => (
          // Divided as Get Help's lines are; each question sits close under the divider above it, with more room after
          // its answer (Manasa, 2026-12-16).
          <View key={question} className="border-b border-pearl/10 pb-11 pt-6">
            <FaqQuestion text={question} />
            <Text className="mt-3 font-body text-[14px] leading-[21px] text-sage">{answer}</Text>
          </View>
        ))}
      </View>
    </MenuPage>
  );
}
