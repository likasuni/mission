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

-- 집계: select query->>'mat' mat, count(distinct user_id) from note_orders where kind = 'acad' group by 1;
