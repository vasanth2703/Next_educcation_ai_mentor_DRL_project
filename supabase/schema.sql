create table if not exists students (
  id uuid primary key default gen_random_uuid(),
  name text,
  meta jsonb default '{}'::jsonb
);

create table if not exists questions (
  id uuid primary key,
  topic text not null,
  difficulty int not null check (difficulty between 1 and 5),
  text text not null,
  options text[] default '{}',
  correct_index int,
  answer text,
  explanation text,
  meta jsonb default '{}'::jsonb,
  created_at timestamptz default now()
);

create table if not exists interactions (
  id uuid primary key default gen_random_uuid(),
  student_id uuid references students(id) on delete cascade,
  question_id uuid references questions(id) on delete cascade,
  topic text not null,
  difficulty int not null,
  selected_index int,
  correct boolean not null,
  reward float not null,
  theta float,
  p_correct float,
  created_at bigint
);

create index if not exists interactions_by_student on interactions(student_id, created_at);
