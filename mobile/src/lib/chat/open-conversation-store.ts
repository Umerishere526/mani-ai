// ABOUTME: The app's record of the conversation open in Chat, kept in AsyncStorage; read once while the app launches,
// ABOUTME: so Chat can reopen it from its first frame.

import AsyncStorage from '@react-native-async-storage/async-storage';
import { createOpenConversation } from './open-conversation';

export const openConversation = createOpenConversation(AsyncStorage);
