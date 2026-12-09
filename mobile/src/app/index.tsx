// ABOUTME: Home screen route: Welcome first right after onboarding, the breathing screen first once per launch for a
// ABOUTME: returning person, and Home itself otherwise.

import { Redirect } from "expo-router";
import { HomeScreen } from "@/components/home";
import { launchBreath } from "@/lib/home/launch-breath";
import { useOnboarding } from "@/providers";

export default function Index() {
  const { justOnboarded } = useOnboarding();
  const detour = launchBreath.homeDetour(justOnboarded);
  if (detour) return <Redirect href={detour} />;
  return <HomeScreen />;
}
