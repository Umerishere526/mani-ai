// ABOUTME: The FAQ page the menu opens: each of the website's questions in the heading serif with its answer under it,
// ABOUTME: in the copy Manasa sent on 2026-12-15.

import { View } from "react-native";
import { MenuPage } from "@/components/menu";
import { Text } from "@/components/shared";
import en from "@/dictionaries/en.json";

export default function FaqScreen() {
  return (
    <MenuPage title={en.menuPages.faq.title}>
      {en.menuPages.faq.items.map(({ question, answer }) => (
        <View key={question} className="mt-7">
          <Text className="font-serif text-[18px] leading-[24px] text-pearl" accessibilityRole="header">{question}</Text>
          <Text className="mt-2 font-body text-[14px] leading-[21px] text-sage">{answer}</Text>
        </View>
      ))}
    </MenuPage>
  );
}
