-- 학원문법자료 받기 (kind 'acad', 2026-12-01 원장님): 워크북 메뉴 세 번째 탭 /academy/ 의 자료를 카카오 회원 '하루 1개'만 카톡으로.
-- 자료 1개 = PDF 여러 개(시험지·정답)일 수 있어서 note_orders 에 파일마다 한 줄(status 'sent', query {mat, part})씩 들어가요.
-- 하루 1개 = 한국 시간 하루 동안 서로 다른 query->>'mat' 이 1개까지. 같은 자료를 다시 받는 건 세지 않아요.
-- 함수 note-request(academy())도 먼저 확인하지만, 동시에 두 번 눌러도 뚫리지 않게 DB 트리거가 최종으로 막아요.

alter table public.note_orders drop constraint note_orders_kind_check;
alter table public.note_orders add constraint note_orders_kind_check check (kind = any (array['moe','book','etc','wb','acad']));

create or replace function public.note_orders_acad_daily() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  day_start timestamptz := date_trunc('day', now() at time zone 'Asia/Seoul') at time zone 'Asia/Seoul';
  other int;
begin
  if new.kind <> 'acad' or new.status <> 'sent' then return new; end if;
  if coalesce(new.query->>'mat', '') = '' then raise exception 'acad_no_mat'; end if;
  -- 같은 회원의 동시 요청을 한 줄로 세움 (트랜잭션 끝나면 풀림)
  perform pg_advisory_xact_lock(hashtext('acad:' || new.user_id::text));
  select count(distinct query->>'mat') into other from public.note_orders
   where user_id = new.user_id and kind = 'acad' and status = 'sent'
     and created_at >= day_start and query->>'mat' <> new.query->>'mat';
  if other >= 1 then raise exception 'acad_daily_limit'; end if;
  return new;
end $$;

drop trigger if exists note_orders_acad_daily on public.note_orders;
create trigger note_orders_acad_daily before insert on public.note_orders
  for each row when (new.kind = 'acad') execute function public.note_orders_acad_daily();

-- 워크북 한도도 하루 1개로 통일 (2026-12-01 원장님: 문법 1 · 어휘 1 · 학원문법자료 1 = 워크북 메뉴 하루 최대 3개, 전엔 문법 2 · 어휘 2).
-- kind 'wb' 받기 기록(status sent)은 label 이 '문법 워크북 …' / '어휘 워크북 …'. 같은 종류에서 오늘 다른 워크북을 이미 받았으면 막아요.
-- 요청해서 만든 워크북의 자동 카톡(query.auto = true, 함수 note-deliver)은 세지도 막지도 않아요.
create or replace function public.note_orders_wb_daily() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  day_start timestamptz := date_trunc('day', now() at time zone 'Asia/Seoul') at time zone 'Asia/Seoul';
  cat text := case when new.label like '어휘 워크북%' then '어휘 워크북' else '문법 워크북' end;
  other int;
begin
  if new.kind <> 'wb' or new.status <> 'sent' or coalesce(new.query->>'auto', '') = 'true' then return new; end if;
  perform pg_advisory_xact_lock(hashtext('wb:' || new.user_id::text));
  select count(distinct label) into other from public.note_orders
   where user_id = new.user_id and kind = 'wb' and status = 'sent' and created_at >= day_start
     and coalesce(query->>'auto', '') <> 'true' and label like cat || '%' and label <> new.label;
  if other >= 1 then raise exception 'wb_daily_limit'; end if;
  return new;
end $$;

drop trigger if exists note_orders_wb_daily on public.note_orders;
create trigger note_orders_wb_daily before insert on public.note_orders
  for each row when (new.kind = 'wb') execute function public.note_orders_wb_daily();

-- 집계: select query->>'mat' mat, count(distinct user_id) from note_orders where kind = 'acad' group by 1;
