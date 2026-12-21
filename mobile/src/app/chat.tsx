// ABOUTME: Chat screen route: the conversation left open until the app is closed, or mani's greeting with its styles over
// ABOUTME: the message box; the conversation, its composer and suggested replies over the bottom nav; the pause blocks sending.

import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { KeyboardAvoidingView, Platform, StatusBar, View } from "react-native";
import { useLocalSearchParams, router } from "expo-router";
import { AppHeader, BottomNav } from "@/components/shared";
import { ChatConversation, ChatInputBar, ChatOpening, LoadFailed, type ChatInputBarRef } from "@/components/chat";
import { useChat } from "@/hooks/useChat";
import { useChatSafety } from "@/providers";
import { promptAction, themeOpener } from "@/lib/chat";
import type { SmartPrompt } from "@/types/chat";
import en from "@/dictionaries/en.json";

export default function ChatScreen() {
  const params = useLocalSearchParams<{ threadId?: string; requestNewThread?: string; opener?: string }>();
  const safety = useChatSafety();
  const chatInputRef = useRef<ChatInputBarRef>(null);
  const [inputValue, setInputValue] = useState("");
  // A first message handed over by Home's chips, sent once the new thread has its style. A link into the app can set
  // the route's params too, so only one of Home's themes is taken.
  const pendingOpener = useRef<string | null>(null);
  // The pause is account-wide: a new chat or another thread starts paused too.
  const paused = safety.pause !== null;
  const chat = useChat(params.threadId, { onTurn: safety.noteTurn, onSendError: safety.noteSendError });
  const isWaitingForReply = chat.state.sending !== null;

  // Before the first paint, so a chat asked for from Home never shows the conversation left open for a frame.
  useLayoutEffect(() => {
    if (params.requestNewThread === "true") {
      chat.startNewThread();
      pendingOpener.current = themeOpener(params.opener);
      router.setParams({ requestNewThread: undefined, opener: undefined });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params.requestNewThread]);

  useEffect(() => {
    const opener = pendingOpener.current;
    if (opener === null || !chat.started) return;
    pendingOpener.current = null;
    if (!paused) chat.send(opener);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chat.started]);

  const handleSend = () => {
    if (!inputValue.trim() || isWaitingForReply || paused) return;
    chat.send(inputValue);
    setInputValue("");
  };

  const handlePromptPress = (prompt: SmartPrompt) => {
    const action = promptAction(prompt);
    if (action.kind === "library") {
      router.push(action.section ? `/exercises/${action.section}` : "/exercises");
      return;
    }
    if (paused || isWaitingForReply) return;
    chat.send(action.text);
  };

  const handleNewChat = () => {
    chat.startNewThread();
    setInputValue("");
    chatInputRef.current?.focus();
  };

  const renderBody = () => {
    if (!chat.started) {
      // The message box shows under the styles before one is chosen, so the opening reads as the chat itself (Manasa).
      return (
        <>
          <ChatOpening
            opening={chat.opening}
            failed={chat.loadFailed}
            onRetry={chat.reload}
            onSelect={chat.chooseStyle}
          />
          {chat.loadFailed ? null : (
            <ChatInputBar value="" onChangeText={setInputValue} onSend={() => undefined} placeholder={en.chat.chooseStyleFirst} disabled />
          )}
        </>
      );
    }
    if (chat.loadFailed) return <LoadFailed onRetry={chat.reload} />;
    return (
      <ChatConversation
        messages={chat.state.messages}
        isWaitingForReply={isWaitingForReply}
        failed={chat.state.failed}
        paused={paused}
        inputValue={inputValue}
        onChangeInput={setInputValue}
        onSend={handleSend}
        onPromptPress={handlePromptPress}
        onPausedPress={safety.openScreen}
        onRetry={chat.retry}
        chatInputRef={chatInputRef}
      />
    );
  };

  return (
    // The plain mani green, with no glow or grain, as Manasa asked for the chat on the review call.
    <View className="flex-1 bg-primary-900">
      <StatusBar barStyle="light-content" />
      <KeyboardAvoidingView className="flex-1" behavior={Platform.OS === "ios" ? "padding" : "height"}>
        <AppHeader transparent showBorder onNewChatPress={handleNewChat} />
        {renderBody()}
      </KeyboardAvoidingView>
      <BottomNav active="chat" />
    </View>
  );
}
