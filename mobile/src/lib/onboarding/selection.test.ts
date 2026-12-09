// ABOUTME: Holds the multi-select rule the focus and personal-focus grids rely on: a tap toggles one option and
// ABOUTME: never reorders the rest.

import { toggle } from './selection';

describe('toggle', () => {
  it('adds an absent item at the end', () => {
    expect(toggle(['sleep', 'stress'], 'anxiety')).toEqual(['sleep', 'stress', 'anxiety']);
  });

  it('removes a present item and keeps the order of the others', () => {
    expect(toggle(['sleep', 'stress', 'anxiety'], 'stress')).toEqual(['sleep', 'anxiety']);
  });

  it('does not mutate the list it was given', () => {
    const list = ['sleep'];
    toggle(list, 'stress');
    expect(list).toEqual(['sleep']);
  });
});
