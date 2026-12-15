-- ABOUTME: Removes the exercise's Home flag: Home's Daily Practice is the exercises with a Daily Practice position,
-- ABOUTME: so nothing reads the flag any more.

drop index if exists admin.idx_exercises_home;

alter table admin.exercises drop column show_on_home_screen;
