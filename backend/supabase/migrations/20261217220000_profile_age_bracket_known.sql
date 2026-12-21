-- ABOUTME: Holds a profile's age to the ages onboarding offers, as feeling and membership_access are held.
-- ABOUTME: A person can write their own age directly, so the database has to hold the set itself.

-- Anything else was never an answer onboarding gave, so it is cleared before the check goes on.
update public.profiles set age_bracket = null
 where age_bracket not in ('under18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+');

alter table public.profiles
  add constraint profiles_age_bracket_known
    check (age_bracket is null
           or age_bracket in ('under18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+'));
