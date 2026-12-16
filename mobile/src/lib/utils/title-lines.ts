// ABOUTME: Sets a title that carries a subtitle after a colon on two lines, the colon ending the first ("The Empty
// ABOUTME: Chair:" over "Relationship Skills"), as Manasa asked for the exercise player (2026-12-15).

/** `title` with a line break after its first colon; a title without one is returned as it is. */
export function titleLines(title: string): string {
  return title.replace(/:\s*/, ':\n');
}
