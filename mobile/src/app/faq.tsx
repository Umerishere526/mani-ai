// ABOUTME: The FAQ page the menu opens: each of the website's questions in the heading serif with its answer under it,
// ABOUTME: in the copy Manasa sent on 2026-12-15.

import { View } from "react-native";
import { MenuPage, TrademarkText } from "@/components/menu";
import en from "@/dictionaries/en.json";

export default function FaqScreen() {
  return (
    <MenuPage title={en.menuPages.faq.title}>
      {/* The entries start well under the title, as Get Help's lines do under its intro (Manasa, 2026-12-16). */}
      <View className="mt-6">
        {en.menuPages.faq.items.map(({ question, answer }) => (
          // Divided as Get Help's lines are, with more room, so each question and answer reads on its own (Manasa, 2026-12-15).
          <View key={question} className="border-b border-pearl/10 py-9">
            <TrademarkText text={question} textSize={18} lineHeight={24} markSize={11} markClassName="font-serif text-pearl" className="font-serif text-[18px] leading-[24px] text-pearl" accessibilityRole="header" />
            <TrademarkText text={answer} textSize={14} lineHeight={21} markSize={9} markClassName="font-body text-sage" className="mt-3 font-body text-[14px] leading-[21px] text-sage" />
          </View>
        ))}
      </View>
    </MenuPage>
  );
}
