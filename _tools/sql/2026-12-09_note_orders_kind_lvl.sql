-- 난이도별 모의고사 받기 (kind 'lvl', 2026-12-09 원장님): 한 회차 독해 문항을 상·중·하로 나눈 문제지 PDF 를 카카오 회원 하루 1개 카톡으로.
-- note_orders 한 줄(status 'sent', label '<연도>년 <월>월 고<학년> 난이도별 모의고사 <상|중|하>', query {y, m, g, lv}). 같은 자료를 그날 다시 받는 건 세지 않아요.
-- 순차 단어학습(seq)과 같은 트리거를 같이 써요 — 종류마다 따로 하루 1개.

alter table public.note_orders drop constraint note_orders_kind_check;
alter table public.note_orders add constraint note_orders_kind_check check (kind = any (array['moe','book','etc','wb','acad','seq','lvl']));

create or replace function public.note_orders_seq_daily() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  day_start timestamptz := date_trunc('day', now() at time zone 'Asia/Seoul') at time zone 'Asia/Seoul';
  other int;
begin
  if new.kind not in ('seq', 'lvl') or new.status <> 'sent' then return new; end if;
  perform pg_advisory_xact_lock(hashtext(new.kind || ':' || new.user_id::text));
  select count(distinct label) into other from public.note_orders
   where user_id = new.user_id and kind = new.kind and status = 'sent' and created_at >= day_start and label <> new.label;
  if other >= 1 then raise exception 'seq_daily_limit'; end if;
  return new;
end $$;

drop trigger if exists note_orders_seq_daily on public.note_orders;
create trigger note_orders_seq_daily before insert on public.note_orders
  for each row when (new.kind in ('seq', 'lvl')) execute function public.note_orders_seq_daily();

-- 집계: select label, count(distinct user_id) from note_orders where kind = 'lvl' group by 1 order by 2 desc;
