-- RANKFAIR_1231 되돌리기: 함수만 옛것으로(기록 칸 src·cont 는 남김. 옛 앱·새 앱 모두 됨: 새 앱은 404 때 옛 방식으로 보냄)
begin;
drop function public.pung_submit2(uuid, text, text, bigint, uuid, text, integer);
create function public.pung_submit2(p_id uuid, p_secret text, p_game text, p_score bigint, p_run uuid)
 returns json language plpgsql security definer set search_path to ''
as $function$
declare p public.pung_players; g public.pung_games; s public.pung_scores; hk bigint; wk date; why text;
        is_best boolean := false; is_week boolean := false; t0 timestamptz; dur numeric;
begin
  p := public.pung_auth(p_id, p_secret);
  select * into g from public.pung_games where id = p_game;
  if g.id is null then return json_build_object('error','game'); end if;
  if p.banned then return json_build_object('ok', false); end if;
  hk := floor(extract(epoch from now()) / 3600);
  if p.hour_key = hk and p.hour_count >= 120 then return json_build_object('error','rate'); end if;
  update public.pung_players set hour_count = case when hour_key = hk then hour_count + 1 else 1 end, hour_key = hk where id = p_id;
  select * into s from public.pung_scores where player_id = p_id and game = p_game;
  if s.player_id is not null and s.last_at > now() - make_interval(secs => g.min_gap_sec) then return json_build_object('error','rate'); end if;

  update public.pung_runs set used_at = now()
   where id = p_run and used_at is null and issued_at > now() - interval '1 day'
   returning issued_at into t0;
  dur := case when t0 is null then 0 else extract(epoch from (now() - t0)) end;

  if p_score is null or p_score <= 0 then why := 'neg';
  elsif t0 is null then why := 'run';
  elsif p_score > g.max_score then why := 'max';
  elsif p_score > 200 + g.max_per_sec * dur then why := 'speed';
  end if;
  if why is not null then
    insert into public.pung_rejects (player_id, game, score, reason) values (p_id, p_game, p_score, why);
    return json_build_object('ok', false);
  end if;

  insert into public.pung_plays (player_id, game, score, dur_s) values (p_id, p_game, p_score, round(dur, 1));
  wk := date_trunc('week', now() at time zone 'Asia/Seoul')::date;
  if s.player_id is null then
    insert into public.pung_scores (player_id, game, best, week_start, week_best, plays) values (p_id, p_game, p_score, wk, p_score, 1);
    is_best := true; is_week := true;
  else
    is_best := p_score > s.best;
    is_week := s.week_start <> wk or p_score > s.week_best;
    update public.pung_scores set
      plays = plays + 1, last_at = now(),
      best = greatest(best, p_score), best_at = case when p_score > best then now() else best_at end,
      week_best = case when week_start <> wk then p_score else greatest(week_best, p_score) end,
      week_at = case when week_start <> wk or p_score > week_best then now() else week_at end,
      week_start = wk
    where player_id = p_id and game = p_game;
  end if;
  return json_build_object('ok', true, 'best', is_best, 'week', is_week);
end $function$;
revoke all on function public.pung_submit2(uuid, text, text, bigint, uuid) from public;
grant execute on function public.pung_submit2(uuid, text, text, bigint, uuid) to anon, authenticated, service_role;
notify pgrst, 'reload schema';
commit;
