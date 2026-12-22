// ABOUTME: Holds the route guard to every screen: a route file the guard does not name is open to a signed-out
// ABOUTME: person and stays in the stack beneath Welcome back after a log out.

/// <reference types="node" />
import { readdirSync, readFileSync } from 'fs';
import { join } from 'path';

const APP = join(__dirname, '../../app');

/** The name expo-router gives each route file's screen in the root stack: a group is one screen, an index its folder. */
function rootScreens(): string[] {
  const files = readdirSync(APP, { recursive: true, encoding: 'utf8' }).filter((f) => f.endsWith('.tsx') && !f.endsWith('_layout.tsx'));
  const names = files.map((f) => {
    const route = f.replace(/\\/g, '/').replace(/\.tsx$/, '');
    if (route.startsWith('(')) return route.split('/')[0] ?? route;
    return route === 'index' ? route : route.replace(/\/index$/, '');
  });
  return [...new Set(names)].sort();
}

test('the route guard names every screen in the app', () => {
  const guard = readFileSync(join(__dirname, 'root-stack.tsx'), 'utf8');
  const guarded = [...guard.matchAll(/<Stack\.Screen name="([^"]+)"/g)].map((m) => m[1]).sort();
  expect(guarded).toEqual(rootScreens());
});
