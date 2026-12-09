// ABOUTME: A vertical stack of capsule suggestions under the latest Mani message, each prompt's label split on its
// ABOUTME: first newline into the capsule's label and detail line. Renders nothing if there are no prompts.

import { View } from 'react-native';
import type { SmartPrompt } from '@/types/chat';
import { CapsuleButton } from '@/components/onboarding';

export interface SmartPromptRowProps {
  prompts: SmartPrompt[];
  onPromptPress: (prompt: SmartPrompt) => void;
}

function splitPromptLabel(label: string): { title: string; description?: string } {
  const lines = label.split('\n');
  if (lines.length > 1) {
    return { title: lines[0], description: lines.slice(1).join('\n').trim() };
  }
  return { title: label };
}

export function SmartPromptRow({ prompts, onPromptPress }: SmartPromptRowProps) {
  if (!prompts || !Array.isArray(prompts) || prompts.length === 0) {
    return null;
  }

  return (
    <View className="items-start gap-3 px-4 py-2">
      {prompts.map((prompt) => {
        const { title, description } = splitPromptLabel(prompt.label);
        return (
          <CapsuleButton
            key={prompt.label}
            label={title}
            detail={description}
            accessibilityLabel={prompt.label}
            onPress={() => onPromptPress(prompt)}
            className="py-2.5"
          />
        );
      })}
    </View>
  );
}
