-- 나눌 때가 됐는지: 이번 주 게임별·플랫폼별 사람 수 (한 게임에서 플랫폼마다 100명이 넘으면 '우리 스토어' 탭 검토)
select game, coalesce(src, '옛 버전') as platform, count(distinct player_id) as people, count(*) as plays, round(avg(cont), 1) as avg_cont
from public.pung_plays where at >= date_trunc('week', now() at time zone 'Asia/Seoul') at time zone 'Asia/Seoul' group by 1, 2 order by 1, 3 desc;
