"""검색용 정적 페이지 묶음:
/growth/<도구>/   성장 계산기 탭 11개를 각각 따로 (차원 카드 · 도안 · 왕실 무기고 · 펫 · 몬스터 도감 …)
/drops/<보스>/    보스 · 오염된 존재 35마리 (레벨 · 위치 · 드롭)
/sim/레전드리/    레전드리 · 초월자 얻는 법 (합성 12% · 마일리지 15 · 평균 횟수)
/faq/용어/        템빨 용어 사전
틀은 각 화면의 /<view>/index.html, 위쪽에 정적 카드를 끼워 넣는다. sitemap.xml 에도 추가."""
import json, os, re, sys, html, datetime
from urllib.parse import quote

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
BASE = 'https://tempalnote.com'
SRC = '/home/claude/tempal/'
G = json.load(open(SRC + 'data/growth.json', encoding='utf-8'))
D = json.load(open(SRC + 'data/drops.json', encoding='utf-8'))
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date()
e = lambda x: html.escape(str(x if x is not None else ''), quote=True)
CSS = ('<style>.hqs{border:1px solid var(--gold);border-radius:16px;background:#0d1626;padding:16px 16px 12px;margin:0 0 16px;line-height:1.7}'
       '.hqs h2{margin:16px 0 8px;font-size:18px}.hqs .bc{font-size:12.5px;color:var(--mute);margin:0 0 8px}.hqs .bc a{color:inherit}'
       '.hqs table{width:100%;border-collapse:collapse;font-size:13.5px;margin:6px 0}.hqs th,.hqs td{border-bottom:1px solid var(--line2);padding:6px;text-align:left;vertical-align:top}'
       '.hqs th{color:var(--mute)}.hqs .tw{overflow-x:auto}.hqs ul{padding-left:20px;margin:4px 0 8px}.hqs .note{font-size:12.5px;color:var(--mute)}'
       '.hqs .rel{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}.hqs .rel a{font-size:12.5px;padding:4px 10px;border-radius:12px;border:1px solid var(--line2);text-decoration:none}'
       '.hqs .act{margin:10px 0 2px;font-weight:800}</style>')
urls = []


def slug(s):
    return re.sub(r'[\s/·:,()\[\]「」<>?#%&"\']+', '-', s.strip()).strip('-')


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + quote(u)} for i, (n, u) in enumerate(items)]}


TPLS = {}


def page(view, anc, path, title, desc, card, ld, pre=''):
    if view not in TPLS:
        TPLS[view] = open(os.path.join(OUT, view, 'index.html'), encoding='utf-8').read()
    s = TPLS[view]
    url = BASE + quote(path)
    s = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', s, count=1)
    s = s.replace('</head>', CSS + (f'<script>{pre}</script>' if pre else '') + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></head>', 1)
    assert anc in s, (view, 'anchor')
    s = s.replace(anc, card + anc.replace('<h1 class="gt">', '<h2 class="gt" style="font-size:22px">').replace('</h1>', '</h2>'), 1)
    d = os.path.join(OUT, path.strip('/'))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)
    urls.append(url)


def tbl(head, rows):
    return '<div class="tw"><table><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div>'


ST = G['st']


def sv(i, v):
    s = ST[i]
    return (f'{v / 100:.2f}'.rstrip('0').rstrip('.') + '%') if s[1] else (('+' if v > 0 else '') + f'{v:,}')


def stx(a):
    return ' · '.join(f'{e(ST[x[0]][0])} {sv(x[0], x[1])}' for x in a)


# ---------- 성장 탭 11개 ----------
GA = '<div class="ph"><span class="med lg"><svg><use href="#i-calc"/></svg></span><h1 class="gt">성장 계산기 · 성장 도감</h1></div>'
TABS = [('og', '오버기어드 슬롯'), ('sk', '스킬 강화'), ('pt', '잠재력'), ('wm', '무기 개조'), ('gh', '갓 핸드'), ('dc', '차원 카드'), ('bp', '도안'), ('ar', '왕실 무기고'), ('pet', '펫'), ('mg', '몬스터 도감 성장'), ('ul', '콘텐츠 해금')]
gl = lambda t: '/growth/' + slug(t) + '/'
nav = '<div class="rel">' + ''.join(f'<a href="{e(quote(gl(n)))}">{e(n)}</a>' for _, n in TABS) + '</div>'
GP = {}
# 오버기어드 슬롯
GP['og'] = ('템빨 오버기어드 슬롯 18칸 — 해금 순서 · 레벨별 파브라늄 · 골드 비용',
            '템빨 오버기어드 슬롯 18칸(무기 · 방어구 · 장신구 · 성배 · 나침반 · 보옥 · 펜던트 · 방패 · 성검)의 해금 조건과 레벨별 파브라늄 · 골드 비용, 목표 레벨까지 평균 비용 계산기.',
            '<p>장비 부위마다 슬롯을 올리면 장비를 바꿔도 능력치가 남아요. 일부 슬롯은 앞 슬롯을 일정 레벨까지 올려야 열려요.</p>'
            + tbl(['슬롯', '열리는 조건'], [[e(x[0]), (f'{e(x[1])} 슬롯 {x[2]}레벨' if x[1] else '처음부터')] for x in G['og']]))
# 스킬 강화
sk = G['sk']
rows = []
for w in ['대검', '활', '지팡이', '바이블']:
    for gname in ['노멀', '레어', '에픽', '유니크']:
        L = [x for x in sk if x[1] == w and x[2] == gname]
        if L: rows.append([w, gname, ' · '.join(e(x[0]) for x in L)])
skr = G['skr']
srow = [[f'+{r[0] - 1} → +{r[0]}', f'{r[1]:,}', f'{r[2]}%', f'{r[3]}%', f'{r[4]}%'] for r in skr['2']['s']]
GP['sk'] = (f'템빨 스킬 강화 확률 · 무기 스킬 {len(sk)}개 — 스킬 비급서 비용 · 단계별 효과',
            f'템빨 오버기어드 무기 스킬 {len(sk)}개(대검 · 활 · 지팡이 · 바이블 노멀~유니크)의 강화 단계별 효과와 스킬 비급서 강화 확률 · 비용(성공 · 유지 · 하락), 목표 단계까지 평균 비용.',
            '<h2>무기 스킬 목록</h2>' + tbl(['무기', '등급', '스킬'], rows)
            + f'<h2>강화 확률 ({e(skr["2"]["m"])} 기준)</h2>' + tbl(['단계', '비용(골드)', '성공', '유지', '하락'], srow)
            + '<p class="note">등급이 높은 스킬일수록 같은 단계도 비급서 등급과 비용이 올라가요. 아래 계산기에서 스킬을 고르면 단계별 효과와 평균 비용이 나와요.</p>')
# 잠재력
GP['pt'] = ('템빨 잠재력 — 인내(Lv.45) · 성찰(Lv.65) 보드 칸 개방 비용 · 능력치 확률 · 결속',
            '템빨 오버기어드 잠재력 보드 2개(인내 Lv.45 · 성찰 Lv.65)의 칸별 개방 비용, 칸마다 붙는 능력치와 확률, 결속 효과를 정리하고 원하는 능력치까지 평균 비용을 계산해요.',
            '<p>잠재력은 <b>인내</b>(Lv.45)와 <b>성찰</b>(Lv.65) 두 보드가 있어요. 칸을 열 때 결속석 · 골드가 들고, 칸마다 능력치가 확률로 정해져요. 이웃 칸 조합으로 결속 효과가 켜져요.</p>'
            + tbl(['보드', '열리는 레벨'], [[e(x[0]), f'Lv.{x[1]}'] for x in G['pt']]))
# 무기 개조
wm = G['wm']
GP['wm'] = (f'템빨 무기 개조 — 개조 가능한 무기 {len(wm)}종 · 부위별 효과 · 파브라늄 비용',
            f'템빨 오버기어드 무기 개조 가능한 무기 {len(wm)}종(유니크 · 에픽)과 개조 부위별 효과 · 강화 조건 · 파브라늄 비용 정리.',
            tbl(['무기', '등급', '계열'], [[e(w[0][0][0]), e(w[0][0][1]), e(w[0][0][2])] for w in wm]))
# 갓 핸드
gh = G['gh']
grows = []
for t in ['공격형', '방어형', '보조형']:
    for g_ in ['레전드리', '유니크', '에픽', '레어', '노멀']:
        L = [x[0] for x in gh if x[1] == t and x[2] == g_]
        if L: grows.append([t, g_, ' · '.join(e(n) for n in L)])
dr = G['ghdraw']
GP['gh'] = (f'템빨 갓 핸드 {len(gh)}종 · 마스터리 — 합성 확률 · 재소환 비용',
            f'템빨 오버기어드 갓 핸드 메모리 {len(gh)}종(공격형 · 방어형 · 보조형)과 마스터리 단계 효과, 등급별 합성 확률(유니크 → 레전드리 12%), 마일리지 확정, 재소환 다이아 비용.',
            tbl(['형태', '등급', '메모리'], grows)
            + '<h2>합성 확률 (포인트 4개 → 다음 등급)</h2>' + tbl(['합성', '결과'], [['노멀 4개', '노멀 70% · 레어 30%'], ['레어 4개', '레어 78% · 에픽 22%'], ['에픽 4개', '에픽 84% · 유니크 16%'], ['유니크 4개', '유니크 88% · 레전드리 12%'], ['마일리지 15', '레전드리 확정']])
            + '<p class="note">재소환: 유니크 300 → 600 → 900 → 1,200 → 1,500 다이아, 레전드리 4,000 → 20,000 다이아(1~5회째).</p>')
# 차원 카드
dc = G['dc']
GP['dc'] = (f'템빨 차원 카드 {len(dc)}종 — 카드 효과 · 레벨별 장착 효과 · 보유 점수 보상',
            f'템빨 오버기어드 차원 카드 {len(dc)}종(레전드리 · 유니크 · 에픽 · 레어 · 노멀)의 효과와 카드 레벨별 장착 효과, 보유 점수 구간 보상(장착 슬롯 증가 포함)을 계산해요.',
            tbl(['카드', '등급', '점수', '효과'], [[e(x[0]), e(x[1]), x[2], e(x[5])] for x in dc])
            + '<h2>보유 점수 보상</h2>' + tbl(['점수', '보상'], [[f'{x[0]:,}', e(x[2]) if x[2] else stx(x[1])] for x in G['dcx']]))
# 도안
bp = G['bp']
brow = []
for g_, names, steps in bp:
    brow.append([e(g_), ' · '.join(e(n.replace('[도안] ', '')) for n in names), ' / '.join(f'{c}개: {stx(a)}' for c, a in steps)])
GP['bp'] = ('템빨 도안 등록 보상 — 등급별 도안 목록 · 등록 개수별 능력치',
            '템빨 오버기어드 도안 등록 보상: 노멀 · 레어 · 에픽 · 유니크 · 레전드리 등급별 도안 목록과 등록 개수마다 붙는 능력치. 등록 체크하면 켜진 능력치와 다음 보상까지 개수를 알려 줘요.',
            tbl(['등급', '도안', '등록 보상'], brow))
# 왕실 무기고
ar = G['ar']
arow = []
for g_ in ['유니크', '에픽', '레어', '노멀']:
    r = ar['rules']['1'].get(g_)
    if not r: continue
    arow.append([e(g_), ' · '.join(f'+{x[0]} {x[1]}% → {x[2]:,}' + (f' ({e(x[3])} {x[4]})' if x[3] else '') for x in r)])
GP['ar'] = ('템빨 왕실 무기고 납품 — 강화 단계별 납품 확률 · 템빨 코인 보상 · 누적 보상',
            '템빨 오버기어드 왕실 무기고 납품: 장비 등급 · 강화 단계(+6 ~ +12)별 납품 성공 확률과 템빨 코인 보상, 누적 납품 단계 보상. +5 이상 안 쓰는 장비 처리(12/2부터 100% 성공)법.',
            '<p><b>12/2 패치로 납품 조건이 +6 → +5, 납품 성공 100%로 바뀌었어요.</b> 아래 확률표는 바뀌기 전 기준이에요. 왕실 무기고는 메인 3-1 「영주 알현」 뒤에 열려요. +5 이상 장비를 납품하면 템빨 코인을 받아요. 등급 · 강화 단계마다 납품 성공 확률과 코인이 달라요(아래는 무기 기준, 「강화 단계 성공 확률 → 코인」, 실패하면 괄호 안 재료).</p>'
            + tbl(['등급', '단계별 확률 → 템빨 코인'], arow)
            + '<h2>누적 납품 보상</h2>' + tbl(['무기고 레벨', '누적 점수', '보상'], [[f'Lv.{x[0]}', f'{x[1]:,}', ' · '.join(f'{e(a)} {b:,}' for a, b in x[2])] for x in ar['ms'][:10]]))
# 펫
pet = G['pet']
prow = []
for t in ['동행', '지상 탈것', '비행 탈것']:
    for tier in [3, 2, 1]:
        L = [x[0] for x in pet if x[1] == t and x[2] == tier]
        if L: prow.append([t, f'{tier}단계', ' · '.join(e(n) for n in L)])
GP['pet'] = (f'템빨 펫 {len(pet)}종 — 동행 · 지상 · 비행 탈것 효과 · 도감 보상 · 펫 주얼 {len(G["jewel"])}종',
             f'템빨 오버기어드 펫 {len(pet)}종(동행 · 지상 탈것 · 비행 탈것)의 단계, Lv.1 · 최대 레벨 효과, 도감 보상, 펫 장비 슬롯 모양과 주얼 {len(G["jewel"])}종 효과 비교.',
             tbl(['종류', '단계', '펫'], prow) + '<p class="note">펫 장비(주얼)는 슬롯 모양(사각형 · 오각형 · 육각형)에 맞는 것만 끼울 수 있어요. 같은 등급 4개로 합성해 다음 등급을 노려요.</p>')
# 몬스터 도감 성장
mg = G['mg']
regs = {}
for x in mg:
    regs.setdefault(x[2].split(' ')[0], 0); regs[x[2].split(' ')[0]] += 1
GP['mg'] = (f'템빨 몬스터 도감 성장 {len(mg)}종 — 등록 단계별 필요 데이터 · 보상',
            f'템빨 오버기어드 몬스터 도감 {len(mg)}종의 등록 단계(5 · 10 · 25 · 70 · 200)별 보상과 필요한 몬스터 데이터, 다음 단계까지 남은 개수. 몬스터 도감은 Lv.20에 열려요.',
            '<p>몬스터를 잡으면 「○○ 데이터」가 모이고, 정해진 개수마다 몬스터를 등록해 보상을 받아요. 지역별 몬스터 수:</p>'
            + tbl(['지역', '몬스터'], [[e(k), v] for k, v in regs.items()])
            + '<p class="note">예: ' + e(mg[0][0]) + ' — ' + ' · '.join(f'{s[1]}개 {e(s[2])} {s[3]:,}' for s in mg[0][3]) + '</p>')
# 콘텐츠 해금
GP['ul'] = ('템빨 콘텐츠 해금 — 길드 · 거래소 · 던전 · 차원 · 잠재력 여는 조건',
            '템빨 오버기어드 콘텐츠 해금 조건 총정리: 레벨로 열리는 것(몬스터 도감 20 · 비접속 30 · 길드 · 거래소 32 · 던전 35 · 잠재력 45)과 메인 퀘스트로 열리는 것(제작 · 분해 · 미션 · 왕실 무기고 · 차원의 문).',
            tbl(['콘텐츠', '열리는 조건'], [[e(a), e(b)] for a, b in G['ul']]))
for t, name in TABS:
    title, desc, body = GP[t]
    path = gl(name)
    card = (f'<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/growth/">성장 계산기</a> › {e(name)}</p>'
            f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">{e(title.split(" — ")[0])}</h1>{body}'
            f'<p class="act">↓ 아래 계산기에서 바로 {e(name)} 계산 (탭이 열려 있어요)</p>{nav}</div>')
    page('growth', GA, path, title, desc, card, [crumbs([('대장간노트', '/'), ('성장 계산기', '/growth/'), (name, path)])], f'window.GTAB="{t}"')

# ---------- 보스 35 ----------
DA = '<div class="ph"><span class="med lg"><svg><use href="#i-raid"/></svg></span><h1 class="gt">드롭 찾기 · 보스 · 사냥터</h1></div>'
IT = D['items']
RK = {'레전드리': 0, '유니크': 1, '에픽': 2, '레어': 3, '노멀': 4}
bl = lambda b: '/drops/' + slug(b[0]) + '/'
for b in D['bosses']:
    name, typ, lv, ttl, king, ground, drops, dim = b[:8]
    its = sorted({i for i in drops if i < len(IT)}, key=lambda i: (RK.get(IT[i][1], 9), IT[i][0]))
    top = [IT[i] for i in its if IT[i][1] in ('레전드리', '유니크', '에픽')]
    rows = [[e(IT[i][0]), e(IT[i][1]), e(IT[i][2])] for i in its]
    dimr = [[e(IT[i][0]), e(IT[i][1]), e(IT[i][2])] for i in dim if i < len(IT)]
    same = [x for x in D['bosses'] if x[1] == typ and x is not b]
    title = f'템빨 {name} — {typ} Lv.{lv} 위치({ground}) · 드롭 아이템 {len(its)}종' + (f' · {top[0][0]}' if top else '')
    desc = (f'템빨 오버기어드 {typ} {name}(Lv.{lv}) 위치는 {king} {ground}. 드롭 {len(its)}종'
            + (': ' + ', '.join(x[0] for x in top[:4]) if top else '') + (f'. 차원 전용 드롭 {len(dimr)}종' if dimr else '') + '. 보스 타이머로 다음 출현까지 확인.')
    card = (f'<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/drops/">보스 드롭</a> › {e(name)}</p>'
            f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">{e(name)} 드롭 · 위치</h1>'
            f'<p><b>{e(typ)}</b> · Lv.{lv}' + (f' · 「{e(ttl)}」' if ttl else '') + f' · 위치 <b>{e(king)} {e(ground)}</b></p>'
            + f'<h2>드롭 아이템 {len(its)}종</h2>' + tbl(['아이템', '등급', '분류'], rows)
            + (f'<h2>차원에서만 나오는 드롭</h2>' + tbl(['아이템', '등급', '분류'], dimr) if dimr else '')
            + f'<p class="act"><a href="/timer/">⏰ 보스 타이머 (같은 서버 처치 공유) →</a>　<a href="/map/">🗺 월드맵 →</a></p>'
            + f'<p class="note" style="margin:8px 0 4px">다른 {e(typ)}</p><div class="rel">' + ''.join(f'<a href="{e(quote(bl(x)))}">{e(x[0])} Lv.{x[2]}</a>' for x in same) + '</div></div>')
    faq = [{"@type": "Question", "name": f'템빨 {name} 위치는?', "acceptedAnswer": {"@type": "Answer", "text": f'{king} {ground} (Lv.{lv} {typ})'}}]
    if top: faq.append({"@type": "Question", "name": f'{name} 드롭템은?', "acceptedAnswer": {"@type": "Answer", "text": ', '.join(f'{x[0]}({x[1]})' for x in top[:8])}})
    page('drops', DA, bl(b), title, desc, card, [crumbs([('대장간노트', '/'), ('보스 드롭', '/drops/'), (name, bl(b))]), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}],
         'window.DROPB=' + json.dumps(name, ensure_ascii=False))

# ---------- 레전드리 · 초월자 ----------
SA = '<div class="ph"><span class="med lg"><svg><use href="#i-anvil"/></svg></span><h1 class="gt">강화 · 소환 시뮬레이터</h1></div>'
card = ('<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/sim/">시뮬레이터</a> › 레전드리 · 초월자</p>'
        '<h1 class="gt" style="font-size:24px;margin:0 0 6px">템빨 레전드리 · 초월자 얻는 법</h1>'
        '<h2>1. 소환으로는 거의 안 나와요</h2><p>일반 클래스 소환권에는 레전드리가 아예 없고, 고급 클래스 소환권도 레전드리 4종 합계 <b>0.000036%</b>(종류마다 0.000009%)예요. 소환에는 천장이 없어요.</p>'
        '<h2>2. 진짜 길은 유니크 합성</h2><ul><li>이미 가진 유니크가 또 나오면 <b>유니크 포인트</b>로 바뀌어요.</li><li>포인트 <b>4개</b>로 합성 1회 → <b>12%</b>로 레전드리.</li>'
        '<li>실패하면 유니크 1장이 돌아오고 <b>마일리지 +1</b>. 마일리지 <b>15</b>면 레전드리 <b>확정</b>(합성의 천장).</li></ul>'
        '<h2>3. 숫자로 보면</h2>' + tbl(['목표', '평균'], [['첫 레전드리', '합성 7.1회 (최악이어도 15회 안)'], ['계속 돌릴 때', '5.6회에 1개꼴 (마일리지 포함)'], ['레전드리 4종 모두 → 초월자', '평균 약 48회 · 절반은 44회 안 · 10명 중 1명은 81회 넘게'], ['첫 레전드리에 드는 유니크 포인트', '약 28개 (돌아온 유니크를 다시 쓰면 약 22개)']])
        + '<h2>4. 초월자</h2><p>레전드리 4종(대검 서사시의 마검사 · 활 궁성 · 지팡이 지공 · 바이블 교황)을 모두 모아 융합하면 최종 클래스 <b>초월자</b>가 열려요(공격 속도 70% · 시전 속도 50% · 4종 스킬 전부). 같은 레전드리가 또 나올 수 있어서 4종을 다 모으는 데 오래 걸려요.</p>'
        '<p class="act">↓ 아래 「레전드리」 탭에서 합성을 직접 돌려 보세요 · <a href="/weapons/%EC%B6%94%EC%B2%9C/">직업 추천 · 클래스 티어 →</a></p></div>')
faq = [{"@type": "Question", "name": "템빨 레전드리 천장은?", "acceptedAnswer": {"@type": "Answer", "text": "소환에는 천장이 없고, 유니크 합성에서 실패 15번(마일리지 15)이면 레전드리가 확정이에요."}},
       {"@type": "Question", "name": "템빨 레전드리 확률은?", "acceptedAnswer": {"@type": "Answer", "text": "유니크 합성 1회(포인트 4개) 12%. 고급 클래스 소환권은 레전드리 합계 0.000036%."}},
       {"@type": "Question", "name": "템빨 초월자 되는 법은?", "acceptedAnswer": {"@type": "Answer", "text": "레전드리 클래스 4종(서사시의 마검사 · 궁성 · 지공 · 교황)을 모두 모아 융합해요. 합성으로 평균 약 48회."}}]
page('sim', SA, '/sim/레전드리/', '템빨 레전드리 · 초월자 얻는 법 — 합성 12% · 마일리지 15 천장 · 평균 몇 번?',
     '템빨 오버기어드 레전드리 클래스 얻는 법: 소환 확률 0.000036%, 유니크 합성 12% · 실패 15번이면 확정(천장), 첫 레전드리 평균 7.1회, 초월자까지 평균 48회. 합성 시뮬레이터 포함.',
     card, [crumbs([('대장간노트', '/'), ('시뮬레이터', '/sim/'), ('레전드리 · 초월자', '/sim/레전드리/')]), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}], 'window.SMTAB="leg"')

# ---------- 용어 사전 ----------
FA = '<div class="ph"><span class="med lg"><svg><use href="#i-guide"/></svg></span><h1 class="gt">자주 묻는 질문</h1></div>'
TERMS = [
 ('파브라늄', '장비 성장의 기본 재료. 강화에 실패하거나 장비를 분해하면 얻고, 오버기어드 슬롯 · 무기 개조에 써요.', '/growth/%EC%98%A4%EB%B2%84%EA%B8%B0%EC%96%B4%EB%93%9C-%EC%8A%AC%EB%A1%AF/'),
 ('오버기어드 (슬롯)', '장비 부위마다 올리는 슬롯 성장. 장비를 바꿔도 슬롯 능력치는 남아요. 18칸.', '/growth/%EC%98%A4%EB%B2%84%EA%B8%B0%EC%96%B4%EB%93%9C-%EC%8A%AC%EB%A1%AF/'),
 ('오버클럭 · 코어 점수', '오버기어드 슬롯을 올려 쌓이는 코어 점수 구간마다 받는 보상과 전투 효과.', '/gear/'),
 ('시그니처 장비', '제작으로 만드는 대표 장비. +7까지 강화가 100%라 안정적으로 올릴 수 있어요.', '/prob/'),
 ('축복 강화 · 저주 강화', '축복 강화석은 한 번에 +2가 되거나 단계가 유지될 수 있는 강화. 저주 강화석은 별도 확률표를 써요.', '/prob/'),
 ('갓 핸드 (메모리)', '공격형 · 방어형 · 보조형 슬롯에 끼우는 메모리. 90종, 소환과 합성으로 얻어요.', '/growth/%EA%B0%93-%ED%95%B8%EB%93%9C/'),
 ('마스터리', '갓 핸드 메모리 파워를 쌓아 여는 추가 효과 단계.', '/growth/%EA%B0%93-%ED%95%B8%EB%93%9C/'),
 ('클래스 · 클래스 소환', '무기마다 노멀~레전드리 클래스가 있고, 끼운 클래스로 능력치와 클래스 스킬이 정해져요. 101종.', '/weapons/'),
 ('유니크 포인트 · 마일리지', '중복 유니크가 바뀌는 포인트. 4개로 합성 1회, 실패 15번(마일리지 15)이면 레전드리 확정.', '/sim/%EB%A0%88%EC%A0%84%EB%93%9C%EB%A6%AC/'),
 ('초월자', '레전드리 4종을 모아 융합하면 열리는 최종 클래스.', '/weapons/%EC%B4%88%EC%9B%94%EC%9E%90/'),
 ('데이터 큐브', '지역마다 5개씩 숨은 수집물(총 70개). 아카이브 달성도에 들어가요.', '/archive/'),
 ('아카이브 · 탐험의 증표', '지역 탐사 달성도. 큐브 · 히든 퀘스트를 채우면 보상을 받아요.', '/archive/'),
 ('히든 퀘스트', '메인 퀘스트 진행에 따라 열리는 숨은 퀘스트 156개.', '/hidden/'),
 ('오염된 존재', '사냥터 곳곳에 나오는 필드 엘리트 몬스터(25마리). 좋은 드롭이 있어요.', '/drops/'),
 ('필드 보스', '정해진 시간마다 나오는 큰 보스 6마리(서릿빛 오크 족장 ~ 교황 드레비고).', '/timer/'),
 ('차원 · 차원의 문', '다른 서버(차원)로 넘어가 사냥 · 채광 · 보스를 하는 콘텐츠. 메인 6-15와 히든 「차원: 차원 너머로」 뒤에 열려요.', '/faq/'),
 ('차원 카드', '카드 25종(레전드리 ~ 노멀). 레벨별 장착 효과와 보유 점수 보상이 있어요.', '/growth/%EC%B0%A8%EC%9B%90-%EC%B9%B4%EB%93%9C/'),
 ('왕실 무기고', '+5 이상 장비를 납품하고 템빨 코인을 받는 곳(12/2부터 100% 성공). 메인 3-1 뒤에 열려요.', '/growth/%EC%99%95%EC%8B%A4-%EB%AC%B4%EA%B8%B0%EA%B3%A0/'),
 ('템빨 코인', '왕실 무기고 납품 · 히든 퀘스트 보상으로 얻는 코인.', '/hidden/'),
 ('잠재력 · 결속', 'Lv.45에 열리는 능력치 보드(인내 · 성찰). 이웃 칸 조합으로 결속 효과가 켜져요.', '/growth/%EC%9E%A0%EC%9E%AC%EB%A0%A5/'),
 ('연금 · 감정', '장비에 추가 옵션을 붙이는 것(연금, Lv.35)과 옵션을 확인하는 것(감정).', '/gear/'),
 ('도안', '제작법이 담긴 아이템. 등록하면 등급별로 능력치 보상이 붙어요.', '/growth/%EB%8F%84%EC%95%88/'),
 ('성물 · 유물 · 성배', '추가 장비 부위. 제작 · 상점 교환으로 얻어요.', '/craft/'),
 ('비접속 모드', 'Lv.30부터 게임을 꺼도 하루 최대 12시간 사냥이 이어지는 기능.', '/faq/'),
 ('스케줄 모드', 'Lv.35부터 사냥 · 정비를 예약해 자동으로 돌리는 기능.', '/faq/'),
 ('골렘의 미궁 · 야탄 신전', '시간제 던전(Lv.35 · Lv.45~). 시간 충전석으로 머무는 시간을 늘려요.', '/dungeon/'),
 ('인마대전', '인마대전 몬스터를 잡는 콘텐츠. 매일 숙제 목록에 들어 있어요.', '/homework/'),
 ('프모', '프로모션. 게임사가 방송인에게 지원하는 광고 방송. 서버 목록에 표시해 뒀어요.', '/streamers/'),
 ('쌀먹', '게임 재화를 팔아 현금화하는 플레이. 거래소는 다이아로 사고팔아요.', '/trade/'),
 ('리세마라', '좋은 결과가 나올 때까지 계정을 새로 만들어 다시 뽑는 것.', '/faq/'),
 ('투클 · 다클', '한 컴퓨터에서 게임을 두 개 이상 켜는 것(다중 클라이언트).', '/faq/'),
]
card = ('<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/faq/">자주 묻는 질문</a> › 용어 사전</p>'
        f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">템빨 용어 사전 {len(TERMS)}개</h1><p class="note">처음 하면 헷갈리는 말을 한 줄로 풀고, 자세히 보는 페이지로 이어 줘요.</p>'
        '<dl style="margin:0">' + ''.join(f'<dt style="font-weight:800;margin-top:10px">{e(t)}</dt><dd style="margin:2px 0 0">{e(d)} <a href="{u}">자세히 →</a></dd>' for t, d, u in TERMS) + '</dl></div>')
ld = [crumbs([('대장간노트', '/'), ('자주 묻는 질문', '/faq/'), ('용어 사전', '/faq/용어/')]),
      {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "템빨 용어 사전", "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "description": d} for t, d, _ in TERMS]}]
page('faq', FA, '/faq/용어/', f'템빨 용어 사전 — 파브라늄 · 오버기어드 · 갓 핸드 · 마일리지 · 프모 · 쌀먹 뜻 {len(TERMS)}개',
     '템빨 오버기어드 용어 뜻 정리: 파브라늄, 오버기어드 슬롯, 오버클럭, 시그니처, 축복 강화, 갓 핸드, 마스터리, 유니크 포인트 · 마일리지, 초월자, 데이터 큐브, 차원, 왕실 무기고, 잠재력 · 결속, 프모, 쌀먹, 리세마라, 투클.',
     card, ld)

# 대표 페이지에 링크 (크롤러용)
for view, anc, links in [('growth', GA, [(n, gl(n)) for _, n in TABS]), ('drops', DA, [(b[0], bl(b)) for b in D['bosses']]), ('sim', SA, [('레전드리 · 초월자 얻는 법', '/sim/레전드리/')]), ('faq', FA, [('용어 사전', '/faq/용어/')])]:
    p = os.path.join(OUT, view, 'index.html'); s = open(p, encoding='utf-8').read()
    if 'aria-label="세부 페이지"' not in s:
        blk = '<nav class="hqs" aria-label="세부 페이지" style="padding:10px 14px"><div class="rel">' + ''.join(f'<a href="{e(quote(u))}">{e(n)}</a>' for n, u in links) + '</div></nav>'
        s = s.replace(anc, anc + blk, 1).replace('</head>', CSS + '</head>', 1)
        open(p, 'w', encoding='utf-8').write(s)
sm = os.path.join(OUT, 'sitemap.xml'); t = open(sm, encoding='utf-8').read()
add = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod><priority>0.6</priority></url>\n' for u in urls if f'<loc>{u}</loc>' not in t)
t = t.replace('</urlset>', add + '</urlset>'); open(sm, 'w', encoding='utf-8').write(t)
print('more pages:', len(urls))

# ---------- 사냥터 · 던전 95 ----------
HX = {g[0]: {m[0]: m for m in g[3]} for g in json.load(open(SRC + 'data/huntxp.json', encoding='utf-8'))['g']}
bslug = {slug(b[0]) for b in D['bosses']}
def gpath(g):
    s = slug(g[0])
    return '/drops/' + (s + '-사냥터' if s in bslug else s) + '/'
gp = []
for gi, g in enumerate(D['grounds']):
    name, reg, kind, ms = g[:4]
    if not ms: continue
    lv = [m[1] for m in ms if m[1]]
    lvs = (f'Lv.{min(lv)}' + (f'~{max(lv)}' if max(lv) > min(lv) else '')) if lv else ''
    com = set(ms[0][2])
    for m in ms[1:]: com &= set(m[2])
    comD = set(ms[0][3])
    for m in ms[1:]: comD &= set(m[3])
    key = lambda i: (RK.get(IT[i][1], 9), IT[i][0])
    comL = sorted((i for i in com if i < len(IT)), key=key)
    top = [IT[i] for i in comL if IT[i][1] in ('레전드리', '유니크', '에픽')]
    xp = HX.get(name, {})
    mrows = []
    for m in sorted(ms, key=lambda m: m[1] or 0):
        ex = sorted((i for i in m[2] if i not in com and i < len(IT)), key=key)
        x = xp.get(m[0])
        mrows.append([e(m[0]), m[1] or '', (f'{x[2]:,}' if x else ''), ' · '.join(e(IT[i][0]) for i in ex[:8]) + (f' 외 {len(ex) - 8}' if len(ex) > 8 else '') or '—'])
    kt = '던전' if kind == 'dungeon' else '사냥터'
    same = [x for x in D['grounds'] if x[1] == reg and x is not g and x[3]]
    title = f'템빨 {name} — {reg} {kt} {lvs} · 몬스터 {len(ms)}종 · 드롭 · 경험치'
    desc = (f'템빨 오버기어드 {reg} {name}({kt}, {lvs}) 몬스터 {len(ms)}종의 레벨 · 경험치와 드롭. 모든 몬스터 공통 전리품 {len(comL)}종'
            + (': ' + ', '.join(x[0] for x in top[:4]) if top else '') + ', 몬스터마다 따로 나오는 아이템까지.')
    card = (f'<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/drops/">드롭 찾기</a> › {e(reg)} › {e(name)}</p>'
            f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">{e(name)} 몬스터 · 드롭</h1>'
            f'<p><b>{e(reg)}</b> · {kt} · {lvs} · 몬스터 {len(ms)}종</p>'
            + f'<h2>몬스터 {len(ms)}종</h2>' + tbl(['몬스터', '레벨', '경험치', '공통 외 추가 드롭'], mrows)
            + (f'<h2>여기 몬스터 전부에서 나오는 것 {len(comL)}종</h2><p>' + ' · '.join(f'{e(IT[i][0])}<small class="note">({e(IT[i][1])})</small>' for i in comL) + '</p>' if comL else '')
            + (f'<h2>차원에서 추가로</h2><p>' + ' · '.join(e(IT[i][0]) for i in sorted(comD) if i < len(IT)) + '</p>' if comD else '')
            + '<p class="act"><a href="/hunt/">⚔️ 레벨별 사냥터 경험치 비교 →</a>　<a href="/map/">🗺 월드맵 →</a></p>'
            + (f'<p class="note" style="margin:8px 0 4px">{e(reg)}의 다른 곳</p><div class="rel">' + ''.join(f'<a href="{e(quote(gpath(x)))}">{e(x[0])}</a>' for x in same) + '</div>' if same else '') + '</div>')
    faq = [{"@type": "Question", "name": f'템빨 {name} 몇 레벨 사냥터?', "acceptedAnswer": {"@type": "Answer", "text": f'{reg} {kt}, 몬스터 {lvs}'}}]
    if top: faq.append({"@type": "Question", "name": f'{name} 드롭템은?', "acceptedAnswer": {"@type": "Answer", "text": ', '.join(f'{x[0]}({x[1]})' for x in top[:8])}})
    page('drops', DA, gpath(g), title, desc, card, [crumbs([('대장간노트', '/'), ('드롭 찾기', '/drops/'), (name, gpath(g))]), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}],
         'window.DROPG=' + json.dumps(name, ensure_ascii=False))
    gp.append((name, gpath(g)))
p = os.path.join(OUT, 'drops', 'index.html'); s = open(p, encoding='utf-8').read()
if 'aria-label="사냥터 페이지"' not in s:
    blk = '<nav class="hqs" aria-label="사냥터 페이지" style="padding:10px 14px"><div class="rel">' + ''.join(f'<a href="{e(quote(u))}">📍 {e(n)}</a>' for n, u in gp) + '</div></nav>'
    s = s.replace('<nav class="hqs" aria-label="세부 페이지"', blk + '<nav class="hqs" aria-label="세부 페이지"', 1)
    open(p, 'w', encoding='utf-8').write(s)
t = open(sm, encoding='utf-8').read()
add = ''.join(f'  <url><loc>{BASE + quote(u)}</loc><lastmod>{TODAY.isoformat()}</lastmod><priority>0.5</priority></url>\n' for _, u in gp if f'<loc>{BASE + quote(u)}</loc>' not in t)
t = t.replace('</urlset>', add + '</urlset>'); open(sm, 'w', encoding='utf-8').write(t)
print('ground pages:', len(gp))
