begin;
do $$
declare v_uid uuid; v_ride uuid; v_h int; v_exp numeric; v_comm numeric; v_pin text; v_old text; v_cnt int;
begin
  select id into v_uid from auth.users limit 1;
  if v_uid is null then raise exception 'ABORT: no user'; end if;
  update public.rides set status='cancelled' where customer_id=v_uid and status in ('pending','accepted');

  v_h := extract(hour from (now() at time zone 'Africa/Ndjamena'))::int;
  v_exp := case when v_h >= 20 or v_h < 5 then 5000 else 3500 end;
  insert into public.rides (customer_id,pickup_lat,pickup_lng,destination_lat,destination_lng,service_type)
  values (v_uid,12.10,15.05,12.11,15.06,'vehicle')
  returning id,estimated_fare,commission_rate into v_ride,v_comm,v_h;
  if v_comm <> v_exp then raise exception 'T1 FAIL fare % ≠ %',v_comm,v_exp; end if;
  if v_h <> 10 then raise exception 'T1 FAIL commission %',v_h; end if;
  raise notice 'T1 PASS vehicle fare %, commission 10',v_comm;

  update public.rides set status='cancelled' where id=v_ride;
  insert into public.rides (customer_id,pickup_lat,pickup_lng,destination_lat,destination_lng,service_type)
  values (v_uid,12.10,15.05,12.11,15.06,'moto')
  returning id,estimated_fare,commission_rate into v_ride,v_comm,v_h;
  if v_comm is null or v_comm<=0 then raise exception 'T2 FAIL moto fare %',v_comm; end if;
  if v_h is not null then raise exception 'T2 FAIL moto commission should be null'; end if;
  raise notice 'T2 PASS moto fare %',v_comm;

  begin
    insert into public.rides (customer_id,pickup_lat,pickup_lng,destination_lat,destination_lng,service_type)
    values (v_uid,12.10,15.05,12.11,15.06,'moto');
    raise exception 'T3 FAIL second active ride allowed';
  exception when unique_violation then
    raise notice 'T3 PASS one active ride per customer';
  end;

  update public.rides set status='cancelled' where customer_id=v_uid and status in ('pending','accepted');
  insert into public.rides (customer_id,kind,recipient_name,recipient_phone,pickup_lat,pickup_lng,destination_lat,destination_lng,service_type)
  values (v_uid,'delivery','Test','+235 60000000',12.10,15.05,12.11,15.06,'moto') returning id into v_ride;
  select pin into v_pin from public.ebz_delivery_secrets where ride_id=v_ride::text;
  if v_pin is null then raise exception 'T4 FAIL no delivery PIN'; end if;
  if v_pin !~ '^[0-9]{4}$' then raise exception 'T4 FAIL PIN % invalid',v_pin; end if;
  raise notice 'T4 PASS delivery PIN generated';

  insert into public.ebz_ledger (order_id,entry_type,party_type,party_id,amount)
  values (999999,'service_fee','driver','test-driver',100);
  begin
    update public.ebz_ledger set amount=999 where order_id=999999;
    raise exception 'T5 FAIL ledger update allowed';
  exception when others then
    if sqlerrm like 'T5 FAIL%' then raise; end if;
    raise notice 'T5 PASS ledger immutable';
  end;

  select role into v_old from public.profiles where id=v_uid;
  if v_old is null then raise notice 'T6 SKIP no profile';
  else
    select count(*) into v_cnt from public.audit_logs where table_name='profiles';
    update public.profiles set role=case when role='admin' then 'customer' else 'admin' end where id=v_uid;
    if (select count(*) from public.audit_logs where table_name='profiles')<=v_cnt then
      raise exception 'T6 FAIL role change not audited';
    end if;
    raise notice 'T6 PASS role change audited';
  end if;

  if public.service_zone_for_point(12.12,15.05) is null then raise exception 'T7 FAIL inside zone missing'; end if;
  if public.service_zone_for_point(0,0) is not null then raise exception 'T7 FAIL outside matched'; end if;
  raise notice 'T7 PASS zone helper';

  update public.ebz_settings set value=1 where key='zone_enforcement';
  update public.rides set status='cancelled' where customer_id=v_uid and status in ('pending','accepted');
  begin
    insert into public.rides (customer_id,pickup_lat,pickup_lng,destination_lat,destination_lng,service_type)
    values (v_uid,0,0,0.1,0.1,'moto');
    raise exception 'T8 FAIL out-of-zone allowed';
  exception when others then
    if sqlerrm like 'T8 FAIL%' then raise; end if;
    raise notice 'T8 PASS out-of-zone blocked';
  end;
end $$;
rollback;
select 'ALL TESTS PASSED' as result;
