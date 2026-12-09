// ABOUTME: Root layout: holds the splash screen until the heading fonts are loaded and the session is known, then
// ABOUTME: renders the guarded route stack inside the app-wide providers and the global drawer.

import * as SplashScreen from "expo-splash-screen";
import { useFonts } from "expo-font";
import { LibreBaskerville_400Regular, LibreBaskerville_700Bold } from "@expo-google-fonts/libre-baskerville";
import { ChatSafetyProvider, DrawerProvider, OnboardingAnswersProvider, OnboardingProvider } from "@/providers";
import { GlobalDrawer } from "@/components/global-drawer";
import { RootStack } from "@/components/navigation";
import { fonts } from "@/lib/tokens";
import "../global.css";

SplashScreen.preventAutoHideAsync();

// A build embeds the font through app.json's expo-font plugin; Expo Go embeds nothing of the app's, so the fonts are
// also loaded here, under the same family names, or every heading falls back to the system face.
const HEADING_FONTS = { [fonts.serif]: LibreBaskerville_400Regular, [fonts.serifBold]: LibreBaskerville_700Bold };

export default function RootLayout() {
  const [fontLoaded, fontError] = useFonts(HEADING_FONTS);
  if (!fontLoaded && !fontError) return null;

  return (
    <OnboardingAnswersProvider>
      <OnboardingProvider>
        <DrawerProvider>
          <ChatSafetyProvider>
            <RootStack />
            <GlobalDrawer />
          </ChatSafetyProvider>
        </DrawerProvider>
      </OnboardingProvider>
    </OnboardingAnswersProvider>
  );
}
