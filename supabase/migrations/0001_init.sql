-- Core schema. Run in Supabase SQL editor or via `supabase db push`.
create extension if not exists vector;

-- !! VERIFY the embedding dimension from a real gateway response before running.
-- Qwen3-Embedding-0.6B natively outputs 1024 dims, but the gateway may differ.
-- Change 1024 below if your check says otherwise.

create or replace function set_updated_at() returns trigger as $$
begin new.updated_at = now(); return new; end; $$ language plpgsql;

create table presentations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  filename text not null,
  storage_path text not null,
  file_type text not null check (file_type in ('pdf','pptx')),
  file_size integer not null check (file_size <= 10485760),
  extracted_text text,
  processing_status text not null default 'uploaded'
    check (processing_status in ('uploaded','extracting','embedding','generating','validating','ready','failed')),
  processing_error text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create trigger presentations_updated before update on presentations
  for each row execute function set_updated_at();
create index on presentations (user_id, created_at desc);

create table quizzes (
  id uuid primary key default gen_random_uuid(),
  presentation_id uuid not null unique references presentations(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  title text not null,
  difficulty text not null check (difficulty in ('easy','medium','hard')),
  question_count integer not null check (question_count between 3 and 20),
  generation_status text not null default 'pending',
  generation_metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);
create index on quizzes (user_id);

create table questions (
  id uuid primary key default gen_random_uuid(),
  quiz_id uuid not null references quizzes(id) on delete cascade,
  question_text text not null,
  question_type text not null check (question_type in ('single_choice','multiple_choice','true_false')),
  difficulty text not null check (difficulty in ('easy','medium','hard')),
  options jsonb not null,
  correct_answers jsonb not null,
  explanation text not null check (length(explanation) > 0),
  source_reference text,
  position integer not null,
  created_at timestamptz not null default now(),
  unique (quiz_id, position)
);

create table quiz_attempts (
  id uuid primary key default gen_random_uuid(),
  quiz_id uuid not null references quizzes(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  score integer, percentage numeric(5,2),
  correct_count integer, incorrect_count integer, unanswered_count integer,
  started_at timestamptz not null default now(),
  completed_at timestamptz
);
create index on quiz_attempts (quiz_id, started_at);

create table attempt_answers (
  id uuid primary key default gen_random_uuid(),
  attempt_id uuid not null references quiz_attempts(id) on delete cascade,
  question_id uuid not null references questions(id) on delete cascade,
  selected_answers jsonb not null default '[]'::jsonb,
  is_correct boolean not null default false,
  unique (attempt_id, question_id)
);

create table quiz_chats (
  id uuid primary key default gen_random_uuid(),
  quiz_id uuid not null unique references quizzes(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table chat_messages (
  id uuid primary key default gen_random_uuid(),
  chat_id uuid not null references quiz_chats(id) on delete cascade,
  role text not null check (role in ('user','assistant')),
  content text not null,
  attempt_id uuid references quiz_attempts(id) on delete set null,
  created_at timestamptz not null default now()
);
create index on chat_messages (chat_id, created_at);

create table document_chunks (
  id uuid primary key default gen_random_uuid(),
  presentation_id uuid not null references presentations(id) on delete cascade,
  chunk_index integer not null,
  content text not null,
  embedding vector(1024),
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  unique (presentation_id, chunk_index)
);
create index on document_chunks using hnsw (embedding vector_cosine_ops);

-- Completed attempts are immutable.
create or replace function block_completed_attempt_change() returns trigger as $$
begin
  if old.completed_at is not null then
    raise exception 'Completed attempts cannot be modified';
  end if;
  return new;
end; $$ language plpgsql;
create trigger attempts_immutable before update on quiz_attempts
  for each row execute function block_completed_attempt_change();

-- Scoped vector search: always restricted to one presentation.
create or replace function match_document_chunks(
  p_presentation_id uuid, query_embedding vector(1024), match_count int default 5)
returns table (id uuid, chunk_index int, content text, metadata jsonb, similarity float)
language sql stable as $$
  select c.id, c.chunk_index, c.content, c.metadata,
         1 - (c.embedding <=> query_embedding) as similarity
  from document_chunks c
  where c.presentation_id = p_presentation_id
  order by c.embedding <=> query_embedding
  limit match_count;
$$;

-- Row Level Security
alter table presentations   enable row level security;
alter table quizzes         enable row level security;
alter table questions       enable row level security;
alter table quiz_attempts   enable row level security;
alter table attempt_answers enable row level security;
alter table quiz_chats      enable row level security;
alter table chat_messages   enable row level security;
alter table document_chunks enable row level security;

create policy own_presentations on presentations for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy own_quizzes on quizzes for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy own_questions on questions for select using (exists (select 1 from quizzes q where q.id = quiz_id and q.user_id = auth.uid()));
create policy own_attempts on quiz_attempts for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy own_attempt_answers on attempt_answers for select using (exists (select 1 from quiz_attempts a where a.id = attempt_id and a.user_id = auth.uid()));
create policy own_chats on quiz_chats for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy own_messages on chat_messages for select using (exists (select 1 from quiz_chats c where c.id = chat_id and c.user_id = auth.uid()));
create policy own_chunks on document_chunks for select using (exists (select 1 from presentations p where p.id = presentation_id and p.user_id = auth.uid()));

-- Private storage bucket; files live under <user_id>/<file>
insert into storage.buckets (id, name, public, file_size_limit)
values ('presentations', 'presentations', false, 10485760)
on conflict (id) do nothing;

create policy own_files on storage.objects for all
  using (bucket_id = 'presentations' and (storage.foldername(name))[1] = auth.uid()::text)
  with check (bucket_id = 'presentations' and (storage.foldername(name))[1] = auth.uid()::text);
