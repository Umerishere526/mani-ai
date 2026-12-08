// ABOUTME: Turns the phone's answer to the notification permission prompt into the onboarding answer, so "enabled"
// ABOUTME: is only kept when the person really allowed notifications.

import { IosAuthorizationStatus, type NotificationPermissionsStatus } from 'expo-notifications';

/** Allowed outright, or quietly on iOS (provisional: delivered to the notification centre without interrupting). */
export function notificationAnswer(permission: Pick<NotificationPermissionsStatus, 'granted' | 'ios'>): 'enabled' | 'notNow' {
  return permission.granted || permission.ios?.status === IosAuthorizationStatus.PROVISIONAL ? 'enabled' : 'notNow';
}
