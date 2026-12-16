// ABOUTME: A title with a colon breaks after it, keeping the colon on the first line; one without is left whole.

import { titleLines } from './title-lines';

describe('titleLines', () => {
  it('puts the subtitle after the colon on a second line', () => {
    expect(titleLines('The Empty Chair: Relationship Skills')).toBe('The Empty Chair:\nRelationship Skills');
  });

  it('leaves a title without a colon whole', () => {
    expect(titleLines('Deep Release')).toBe('Deep Release');
  });
});
