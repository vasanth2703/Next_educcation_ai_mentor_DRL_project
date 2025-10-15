alter table questions enable row level security;
alter table interactions enable row level security;
alter table students enable row level security;

create policy "read_questions" on questions for select using (true);
create policy "read_interactions" on interactions for select using (true);
create policy "insert_interactions" on interactions for insert with check (true);

create policy "read_students" on students for select using (true);
create policy "insert_students" on students for insert with check (true);
