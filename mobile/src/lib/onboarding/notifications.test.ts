// ABOUTME: Holds the notification answer to what the phone allowed: allowed or provisional is enabled, and a
// ABOUTME: declined prompt is not, even though the person tapped Enable.

import { IosAlertStyle, IosAuthorizationStatus, PermissionStatus, type NotificationPermissionsStatus } from 'expo-notifications';
import { notificationAnswer } from './notifications';

/** What an iPhone answers after the prompt, with only the authorization status varying. */
function iosAnswer(status: IosAuthorizationStatus, granted: boolean): NotificationPermissionsStatus {
  return {
    granted,
    status: granted ? PermissionStatus.GRANTED : PermissionStatus.DENIED,
    expires: 'never',
    canAskAgain: false,
    ios: {
      status,
      allowsDisplayInNotificationCenter: granted,
      allowsDisplayOnLockScreen: granted,
      allowsDisplayInCarPlay: null,
      allowsAlert: granted,
      allowsBadge: granted,
      allowsSound: granted,
      allowsCriticalAlerts: null,
      alertStyle: IosAlertStyle.BANNER,
      allowsPreviews: null,
      providesAppNotificationSettings: null,
      allowsAnnouncements: null,
    },
  };
}

describe('notificationAnswer', () => {
  it('keeps enabled when the person allows notifications', () => {
    expect(notificationAnswer(iosAnswer(IosAuthorizationStatus.AUTHORIZED, true))).toBe('enabled');
  });

  it('counts iOS provisional permission as enabled', () => {
    expect(notificationAnswer(iosAnswer(IosAuthorizationStatus.PROVISIONAL, false))).toBe('enabled');
  });

  it('records not now when the person declines the prompt', () => {
    expect(notificationAnswer(iosAnswer(IosAuthorizationStatus.DENIED, false))).toBe('notNow');
  });
});
