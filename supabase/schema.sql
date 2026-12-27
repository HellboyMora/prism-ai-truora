-- Ejecutar en el editor SQL de un proyecto de demostración de Supabase.
-- Solo el servidor de PRISM usa la clave secreta del proyecto.
begin;
create table if not exists public.prism_runs (
  id uuid primary key default gen_random_uuid(),
  kind text not null check (length(btrim(kind)) > 0),
  inputs jsonb not null check (jsonb_typeof(inputs) = 'object'),
  outputs jsonb not null check (jsonb_typeof(outputs) = 'object'),
  created_at timestamptz not null default now()
);
create index if not exists prism_runs_kind_time
  on public.prism_runs (kind, created_at desc);
alter table public.prism_runs enable row level security;
revoke all privileges on table public.prism_runs from public, anon, authenticated;
grant select, insert on table public.prism_runs to service_role;
commit;
