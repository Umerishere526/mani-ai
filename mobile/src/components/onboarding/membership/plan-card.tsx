// ABOUTME: One membership plan as a rounded card filled with the supporting green: name and price on one row,
// ABOUTME: what it includes under, and for the annual plan its best-value badge and monthly equivalent. The chosen
// ABOUTME: one lifts to the accent green inside a pearl outline.

import * as Haptics from 'expo-haptics';
import { Pressable, View } from 'react-native';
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
  selected: boolean;
  onPress: (plan: MembershipPlan) => void;
}

export function PlanCard({ plan, selected, onPress }: PlanCardProps) {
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
      className={cn('rounded-2xl border px-5 py-5', selected ? 'border-pearl bg-moss' : 'border-pearl/20 bg-support active:bg-tonal')}
    >
      {copy.badge ? <Text className="mb-3 text-center font-body text-[13px] tracking-wide text-pearl">{copy.badge}</Text> : null}
      <View className="flex-row items-center justify-between gap-3">
        <Text className="shrink font-body text-[18px] text-pearl">{copy.name}</Text>
        <Text className="font-body text-[26px] leading-[32px] text-pearl">{copy.price}</Text>
      </View>
      <View className="mt-2 flex-row items-center justify-between gap-3">
        <Text className="shrink font-body text-[15px] text-sage">{copy.detail}</Text>
        {copy.per ? <Text className="font-body text-[15px] text-sage">{copy.per}</Text> : null}
      </View>
      {copy.equivalent ? <Text className="mt-3 text-center font-body text-[15px] text-pearl">{copy.equivalent}</Text> : null}
      {copy.after ? <Text className="mt-2 font-body text-[14px] text-sage">{copy.after}</Text> : null}
    </Pressable>
  );
}
