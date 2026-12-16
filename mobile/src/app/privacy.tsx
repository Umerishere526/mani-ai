// ABOUTME: The Privacy Policy page the menu opens.
// ABOUTME: Until the policy's text is in, it says it is on its way.

import { MenuPage } from "@/components/menu";
import en from "@/dictionaries/en.json";

export default function PrivacyScreen() {
  return <MenuPage title={en.menuPages.privacy.title} body={en.menuPages.privacy.body} />;
}
