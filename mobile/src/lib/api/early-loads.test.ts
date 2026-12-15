// ABOUTME: A screen takes the load started at launch instead of loading again, takes it only once, and loads for
// ABOUTME: itself when nothing was started.

import { earlyOr, loadEarly } from './early-loads';

describe('early loads', () => {
  it('hands the screen the load started at launch, once', async () => {
    let calls = 0;
    const load = () => Promise.resolve(++calls);
    loadEarly('home:alice', load);
    loadEarly('home:alice', load);

    expect(await earlyOr('home:alice', load)).toBe(1);
    expect(await earlyOr('home:alice', load)).toBe(2);
  });

  it('loads for the screen when nothing was started for it', async () => {
    expect(await earlyOr('home:bob', () => Promise.resolve('fresh'))).toBe('fresh');
  });
});
