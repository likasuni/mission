-- 순차 단어학습 받기 (kind 'seq', 2026-12-06 원장님): 모의고사 회차별 '18→45번 순차 단어학습 + 파트별 테스트' PDF 를 카카오 회원 하루 1개 카톡으로.
-- note_orders 한 줄(status 'sent', label '<연도>년 <월>월 고<학년> 순차 단어학습', query {y, m, g}). 같은 회차를 그날 다시 받는 건 세지 않아요.
-- 함수 note-request(seqWords())도 먼저 확인하지만, 동시에 두 번 눌러도 뚫리지 않게 DB 트리거가 최종으로 막아요.

alter table public.note_orders drop constraint note_orders_kind_check;
alter table public.note_orders add constraint note_orders_kind_check check (kind = any (array['moe','book','etc','wb','acad','seq']));

create or replace function public.note_orders_seq_daily() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  day_start timestamptz := date_trunc('day', now() at time zone 'Asia/Seoul') at time zone 'Asia/Seoul';
  other int;
begin
  if new.kind <> 'seq' or new.status <> 'sent' then return new; end if;
  perform pg_advisory_xact_lock(hashtext('seq:' || new.user_id::text));
  select count(distinct label) into other from public.note_orders
   where user_id = new.user_id and kind = 'seq' and status = 'sent' and created_at >= day_start and label <> new.label;
  if other >= 1 then raise exception 'seq_daily_limit'; end if;
  return new;
end $$;

drop trigger if exists note_orders_seq_daily on public.note_orders;
create trigger note_orders_seq_daily before insert on public.note_orders
  for each row when (new.kind = 'seq') execute function public.note_orders_seq_daily();

-- 집계: select label, count(distinct user_id) from note_orders where kind = 'seq' group by 1 order by 2 desc;
