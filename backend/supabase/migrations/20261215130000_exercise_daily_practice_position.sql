-- ABOUTME: An exercise's place in Home's Daily Practice rotation, set in the admin portal: 1 is a person's first day,
-- ABOUTME: then one a day in order. Null keeps it out of the rotation; the Library lists it either way.

alter table admin.exercises
  add column daily_practice_position smallint,
  add constraint exercises_daily_practice_position_positive
    check (daily_practice_position is null or daily_practice_position >= 1);

create index idx_exercises_daily_practice on admin.exercises (daily_practice_position)
  where is_active and daily_practice_position is not null;
