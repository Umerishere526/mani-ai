// ABOUTME: Jest config for mobile/ — jest-expo preset handles the RN/Expo transform.
// ABOUTME: Kept minimal: no RNTL/MSW setup yet, since nothing here mocks the network.

module.exports = {
  preset: 'jest-expo',
  // jest-expo's own list, with marked and github-slugger added: react-native-marked imports them and they ship as ES modules only.
  transformIgnorePatterns: [
    '/node_modules/(?!(.pnpm|react-native|@react-native|@react-native-community|expo|@expo|@expo-google-fonts|react-navigation|@react-navigation|@sentry/react-native|native-base|standard-navigation|marked|github-slugger))',
    '/node_modules/react-native-reanimated/plugin/',
    '/node_modules/@react-native/babel-preset/',
  ],
  moduleFileExtensions: ['ts', 'tsx', 'js', 'jsx', 'json', 'node'],
  moduleNameMapper: {
    '^@/(.*)$': '<rootDir>/src/$1',
  },
};
