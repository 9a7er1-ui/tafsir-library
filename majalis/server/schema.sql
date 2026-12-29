-- مساحة مزامنة «مجالس»: مكتبة واحدة، لا تُفتح إلا برمز الربط (يُحفظ مُجزَّأً لا نصًّا).
create table if not exists majalis_space(one boolean primary key default true check(one),code text not null);
create table if not exists majalis_records(key text primary key,rev bigint not null,body jsonb not null);
create table if not exists majalis_parts(file text,n int,total int not null,type text not null,data bytea not null,primary key(file,n));
alter table majalis_space enable row level security;
alter table majalis_records enable row level security;
alter table majalis_parts enable row level security;
revoke all on majalis_space,majalis_records,majalis_parts from public,anon,authenticated;

create or replace function majalis_hash(c text) returns text language sql immutable set search_path=pg_catalog as $$select encode(sha256(convert_to(c,'UTF8')),'hex')$$;
create or replace function majalis_auth(c text) returns void language plpgsql stable security definer set search_path=public as $$
begin if c is null or not exists(select 1 from majalis_space where code=majalis_hash(c)) then raise exception 'bad_code'; end if; end$$;
create or replace function majalis_claim(p_code text) returns boolean language plpgsql security definer set search_path=public as $$
begin if length(p_code)<20 then raise exception 'bad_code'; end if;
 insert into majalis_space(code) values(majalis_hash(p_code)) on conflict do nothing;
 return exists(select 1 from majalis_space where code=majalis_hash(p_code)); end$$;
create or replace function majalis_rotate(p_code text,p_new text) returns boolean language plpgsql security definer set search_path=public as $$
begin perform majalis_auth(p_code); if length(p_new)<20 then raise exception 'bad_code'; end if;
 update majalis_space set code=majalis_hash(p_new) where one; return true; end$$;
create or replace function majalis_list(p_code text) returns jsonb language plpgsql security definer set search_path=public as $$
begin perform majalis_auth(p_code); return (select coalesce(jsonb_agg(jsonb_build_array(key,rev)),'[]') from majalis_records); end$$;
create or replace function majalis_get(p_code text,p_key text) returns jsonb language plpgsql security definer set search_path=public as $$
begin perform majalis_auth(p_code); return (select body from majalis_records where key=p_key); end$$;
-- لا يُقبل الحفظ إلا فوق النسخة التي رآها الجهاز، فلا يمحو جهازٌ تعديل غيره.
create or replace function majalis_put(p_code text,p_key text,p_base bigint,p_rev bigint,p_body jsonb) returns boolean language plpgsql security definer set search_path=public as $$
declare c int; begin perform majalis_auth(p_code);
 if p_base=0 then insert into majalis_records values(p_key,p_rev,p_body) on conflict do nothing;
 else update majalis_records set rev=p_rev,body=p_body where key=p_key and rev=p_base; end if;
 get diagnostics c=row_count; return c=1; end$$;
create or replace function majalis_files(p_code text) returns jsonb language plpgsql security definer set search_path=public as $$
begin perform majalis_auth(p_code); return (select coalesce(jsonb_agg(file),'[]') from (select file from majalis_parts group by file having count(*)=max(total)) x); end$$;
create or replace function majalis_parts(p_code text,p_file text) returns jsonb language plpgsql security definer set search_path=public as $$
begin perform majalis_auth(p_code); return (select coalesce(jsonb_agg(n),'[]') from majalis_parts where file=p_file); end$$;
create or replace function majalis_part_put(p_code text,p_file text,p_n int,p_total int,p_type text,p_data text) returns boolean language plpgsql security definer set search_path=public as $$
begin perform majalis_auth(p_code); insert into majalis_parts values(p_file,p_n,p_total,p_type,decode(p_data,'base64')) on conflict do nothing; return true; end$$;
create or replace function majalis_part_get(p_code text,p_file text,p_n int) returns jsonb language plpgsql security definer set search_path=public as $$
begin perform majalis_auth(p_code); return (select jsonb_build_object('total',total,'type',type,'data',encode(data,'base64')) from majalis_parts where file=p_file and n=p_n); end$$;
revoke execute on function majalis_hash(text),majalis_auth(text) from public,anon,authenticated;
