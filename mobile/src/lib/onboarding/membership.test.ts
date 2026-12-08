// ABOUTME: Holds the membership screen's branching: individual access leads to the plans, employer access to
// ABOUTME: the organization access code.

import { stageAfterAccess } from './membership';

describe('stageAfterAccess', () => {
  it('sends an individual to the plans and employer access to the access code', () => {
    expect(stageAfterAccess('individual')).toBe('plans');
    expect(stageAfterAccess('employer')).toBe('code');
  });
});
