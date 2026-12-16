// ABOUTME: Barrel file re-exporting shared utility functions.
// ABOUTME: Import from "@/lib/utils" rather than reaching into individual files.

export { cn } from "./cn";
export { formatClock, formatShortLength, withLength } from "./format-duration";
export { exerciseAccessibilityLabel, exerciseLength, exerciseMeta } from "./exercise-accessibility-label";
export { groupThreadsByDate, getDateGroup, type DateGroup, type GroupedThreadRow } from "./group-threads-by-date";
export { fillTemplate } from "./fill-template";
export { isValidEmail } from "./is-valid-email";
export { errorMessage } from "./error-message";
export { seekPosition } from "./seek-position";
export { titleLines } from "./title-lines";
