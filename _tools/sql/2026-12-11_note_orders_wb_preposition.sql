-- 전치사 워크북 PDF 받기 (2026-12-11 원장님): kind 'wb' 그대로, 파일 이름 '전치사_…' → label '전치사 워크북 …'.
-- 문법·어휘·번역·전치사를 따로 하루 1개씩.
create or replace function public.note_orders_wb_daily() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  day_start timestamptz := date_trunc('day', now() at time zone 'Asia/Seoul') at time zone 'Asia/Seoul';
  cat text := case when new.label like '어휘 워크북%' then '어휘 워크북'
                   when new.label like '번역 워크북%' then '번역 워크북'
                   when new.label like '전치사 워크북%' then '전치사 워크북' else '문법 워크북' end;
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
