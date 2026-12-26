"""초대 링크 게임별 페이지(INVLINK_V2). i/index.html(모험)을 고친 뒤 다시 돌리면 게임별 페이지에도 반영됨.
카톡 미리보기에 그 게임 이름·그림이 나오도록 게임마다 따로 둠. 사용(저장소 최상위): python3 i/_tools/make.py"""
import os
G = {'blockpung': ('블락풍', 'Block Poong', '블락풍'), 'dessertpung': ('디저트풍', 'Dessert Poong', '디저트풍'),
     'hapchyeoten': ('텐풍', 'Ten Poong', '텐풍'), 'stonetower': ('소원 돌탑', 'Wish Tower', '소원 돌탑'), 'miklpung': ('미끌풍', 'Mikl Poong', '미끌풍')}
src = open('i/index.html', encoding='utf8').read()
for g, (ko, en, _) in G.items():
    s = src
    def rep(a, b):
        global s
        assert a in s, a; s = s.replace(a, b)
    rep("(q.get('g') || 'pungnyeon').replace(/[^a-z0-9]/gi, '')", f"'{g}'")
    rep('친구가 풍년이의 모험에', f'친구가 {ko}에')
    rep('풍년이의 모험 하러 가기', f'{ko} 하러 가기'); rep('alt="풍년이의 모험"', f'alt="{ko}"')
    rep("Poong\\'s Adventure" if "Poong\\'s" in s else "Poong's Adventure", en)
    rep('https://pungnyeon.kr/img/og.jpg', f'https://pungnyeon.kr/img/i/{g}.png')
    rep('og:image:width" content="1200"', 'og:image:width" content="512"'); rep('og:image:height" content="630"', 'og:image:height" content="512"')
    rep('/img/pungnyeon.webp', f'/img/i/{g}.png')
    assert '모험' not in s and 'Adventure' not in s, g
    os.makedirs(f'i/{g}', exist_ok=True); open(f'i/{g}/index.html', 'w', encoding='utf8').write(s); print(g, len(s))
