// ABOUTME: A bar above the iOS keyboard with a Done button that closes it, for a multi-line text box where Return alone
// ABOUTME: does not read as "finished". Android's back gesture already closes the keyboard, so it draws nothing there.

import { InputAccessoryView, Keyboard, Platform, Pressable, View } from 'react-native';
import en from '@/dictionaries/en.json';
import { Text } from './text';

export interface KeyboardDoneBarProps {
  /** The `inputAccessoryViewID` of the text box this bar sits above. */
  nativeID: string;
}

export function KeyboardDoneBar({ nativeID }: KeyboardDoneBarProps) {
  if (Platform.OS !== 'ios') return null;
  return (
    <InputAccessoryView nativeID={nativeID}>
      <View className="flex-row justify-end border-t-hairline border-outline bg-support px-4 py-2">
        <Pressable onPress={() => Keyboard.dismiss()} accessibilityRole="button" accessibilityLabel={en.common.done} hitSlop={10}>
          <Text className="font-body-semibold text-[16px] text-pearl">{en.common.done}</Text>
        </Pressable>
      </View>
    </InputAccessoryView>
  );
}
