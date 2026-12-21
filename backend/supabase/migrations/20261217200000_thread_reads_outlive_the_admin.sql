-- ABOUTME: Keeps the log of an admin's transcript reads when the admin's account is deleted, with the email that
-- ABOUTME: read each one, so the trail of who read health data cannot be removed by removing the reader.

-- The row went with the admin's account (026). An admin can delete their own account, and one who has left is
-- removed the same way, so the people the log holds to account could erase it. The row still goes with the thread,
-- and so with the account of the person whose conversation it was.
alter table admin.thread_reads add column admin_email text;

update admin.thread_reads r
   set admin_email = u.email
  from auth.users u
 where u.id = r.admin_id;

alter table admin.thread_reads
  alter column admin_email set not null,
  alter column admin_id drop not null,
  drop constraint thread_reads_admin_id_fkey,
  add constraint thread_reads_admin_id_fkey
    foreign key (admin_id) references auth.users (id) on delete set null;

-- Lets Supabase Auth clear admin_id when it deletes the admin (migration 005 explains why it needs the grant).
grant update (admin_id) on admin.thread_reads to supabase_auth_admin;
