// ABOUTME: Section on the Exercises page listing Home's Daily Practice rotation, in its order: the exercises given a
// ABOUTME: Daily Practice position, which the app shows one a day from each person's first day.

import { DailyPracticeExerciseRow } from "./daily-practice-exercise-row";
import type { AdminExercise } from "@/types";
import dictionary from "@/dictionaries/en.json";

const STRINGS = dictionary.admin.pages.exercises.dailyPractice;

interface DailyPracticeSectionProps {
  exercises: AdminExercise[];
}

export function DailyPracticeSection({ exercises }: DailyPracticeSectionProps) {
  const rotation = exercises
    .filter((e) => e.dailyPracticePosition !== null)
    .sort((a, b) => (a.dailyPracticePosition ?? 0) - (b.dailyPracticePosition ?? 0));

  return (
    <div className="mb-10">
      <h2 className="mb-2 text-lg font-medium text-mani-text">{STRINGS.title}</h2>
      <p className="mb-4 text-sm text-mani-text-muted">{STRINGS.description}</p>

      {rotation.length === 0 ? (
        <div className="rounded-mani-md bg-mani-bg-card p-4 text-center text-sm text-mani-text-muted">
          {STRINGS.empty}
          {STRINGS.emptyHelper}
        </div>
      ) : (
        <div className="space-y-2">
          {rotation.map((exercise) => (
            <DailyPracticeExerciseRow key={exercise.id} exercise={exercise} />
          ))}
        </div>
      )}
    </div>
  );
}
