// ABOUTME: One membership plan as a rounded card in one of the onboarding ombre's greens: name and price on one row,
// ABOUTME: what it includes under, and for the annual plan its badge and monthly equivalent, drawn larger as the
// ABOUTME: featured plan. The chosen one gains the light green outline.

import * as Haptics from 'expo-haptics';
import { Pressable, StyleSheet, View } from 'react-native';
import { Text } from '@/components/shared';
import en from '@/dictionaries/en.json';
import { cn } from '@/lib/utils';
import type { MembershipPlan } from '@/types/onboarding';

interface PlanCopy {
  name: string;
  price: string;
  per?: string;
  detail: string;
  badge?: string;
  equivalent?: string;
  after?: string;
}

export interface PlanCardProps {
  plan: MembershipPlan;
  /** The card's green from the onboarding ombre. */
  shade: string;
  /** Drawn larger, for the plan the screen puts forward. */
  featured?: boolean;
  selected: boolean;
  onPress: (plan: MembershipPlan) => void;
}

const HAIRLINE = { borderWidth: StyleSheet.hairlineWidth } as const;

export function PlanCard({ plan, shade, featured = false, selected, onPress }: PlanCardProps) {
  const copy: PlanCopy = en.onboarding.membership.plans[plan];

  return (
    <Pressable
      onPress={() => {
        Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
        onPress(plan);
      }}
      accessibilityRole="radio"
      accessibilityLabel={`${copy.name}. ${copy.price} ${copy.per ?? ''}. ${copy.detail}`}
      accessibilityState={{ selected, checked: selected }}
      className={cn('rounded-2xl px-5 active:opacity-80', featured ? 'py-7' : 'py-5', selected ? 'border-sage' : 'border-transparent')}
      style={[HAIRLINE, { backgroundColor: shade }]}
    >
      {copy.badge ? <Text className="mb-3 text-center font-body text-[13px] tracking-wide text-pearl">{copy.badge}</Text> : null}
      <View className="flex-row items-center justify-between gap-3">
        <Text className="shrink font-body text-[18px] text-pearl">{copy.name}</Text>
        <Text className={cn('font-body text-pearl', featured ? 'text-[30px] leading-[36px]' : 'text-[26px] leading-[32px]')}>{copy.price}</Text>
      </View>
      <View className="mt-2 flex-row items-center justify-between gap-3">
        <Text className="shrink font-body text-[15px] text-muted">{copy.detail}</Text>
        {copy.per ? <Text className="font-body text-[15px] text-muted">{copy.per}</Text> : null}
      </View>
      {copy.equivalent ? <Text className="mt-3 text-center font-body text-[15px] text-pearl">{copy.equivalent}</Text> : null}
      {copy.after ? <Text className="mt-2 font-body text-[14px] text-muted">{copy.after}</Text> : null}
    </Pressable>
  );
}
