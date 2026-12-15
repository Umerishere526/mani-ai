// ABOUTME: The FAQ page the menu opens; its questions and answers come from the website's copy.
// ABOUTME: Until that copy is in, it says the answers are on their way.

import { MenuPage } from "@/components/menu";
import en from "@/dictionaries/en.json";

export default function FaqScreen() {
  return <MenuPage title={en.menuPages.faq.title} body={en.menuPages.faq.body} />;
}
