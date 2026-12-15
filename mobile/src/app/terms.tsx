// ABOUTME: The Terms and Conditions page the menu opens.
// ABOUTME: Until the terms' text is in, it says they are on their way.

import { MenuPage } from "@/components/menu";
import en from "@/dictionaries/en.json";

export default function TermsScreen() {
  return <MenuPage title={en.menuPages.terms.title} body={en.menuPages.terms.body} />;
}
