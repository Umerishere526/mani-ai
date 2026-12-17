// ABOUTME: Settings: the controls that work today (Manasa, 2026-12-16): notification preference, Delete Account, the
// ABOUTME: AI disclosure, and Log Out, which ends the session so the guard returns to sign-in.

import { router } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { View } from "react-native";
import { AiDisclosure } from "@/components/shared";
import { MenuPage } from "@/components/menu";
import { CapsuleButton } from "@/components/onboarding";
import { SettingsRow, SettingsSection } from "@/components/settings";
import { useNotificationPreference } from "@/hooks/useNotificationPreference";
import { useStatusBarStyle } from "@/hooks/useStatusBarStyle";
import { useAsyncAction } from "@/hooks/useAsyncAction";
import { sessionManager } from "@/lib/api";
import en from "@/dictionaries/en.json";

export default function SettingsScreen() {
  const { isEnabled: notificationsEnabled, toggle: toggleNotifications } = useNotificationPreference();
  const signOut = useAsyncAction(() => sessionManager.signOut());

  useStatusBarStyle("light");

  return (
    <MenuPage title={en.settings.title}>
      {/* The sections start a little further under the title (Manasa, 2026-12-16). */}
      <View className="mt-2">
        <SettingsSection title={en.settings.preferencesSection}>
          <SettingsRow
            icon="bell"
            label={en.settings.notifications}
            accessory="toggle"
            toggleValue={notificationsEnabled}
            onToggleChange={toggleNotifications}
          />
        </SettingsSection>

        <SettingsSection title={en.settings.accountSection}>
          <SettingsRow
            icon="trash-2"
            label={en.settings.deleteAccount}
            accessory="chevron"
            onPress={() => router.push("/delete-account")}
          />
        </SettingsSection>

        <AiDisclosure className="mt-10" />

        <CapsuleButton
          className="mt-6"
          label={signOut.isRunning ? en.settings.loggingOut : en.settings.logOut}
          onPress={() => signOut.run()}
          disabled={signOut.isRunning}
        />
      </View>

      <StatusBar style="light" />
    </MenuPage>
  );
}
