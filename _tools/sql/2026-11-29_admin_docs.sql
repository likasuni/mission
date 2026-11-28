-- 2026-11-29 원장님: 학교별 영어 내신 정리표를 관리자 페이지에서 보기 (관리자만 읽고 고침)
-- 내용(HTML)은 공개 저장소에 두지 않고 이 표에만 (admin.html '학교 정리표' 탭이 읽음)
create table if not exists public.admin_docs (
  k text primary key,
  title text not null,
  body text not null default '',
  updated_at timestamptz not null default now()
);
alter table public.admin_docs enable row level security;
drop policy if exists admin_docs_admin on public.admin_docs;
create policy admin_docs_admin on public.admin_docs for all
  using (public.is_admin()) with check (public.is_admin());
