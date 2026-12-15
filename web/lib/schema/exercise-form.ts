// ABOUTME: Validation schema for the admin Exercise form, checked again inside the save action.
// ABOUTME: The backend requires a title, a category and an audio path; the form also requires a type.

import { z } from "zod";

export const exerciseFormSchema = z.object({
  title: z.string().trim().min(1),
  description: z.string().trim(),
  category: z.string().trim().min(1),
  type: z.string().trim().min(1),
  audioPath: z.string().trim().min(1),
  durationMinutes: z.number().positive().nullable(),
  displayOrder: z.number().int().min(0),
  dailyPracticePosition: z.number().int().min(1).nullable(),
  isActive: z.boolean(),
});

export type ExerciseFormValues = z.infer<typeof exerciseFormSchema>;
