-- 문법 워크북 받기(kind 'wb', 하루 2개, 함수 note-request workbook())도 분석노트처럼 열기 링크(/get/?t=)로 보내려고 kind 'wb' 추가 (2026-11-29 원장님)
alter table public.note_orders drop constraint note_orders_kind_check;
alter table public.note_orders add constraint note_orders_kind_check check (kind = any (array['moe','book','etc','wb']));
