"""클래스마다 · 등급마다 · 무기마다 검색용 정적 페이지와 직업 추천 글을 만든다.
/weapons/<클래스>/   클래스 하나 (등급 · 무기 · 능력치 · 스킬 MP · 쿨타임 · 짝 클래스 · 소환 확률)
/weapons/<등급>/     등급 목록 (레전드리 · 유니크 · 에픽 · 레어 · 노멀)
/weapons/<무기>/     무기 계열 목록 (대검 · 활 · 지팡이 · 바이블)
/weapons/추천/       직업 추천 · 클래스 티어 (스킬 설명 수치로 계산한 용도별 순위)
틀은 이미 만들어진 /weapons/index.html 을 쓰고, 위쪽에 정적 카드를 끼워 넣는다. sitemap.xml 에도 추가."""
import json, os, re, sys, html, datetime
from urllib.parse import quote

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
BASE = 'https://tempalnote.com'
S = open('/home/claude/tempal/index.html', encoding='utf-8').read()
a = S.find('const CLS=') + len('const CLS=')
CLS, _ = json.JSONDecoder().raw_decode(S[a:])
TPL = open(os.path.join(OUT, 'weapons', 'index.html'), encoding='utf-8').read()
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date()
e = lambda x: html.escape(str(x if x is not None else ''), quote=True)
TIERS = ['레전드리', '유니크', '에픽', '레어', '노멀']
WEPS = ['대검', '활', '지팡이', '바이블']
byn = {c['n']: c for c in CLS}
byid = {c['id']: c for c in CLS}


def slug(s):
    return re.sub(r'[\s/·:,()\[\]「」<>?#%&"\']+', '-', s.strip()).strip('-')


def cpath(c):
    return f'/weapons/{slug(c["n"])}/'


def pct(p):
    if p is None: return ''
    s = f'{p:.6f}'.rstrip('0').rstrip('.')
    return s + '%'


CSS = ('<style>.hqs{border:1px solid var(--gold);border-radius:16px;background:#0d1626;padding:16px 16px 12px;margin:0 0 16px}'
       '.hqs h2{margin:14px 0 8px;font-size:18px}.hqs h3{margin:12px 0 6px;font-size:16px}.hqs .bc{font-size:12.5px;color:var(--mute);margin:0 0 8px}.hqs .bc a{color:inherit}'
       '.hqs .meta{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}.hqs .meta span{font-size:12.5px;padding:3px 9px;border-radius:10px;background:#ffffff10}'
       '.hqs .sk2{display:grid;gap:8px;margin:6px 0}.hqs .sk2>div{border:1px solid var(--line2);border-radius:12px;padding:9px 11px;line-height:1.6}'
       '.hqs .sk2 b{font-size:15px}.hqs .sk2 small{color:var(--mute)}.hqs .sk2 .mc{color:#ffd27a;font-size:13px}'
       '.hqs table{width:100%;border-collapse:collapse;font-size:13.5px;margin:6px 0}.hqs th,.hqs td{border-bottom:1px solid var(--line2);padding:6px 6px;text-align:left;vertical-align:top}'
       '.hqs th{color:var(--mute);font-weight:700}.hqs .st4{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:6px 0}.hqs .st4 div{text-align:center;background:#ffffff0c;border-radius:10px;padding:6px}'
       '.hqs .st4 small{display:block;color:var(--mute);font-size:11.5px}.hqs .rel{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}'
       '.hqs .rel a{font-size:12.5px;padding:4px 10px;border-radius:12px;border:1px solid var(--line2);text-decoration:none}'
       '.hqs .act{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 2px}.hqs .act a{font-size:13px;font-weight:800}'
       '.hqs .im{float:right;width:120px;height:150px;margin:0 0 8px 12px;border-radius:12px;background:#0006 center/cover no-repeat;border:1px solid var(--line2)}'
       '.hqs ol,.hqs ul{padding-left:20px;line-height:1.7;margin:4px 0 8px}.hqs .note{font-size:12.5px;color:var(--mute)}</style>')
ANC = '<div class="ph"><span class="med lg"><svg><use href="#w-sword"/></svg></span><h1 class="gt">클래스 도감</h1></div>'


def page(path, title, desc, card, ld, img=None):
    s = TPL
    url = BASE + quote(path)
    s = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', s, count=1)
    s = s.replace('</head>', CSS + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></head>', 1)
    assert ANC in s, 'anchor'
    s = s.replace(ANC, card + ANC.replace('<h1 class="gt">', '<h2 class="gt" style="font-size:22px">').replace('</h1>', '</h2>'), 1)
    d = os.path.join(OUT, path.strip('/'))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)
    return url


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + quote(u)} for i, (n, u) in enumerate(items)]}


def link(c, extra=''):
    return f'<a href="{e(quote(cpath(c)))}">{e(c["n"])}{extra}</a>' if c['tier'] in ('레전드리', '유니크', '에픽') else f'<a href="{e(quote("/weapons/" + c["tier"] + "/"))}">{e(c["n"])}</a>'


def skills_html(c):
    out = ''
    for s in c.get('sk') or []:
        if not s: continue
        mc = f'<div class="mc">MP {s["mp"]} · 재사용 {s["cd"]}초</div>' if s.get('mp') else ''
        src = f' · {e(s["src"])}에게서 계승' if s.get('src') and s['src'] != c['n'] else ''
        out += f'<div><b>{e(s["n"])}</b> <small>{e(s["g"])} · {e(s["kind"])}{(" · " + e(s["tag"])) if s.get("tag") else ""}{src}</small><br>{e(s["d"])}{mc}</div>'
    return out


# ---------- 스킬 수치로 용도 점수 ----------
def metrics(c):
    m = {'burst': 0.0, 'cc': 0, 'aoe': 0, 'party': 0, 'surv': 0, 'mob': 0, 'top': None}
    for s in c.get('sk') or []:
        if not s: continue
        d = s['d']
        if s['kind'] == '액티브' and s.get('cd'):
            for p in re.findall(r'공격력의 (\d+)% 피해', d):
                v = int(p) / s['cd']
                m['burst'] += v
                if not m['top'] or v > m['top'][1]: m['top'] = (s['n'], v, int(p), s['cd'])
        if re.search(r'기절|속박|교화|끌어당|둔화|경직|공격 속도를 \d+%.*감소', d): m['cc'] += 1
        if re.search(r'다수 적|여러 (발|번)|반경|범위 내|주변', d) and '공격력의' in d: m['aoe'] += 1
        if re.search(r'파티원|아군', d): m['party'] += 1
        if re.search(r'피해 감소|방어력이 \d+|방어력이 \d+ 증가|HP를 \d+% 회복|HP의 \d+%를 즉시 회복|무적|타겟팅 불가|최대 HP', d): m['surv'] += 1
        if '몬스터' in d: m['mob'] += 1
    return m


def tier_pages():
    urls = []
    for t in TIERS:
        L = [c for c in CLS if c['tier'] == t]
        rows = ''
        for w in (WEPS if t != '레전드리' else WEPS + ['전 무기']):
            g = [c for c in L if c['w'] == w]
            if not g: continue
            rows += f'<tr><td><b>{e(w)}</b></td><td>' + ' · '.join(link(c) for c in g) + '</td></tr>'
        if t in ('레어', '노멀'):
            stl = [c for c in L if c.get('st')]
            st = ''
            if stl:
                st = '<h2>능력치 (게임 화면)</h2><table><thead><tr><th>클래스</th><th>무기</th><th>근력 · 민첩 · 지력 · 체력</th><th>추가 능력치</th></tr></thead><tbody>' + ''.join(
                    f'<tr><td>{e(c["n"])}</td><td>{e(c["w"])}</td><td>{" · ".join(str(x) for x in c["st"]["base"])}</td><td>{e(", ".join(a + " " + b for a, b in c["st"]["ex"]))}</td></tr>' for c in stl) + '</tbody></table>'
            body = (f'<p>{t} 클래스는 클래스 스킬이 없어요. ' + ('이름 앞말로 성격이 정해져요: <b>무명</b>=공격 · <b>중급</b>=명중·회피 · <b>능숙한</b>=생존.' if t == '레어' else '이름 앞말(<b>견습 · 풋내기 · 초급</b>)만 다르고 소환에서 가장 많이 나와요. 보통 합성 재료로 써요.') + '</p>' + st)
        else:
            body = '<p class="note">클래스 이름을 누르면 스킬 · MP · 쿨타임 · 능력치 페이지로 가요.</p>'
        pr = [c.get('p') for c in L if c.get('p') is not None]
        prs = f'<p>공식 확률표 기준 클래스 소환 1장당 {t} 한 종 확률은 {pct(min(pr))}' + (f' ~ {pct(max(pr))}' if max(pr) != min(pr) else '') + f'이고, {t} 전체는 {pct(sum(pr))}예요. <a href="/prob/">확률표 전체 →</a></p>' if pr else ''
        title = f'템빨 {t} 클래스 {len(L)}종 — 무기별 목록' + (' · 스킬 · MP · 쿨타임' if t in ('레전드리', '유니크', '에픽') else ' · 능력치')
        desc = f'템빨: 오버기어드 {t} 클래스 {len(L)}종을 대검 · 활 · 지팡이 · 바이블 무기별로 정리했어요. ' + ('클래스마다 스킬 설명과 MP · 쿨타임, 짝 클래스, 공식 소환 확률을 볼 수 있어요.' if t in ('레전드리', '유니크', '에픽') else '클래스 스킬이 없는 대신 능력치와 소환 확률을 비교해 보세요.')
        path = f'/weapons/{t}/'
        card = (f'<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/weapons/">클래스 도감</a> › {e(t)}</p>'
                f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">템빨 {e(t)} 클래스 {len(L)}종</h1>'
                f'<table><thead><tr><th>무기</th><th>클래스</th></tr></thead><tbody>{rows}</tbody></table>{prs}{body}'
                '<div class="rel">' + ''.join(f'<a href="{e(quote("/weapons/" + x + "/"))}">{e(x)} 클래스</a>' for x in TIERS if x != t)
                + ''.join(f'<a href="{e(quote("/weapons/" + w + "/"))}">{e(w)} 클래스</a>' for w in WEPS) + '<a href="/weapons/%EC%B6%94%EC%B2%9C/">직업 추천 · 클래스 티어</a></div></div>')
        ld = [crumbs([('대장간노트', '/'), ('클래스 도감', '/weapons/'), (f'{t} 클래스', path)]),
              {"@context": "https://schema.org", "@type": "ItemList", "name": f'템빨 {t} 클래스', "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "name": c['n'], **({"url": BASE + quote(cpath(c))} if t in ('레전드리', '유니크', '에픽') else {})} for i, c in enumerate(L)]}]
        urls.append(page(path, title, desc, card, ld))
    for w in WEPS:
        L = [c for c in CLS if c['w'] == w]
        rows = ''.join(f'<tr><td><b class="T-{e(t)}">{e(t)}</b></td><td>' + ' · '.join(link(c) for c in L if c['tier'] == t) + '</td></tr>' for t in TIERS)
        lg = next((c for c in L if c['tier'] == '레전드리'), None)
        pairs = ''.join(f'<li>{link(byn[c["from"]])} → {link(c)}</li>' for c in L if c['tier'] == '유니크' and c.get('from') in byn)
        title = f'템빨 {w} 클래스 총정리 — 레전드리 {lg["n"] if lg else ""} · 유니크 · 에픽 스킬'
        desc = f'템빨: 오버기어드 {w} 계열 클래스 {len(L)}종(레전드리 {lg["n"] if lg else "-"}, 유니크 6 · 에픽 6 · 레어 6 · 노멀 6)과 에픽 → 유니크 짝, 클래스별 스킬 · MP · 쿨타임을 정리했어요.'
        path = f'/weapons/{w}/'
        card = (f'<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/weapons/">클래스 도감</a> › {e(w)}</p>'
                f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">템빨 {e(w)} 클래스 {len(L)}종</h1>'
                f'<table><thead><tr><th>등급</th><th>클래스</th></tr></thead><tbody>{rows}</tbody></table>'
                f'<h2>에픽 → 유니크 짝 (유니크는 짝 에픽의 스킬 3개를 이어받아요)</h2><ul>{pairs}</ul>'
                '<div class="rel">' + ''.join(f'<a href="{e(quote("/weapons/" + x + "/"))}">{e(x)} 클래스</a>' for x in WEPS if x != w)
                + '<a href="/weapons/%EC%B6%94%EC%B2%9C/">직업 추천 · 클래스 티어</a><a href="/quiz/">무기 추천 테스트</a></div></div>')
        ld = [crumbs([('대장간노트', '/'), ('클래스 도감', '/weapons/'), (f'{w} 클래스', path)])]
        urls.append(page(path, title, desc, card, ld))
    return urls

# 클래스별 「이렇게 써요」: 위 스킬 설명 수치만으로 쓴 우리 해설(확인 안 된 효과·순위는 쓰지 않음)
PLAY = {
    '드비리온의 사자': [
        '스킬 5개가 모두 <b>몬스터 상대</b>에 맞춰져 있어요. 화살비의 추가 피해 5%, 드비리온의 힘(몬스터 피해 +15% · 명중 +15), 드비리온의 가호(몬스터 대상 방어력 +30), 둔화 화살까지 전부 몬스터에게만 붙어요. 그래서 사냥용 클래스로 보는 게 맞고, 사람과 싸우는 대인전에서는 이 효과들이 거의 쓸모가 없어요.',
        '돌리는 순서는 단순해요. 사냥터에 들어가면 <b>드비리온의 힘</b>(MP 75 · 재사용 60초)을 먼저 켜고, 그 15초 안에 <b>화살비</b>(MP 64 · 25초)를 넣어요. 사냥 본능은 적을 잡을 때 드비리온의 힘 재사용을 10초 줄여 주지만 그 효과 자체가 60초에 한 번만 터지니, 실제로는 60초 재사용이 50초쯤으로 줄어든다고 생각하면 돼요.',
        '능력치는 민첩 57이 가장 높고, 최대 MP가 350으로 대검 클래스(300)보다 50 많아요. 기본으로 붙는 PVE 공격력 4 · PVE 피해 감소 7도 사냥 쪽 능력치예요. 혼자 오래 사냥하며 경험치와 전리품을 모으는 사람에게 맞아요.',
    ],
    '폭군': [
        '핵심은 <b>광란</b>(MP 70 · 재사용 60초)이에요. 10초 동안 방어력이 0이 되는 대신 공격력이 50 올라가요. 이 10초 안에 <b>강습</b>(공격력의 345% · 35% 확률로 1~3초 기절 · MP 80 · 30초)을 넣는 게 기본 흐름이에요. 광란 중에는 방어력이 0이라 맞으면 그대로 아프니, 적이 큰 공격을 쓴 직후처럼 쉬는 틈에 켜세요.',
        '패시브 3개는 HP 구간에 따라 차례로 켜져요. HP가 80% 아래면 주는 피해 증가율 +2%(폭군의 격노), 30% 아래면 방어력 +70(폭군의 용력), 10% 아래로 떨어지면 HP 5%를 바로 회복해요(최후의 저항 · 60초에 한 번). 체력이 깎일수록 버티는 장치가 하나씩 붙는 구조예요.',
        '능력치는 근력 61, 기본 스킬 공격력 4 · 근거리 치명타 피해 5%로 공격 쪽에 몰려 있어요. 회복 수단을 넉넉히 챙기고, 짧은 시간에 몰아쳐 끝내는 플레이를 좋아하는 사람에게 맞아요.',
    ],
    '홍염의 화살': [
        '이 클래스는 <b>화상</b>을 중심으로 돌아가요. <b>피닉스 애로우</b>(MP 72 · 28초)가 여러 적에게 공격력의 350% 피해를 주고 50% 확률로 3~5초 화상을 걸어요. 이어서 <b>불꽃놀이</b>(MP 105 · 85초)를 켜면 15초 동안 공격이 맞을 때마다 20% 확률로 화상이 걸려요.',
        '불꽃놀이는 재사용이 85초로 길지만, 불타는 화살 패시브 덕분에 화상 걸린 적을 때리면 50% 확률로 5초씩 줄어요(3초에 한 번). 화상이 계속 깔려 있을수록 불꽃놀이가 빨리 돌아오고, 타오르는 화염(화상 대상 공격 시 10% 확률로 10% 추가 피해 · 10초에 한 번)도 함께 터지는 순환 구조예요.',
        '불꽃놀이 한 번에 MP 105가 들어 MP 관리가 중요해요(최대 MP 350). 능력치는 민첩 57 · 지력 45, 기본으로 스킬 공격력 3 · 화상 적중 2%가 붙어요. 여러 마리를 한꺼번에 모아 잡는 사냥에 잘 맞아요.',
    ],
    '크러셔': [
        '<b>포획</b>(MP 65 · 25초)은 중거리 적에게 공격력의 315% 피해를 주고 30% 확률로 내 앞으로 끌어당겨요. 멀리 있는 적을 끌어와 근거리 공격으로 이어 가는 게 이 클래스의 출발점이에요.',
        '기절 장치가 세 겹이에요. 분쇄는 7번 연속으로 맞히면 다음 공격이 50% 확률로 1~3초 기절(60초에 한 번), 황소 박치기는 돌진 공격이 맞을 때 15% 확률로 기절, 완벽한 타이밍은 상태 이상 적중을 6% 올려요. 기본 능력치에도 기절 적중 1.5%가 붙어 있어요. 적이 몰려올 때는 <b>카운터 베리어</b>(MP 55 · 45초)를 켜서 10초 동안 받은 피해의 10%를 돌려주세요.',
        '능력치는 근력 61 · 체력 41로, 같은 대검 유니크인 폭군(체력 37)보다 체력이 높아요. 적을 붙잡고 묶어 두는 역할을 좋아하는 사람에게 맞아요. 보스에게도 기절이 걸리는지는 공식 안내가 없어서 여기엔 적지 않았어요.',
    ],
    '근위 기사': ['<b>기사의 일격</b>(MP 77 · 30초)은 공격력의 375% 피해에 35% 확률로 1~3초 기절이 붙는 주력기예요. 위험한 순간엔 <b>기사의 의지</b>(MP 75 · 60초)로 5초 동안 받는 피해 감소율을 20% 올려 버텨요. 5초로 짧으니 적이 큰 공격을 준비할 때 맞춰 켜야 효과가 커요.', '패시브는 버티기와 꾸준한 피해 쪽이에요. 신체 강화가 최대 HP를 350 올려 주고, 베테랑 기사는 공격이 맞을 때 3% 확률로 적의 현재 HP 2%만큼 추가 피해를 줘요. 현재 HP에 비례하니 HP가 많은 적일수록 크게 들어가요. 제국 검술은 [방어 기술]을 쓰면 10초 동안 최대화 확률을 10% 올려 줘요.', '능력치는 근력 52 · 체력 37에 기본 피해 감소 7, 근거리 피해 감소 무시 4가 붙어요. 앞에서 맞아 주며 기절로 흐름을 끊는 역할을 좋아하는 사람에게 맞아요.'],
    '신궁': ['쓰는 순서가 정해진 클래스예요. <b>갑옷 파괴</b>(MP 75 · 60초)로 7초 동안 방어력 무시를 100 올린 다음, 그 안에 <b>종말</b>(MP 95 · 37초)을 넣어 공격력의 520% 피해를 줘요. 종말은 맞은 적의 치명타 저항을 3초 동안 5% 낮춰서 바로 이어지는 공격에도 도움이 돼요.', '가시 화살은 공격 10번이 맞으면 2초 동안 치명타 확률을 100% 올려 줘요(50초에 한 번). 전투 본능은 HP 30% 이하인 적을 때릴 때 50% 추가 피해(20초에 한 번)라 마무리 한 방에 힘이 실려요.', '갑옷 파괴와 종말을 이어 쓰면 MP가 170 들어요(최대 MP 350). 능력치는 민첩 57에 원거리 방어력 무시 10 · 원거리 치명타 1.5%, 패시브로 스킬 공격력 +3이 붙어요. 보스처럼 단단한 적을 순서대로 무너뜨리는 플레이에 맞아요.'],
    '저격수': ['<b>표적 화살</b>(MP 64 · 25초)은 대상에게 100% 적중하고 공격력의 504% 피해를 줘요. 회피가 높은 적에게도 빗나가지 않는 게 장점이에요.', '이 클래스의 핵심 숫자는 <b>8m</b>예요. 정밀 조준(MP 63 · 50초)은 15초 동안 8m 이상 떨어진 적에게 공격력 +5 · 피해량 +5% · 명중 +5를, 독수리의 눈은 8m 이상 적에게 공격력 +3을 줘요. 스코프 장착으로 사거리도 1m 늘어나니 적과 거리를 벌려 두고 쏘는 게 기본이에요.', '빗나감을 메워 주는 장치도 있어요. 복기 사격은 5번 연속으로 못 맞히면 1.5초 동안 명중을 2배로 올려 줘요(30초에 한 번). 능력치는 민첩 61 · 지력 41에 원거리 치명타 피해 5% · 원거리 고정 피해 5예요. 가까이 붙는 적이 많은 좁은 곳보다 시야가 트인 사냥터에서 힘을 써요.'],
    '특등 사수': ['<b>버스트 샷</b>(MP 64 · 25초)은 한 대상에게 공격력의 550% 피해를 줘요. 활 유니크 주력기 중 배율이 가장 높아요(신궁 종말 520%, 저격수 표적 화살 504%).', '<b>제국의 가호</b>(MP 75 · 60초)는 10초 동안 원거리 공격 수치 10당 방어력을 10씩 더해 줘요. 원거리 공격 수치를 올릴수록 함께 단단해지는 구조예요. 제국의 궁술은 속박이 맞을 때 제국의 가호 재사용을 1초 줄여 줘요(30초에 한 번).', '패시브로 상태 이상 적중 +3%, 원거리 방어력 무시 +20이 붙고, 기본 능력치에 원거리 명중 4 · 회피 3이 있어요. 혼자 사냥하며 버티는 힘과 한 방 화력을 같이 원하는 사람에게 맞아요.'],
    '폭풍사수': ['<b>춤추는 화살</b>은 재사용 12초 · MP 22로, 활 유니크 주력기 가운데 가장 자주, 가장 싸게 쓸 수 있어요(다른 주력기는 25~37초 · MP 64~95). 한 번의 배율은 290%로 낮은 대신 자주 쏘는 방식이에요.', '<b>폭풍의 춤</b>(MP 80 · 60초)으로 10초 동안 공격 속도를 22% 올리고, 기본 능력치에 스킬 쿨타임 감소 1.5%도 붙어요. 이동 쪽 패시브가 많아서 이동 속도가 늘 5% 빠르고, HP가 30% 이하가 되면 위기 탈출로 3초 동안 15% 더 빨라져요(60초에 한 번).', '신속한 탈출은 [회피 사격]을 쓸 때 적이 3m 안에 있으면 피해량을 10% 올려 줘요. 쏘고 빠지며 거리를 조절하는 플레이에 맞고, 능력치는 민첩 61 · 지력 41에 회피 4가 붙어요.'],
    '광전사': ['광전사의 액티브는 <b>광란</b> 하나예요(MP 70 · 재사용 60초). 10초 동안 방어력이 0이 되는 대신 공격력이 50 올라가니, 적의 큰 공격이 끝난 직후처럼 맞을 일이 적은 틈에 켜는 게 요령이에요.', '패시브 두 개는 HP가 줄수록 힘을 내요. HP 80% 미만이면 주는 피해 증가율 +2%(폭군의 격노), 30% 미만이면 방어력 +70(폭군의 용력)이에요. 광란과 함께 쓰면 체력 관리가 곧 화력 관리라 회복 물약을 넉넉히 챙기세요.', '이 스킬 3개는 상위 유니크 <b>폭군</b>이 그대로 이어받아요. 폭군이 되면 주력 공격기 강습(345% · 기절 확률)과, HP 10% 아래에서 HP를 5% 되돌려 주는 최후의 저항이 더해져요.', '같은 대검 에픽인 브레이커(반사 · 기절)나 정예 전사(받는 피해 감소 · 최대 HP)와 견주면, 광전사는 방어를 내려놓고 공격력을 올리는 쪽이라 셋 중 가장 공격적인 선택이에요.'],
    '브레이커': ['브레이커의 액티브는 <b>카운터 베리어</b>(MP 55 · 재사용 45초) 하나예요. 10초 동안 받은 피해의 10%를 적에게 돌려주니, 여럿에게 둘러싸였을 때 켜면 맞는 만큼 반격이 들어가요. 광전사의 광란(MP 70)보다 MP가 적게 들어 자주 켤 수 있어요.', '패시브는 기절 쪽이에요. 완벽한 타이밍이 상태 이상 적중을 6% 올리고, 황소 박치기는 [돌진 공격]이 맞을 때 15% 확률로 기절을 걸어요. 돌진으로 들어가 기절을 걸고 카운터 베리어로 버티는 흐름이에요.', '이 3개는 상위 유니크 <b>크러셔</b>가 이어받아요. 크러셔가 되면 적을 끌어당기는 포획(315%)과, 7번 연속으로 맞힌 뒤 기절을 거는 분쇄가 더해져요.', '같은 대검 에픽 중 광전사가 공격력, 정예 전사가 버티기에 기운 것과 달리 브레이커는 반사와 기절로 상대의 공격 흐름을 끊는 쪽이에요. 혼자 여러 마리를 상대할 일이 많다면 잘 맞아요.'],
    '정예 전사': ['정예 전사는 버티는 데 집중한 에픽이에요. 액티브 <b>기사의 의지</b>(MP 75 · 재사용 60초)는 5초 동안 받는 피해 감소율을 20% 올려 줘요. 지속이 5초로 짧아서, 적이 강한 공격을 준비하는 모습이 보일 때 맞춰 켜야 해요.', '패시브 신체 강화는 최대 HP를 350 올려 주고, 제국 검술은 [방어 기술]을 쓸 때 10초 동안 최대화 확률을 10% 올려 줘요. 방어 기술로 막고, 이어지는 공격에서 최대화를 노리는 구조예요.', '이 3개는 상위 유니크 <b>근위 기사</b>가 이어받아요. 근위 기사가 되면 375% 피해에 기절 확률이 붙은 기사의 일격과, 적의 현재 HP에 비례한 추가 피해를 주는 베테랑 기사가 더해져요.', '광전사 · 브레이커와 견주면 최대 HP를 직접 올려 주는 스킬은 정예 전사에게만 있어요. 앞에서 오래 맞아 주는 역할을 하고 싶다면 이쪽이 맞아요.'],
    '레인저': ['레인저는 <b>거리</b>가 전부인 에픽이에요. 정밀 조준(MP 63 · 재사용 50초)을 켜면 15초 동안 8m 넘게 떨어진 적에게 공격력 +5, 피해량 +5%, 명중 +5가 붙고, 독수리의 눈은 8m 넘는 적을 칠 때 늘 공격력을 3 더해 줘요.', '스코프 장착이 사거리를 1m 늘려 주니, 적이 다가오기 전에 8m 밖에서 먼저 맞히고 물러나며 거리를 유지하는 게 기본이에요. 적이 바짝 붙는 좁은 곳에서는 8m 효과를 받기 어려워요.', '이 3개는 상위 유니크 <b>저격수</b>가 이어받아요. 저격수가 되면 100% 적중하는 표적 화살(504%)과, 연속으로 빗나가면 명중을 2배로 올리는 복기 사격이 더해져요.', '같은 활 에픽인 마물사냥꾼의 효과가 몬스터 상대에만 붙는 것과 달리, 레인저의 8m 효과는 상대가 몬스터든 사람이든 거리만 맞으면 붙어요.'],
    '마물사냥꾼': ['마물사냥꾼의 스킬 3개는 모두 <b>몬스터 상대</b>예요. 드비리온의 힘(MP 75 · 재사용 60초)은 15초 동안 몬스터에게 주는 피해 +15%, 명중 +15를 주고, 드비리온의 가호는 몬스터를 상대할 때 방어력을 30 올려요.', '둔화 화살은 몬스터를 맞힐 때 10% 확률로 2~3초 둔화를 걸어요(15초에 한 번). 쫓아오는 몬스터를 늦춰 거리를 벌릴 수 있어 활 사냥에 도움이 돼요. 대인전에서는 이 효과들이 붙지 않으니 사냥 전용으로 생각하세요.', '이 3개는 상위 유니크 <b>드비리온의 사자</b>가 이어받아요. 드비리온의 사자가 되면 몬스터 추가 피해가 붙은 화살비(378%)와, 적을 잡을 때 드비리온의 힘 재사용을 줄여 주는 사냥 본능이 더해져요.'],
    '명사수': ['명사수는 한 방을 준비하는 에픽이에요. <b>갑옷 파괴</b>(MP 75 · 재사용 60초)로 7초 동안 방어력 무시를 100 올리고, 그 7초 안에 가장 센 공격을 몰아 넣는 게 기본이에요.', '전투 본능은 HP 30% 이하인 적을 칠 때 50% 추가 피해를 줘요(20초에 한 번). 적의 체력이 30% 아래로 떨어진 순간이 마무리할 때예요. 신궁의 화살은 스킬 공격력을 3 올려 줘요. 기본 능력치는 민첩 30, 최대 HP 775 · 최대 MP 250이에요.', '이 3개는 상위 유니크 <b>신궁</b>이 이어받아요. 신궁이 되면 520% 피해의 종말과, 공격 10번이 맞으면 2초 동안 치명타 확률을 100% 올리는 가시 화살이 더해져요.'],
    '파괴전차': ['<b>패도의 검</b>(MP 77 · 재사용 30초)은 공격력의 345% 피해를 주면서 적 방어력을 200 무시해요. 방어력이 높은 적일수록 이 무시 효과가 크게 느껴져요.', '패도의 길로 경직에 면역이고 상태 이상 저항도 5% 올라가요. 맞아도 동작이 끊기지 않아 공격을 이어 가기 좋아요. 파괴의 일격은 공격이 맞을 때 3% 확률로 <b>내</b> 현재 HP의 2%만큼 추가 피해를 줘서, 내 HP가 많을수록 세져요(근위 기사의 베테랑 기사는 적의 HP 기준이에요).', '능력치는 근력 57 · 체력 41에 근거리 방어력 무시 10 · 기절 저항 1.5%가 붙어요. 스킬이 3개뿐이라 조작이 단순하고, 단단한 적을 정면으로 뚫는 플레이에 맞아요.'],
    '윈드 워커': ['윈드 워커의 액티브는 <b>폭풍의 춤</b>(MP 80 · 재사용 60초) 하나예요. 10초 동안 공격 속도가 22% 올라가니, 적을 여럿 모아 둔 순간이나 보스의 빈틈에 맞춰 켜면 그 10초 동안 쏘는 횟수가 확 늘어요.', '패시브는 움직임 쪽이에요. 하나는 이동 속도를 늘 5% 올려 주고, 신속한 탈출은 [회피 사격]을 쓸 때 적이 3m 안에 있으면 그 스킬 피해량을 10% 올려 줘요. 적이 붙었을 때 회피 사격으로 빠지면서 피해까지 챙기는 구조예요.', '같은 활 에픽 레인저가 8m 밖에서 쏠 때 강해지는 것과 반대로, 윈드 워커는 적이 3m 안으로 붙었을 때 빠지면서 힘을 내요. 거리를 계속 조절하며 움직이는 플레이를 좋아하면 이쪽이 맞아요.', '이 3개는 상위 유니크 <b>폭풍사수</b>가 이어받아요. 폭풍사수가 되면 재사용 12초 · MP 22로 자주 쏘는 춤추는 화살(290%)과, HP 30% 이하일 때 3초 동안 이동 속도를 15% 올리는 위기 탈출이 더해져요.'],
    '정예 궁사': ['정예 궁사의 액티브 <b>제국의 가호</b>(MP 75 · 재사용 60초)는 10초 동안 원거리 공격 수치 10당 방어력을 10씩 올려 줘요. 원거리 공격 수치를 키울수록 같이 단단해지니, 활 장비 강화가 공격과 방어를 함께 올리는 셈이에요.', '패시브 신체 단련은 상태 이상 적중 확률을 3%, 넘치는 기운은 원거리 방어력 무시를 20 올려 줘요. 기본 능력치는 민첩 28, 최대 HP 775 · 최대 MP 250에 원거리 명중 2 · 회피 2가 붙어 「맞히고 피하는」 쪽이에요.', '같은 활 에픽 명사수가 한 방 화력, 화염사수가 화상 순환이라면 정예 궁사는 버티면서 꾸준히 맞히는 안정형이에요. 혼자 오래 사냥하면서 덜 맞고 싶다면 잘 맞아요.', '이 3개는 상위 유니크 <b>특등 사수</b>가 이어받아요. 특등 사수가 되면 활 유니크 주력기 중 배율이 가장 높은 버스트 샷(550%)과, 속박이 맞을 때 제국의 가호 재사용을 1초 줄이는 제국의 궁술이 더해져요.'],
    '화염사수': ['화염사수의 액티브 <b>불꽃놀이</b>(MP 105 · 재사용 85초)는 15초 동안 공격이 맞을 때마다 20% 확률로 3~5초 화상을 걸어요. MP 105 · 재사용 85초로 이 도감의 에픽 액티브 가운데 가장 무겁고 길어서, 적이 많이 모였을 때 아껴 쓰는 게 좋아요.', '불타는 화살 패시브가 이 긴 재사용을 줄여 줘요. 화상 걸린 적에게 피해를 주면 50% 확률로 불꽃놀이 재사용이 5초 줄어요(3초에 한 번). 화상을 오래 유지할수록 불꽃놀이가 빨리 돌아와요. 노련한 사격술은 스킬 명중을 3 올려 줘요.', '같은 활 에픽 중 사람 · 몬스터 가리지 않고 상태 이상(화상)을 거는 건 화염사수뿐이에요(마물사냥꾼의 둔화는 몬스터에게만 걸려요).', '이 3개는 상위 유니크 <b>홍염의 화살</b>이 이어받아요. 홍염의 화살이 되면 여러 적에게 350% 피해와 50% 확률 화상을 거는 피닉스 애로우, 화상 대상에게 10% 추가 피해를 주는 타오르는 화염이 더해져 화상 순환이 완성돼요.'],
    '도미니언교 사제': ['핵심은 <b>가리온의 대지</b>(MP 75 · 재사용 65초)예요. 10초 동안 내 주변 반경 3m에 장판을 깔아 나와 아군의 HP를 회복시키고, 안에 든 적의 공격 속도를 10%, 시전 속도를 5% 낮춰요. 적을 장판 안으로 끌어들여 싸울수록 효과가 커요.', '패시브 두 개가 모두 이 장판에 붙어 있어요. 대지의 벌은 장판의 영향을 받은 적을 때릴 때 10초 동안 방어력을 70 깎고, 대지의 축복은 장판을 깔 때 20% 확률로 모든 스킬 재사용을 1초 줄여 줘요. 장판 → 방어력 깎기 → 공격 순서로 쓰는 클래스예요.', '기본 능력치는 지력 27이 가장 높고 마법 방어력 무시 5 · 피해 감소 3이 붙어요. 이 3개는 상위 유니크 <b>가리온의 사자</b>가 이어받고, 유니크가 되면 400% 피해에 적 공격력을 5 깎는 가리온의 빛(재사용 20초)과, 장판이 켜진 동안 맞으면 장판 재사용을 줄여 주는 가리온의 의지가 더해져요.'],
    '세인트': ['세인트는 파티를 돕는 에픽이에요. <b>빛의 가호</b>(MP 75 · 재사용 60초)를 켜면 20초 동안 나와 파티원의 공격 속도와 시전 속도가 각각 10% 올라가요. 지속 20초는 에픽 액티브 중 긴 편이라, 보스전 시작이나 몰이 사냥 직전에 켜 두면 좋아요.', '패시브는 파티 인원과 공격 횟수에 따라 힘을 내요. 신의 메신저는 파티원 1명당 방어력을 10 올려 주고, 산들의 시간은 공격 15번이 맞을 때마다 나와 주위 파티원의 HP를 1%씩 회복해요. 혼자보다 파티로 다닐 때 훨씬 쓸모가 커요.', '기본 능력치는 지력 33에 MP 회복량 2 · 디버프 저항 1%예요. 이 3개는 상위 유니크 <b>여신의 대행자</b>가 이어받고, 유니크가 되면 5초 동안 반경 3m 아군을 무적으로 만드는 성역(MP 205 · 80초)과, HP 20% 미만에서 맞을 때마다 [회복] 재사용을 줄이는 신의 구원이 더해져요.'],
    '사도': ['<b>교화</b>(MP 77 · 재사용 30초)는 큰 빛 구체를 떨어뜨려 여러 적에게 공격력의 450% 피해를 주고 5~10초 동안 교화 상태를 걸어요. 한 번에 여러 마리를 묶어 두는 광역 제어기예요.', '<b>사도의 힘</b>(MP 75 · 재사용 60초)은 30초 동안 나와 주변 아군 1명의 공격력 +3, 명중 +3, 치명타 확률 +1.5%를 줘요. 지속 30초는 이 도감에 정리한 액티브 가운데 가장 길어요. 파티에서는 가장 센 딜러 곁에서 켜 주면 효과가 커요.', '지금 확인된 스킬은 2개이고, 사도의 힘은 짝 에픽 몽크에게서 이어받아요. 기본 능력치는 지력 57 · 최대 MP 400(대검 유니크 300, 활 유니크 350보다 많아요)에 일반 공격력 4 · 마법 치명타 피해 5%가 붙어요.'],
}


def class_pages():
    urls = []
    for c in CLS:
        if c['tier'] not in ('레전드리', '유니크', '에픽'): continue
        path = cpath(c)
        sk = [s for s in (c.get('sk') or []) if s]
        up = byid.get(c.get('up')) if c.get('up') else None
        fr = byn.get(c.get('from')) if c.get('from') else None
        st = c.get('st')
        stat = ''
        if st and len(st.get('base') or []) == 4:
            stat = '<div class="st4">' + ''.join(f'<div><small>{k}</small><b>{v}</b></div>' for k, v in zip(['근력', '민첩', '지력', '체력'], st['base'])) + '</div>'
            stat += '<p class="note">' + ' · '.join(f'{e(a)} {e(b)}' for a, b in st['ex']) + '</p>'
        im = f'<div class="im" style="background-image:url(/img/cls/{c["id"]}.webp)" role="img" aria-label="{e(c["n"])} 외형"></div>' if c.get('img') else ''
        prob = []
        if c.get('p') is not None: prob.append(f'클래스 소환 {pct(c["p"])}')
        if c.get('ph') is not None: prob.append(f'고급 클래스 소환권 {pct(c["ph"])}')
        act = [s for s in sk if s['kind'] == '액티브']
        if c['n'] == '초월자':
            skb = '<p>초월자는 레전드리 4종(서사시의 마검사 · 궁성 · 교황 · 지공)의 스킬을 모두 써요. 무기를 바꾸면 그 무기의 레전드리 스킬로 바뀌어요.</p>'
        elif sk:
            skb = f'<div class="sk2">{skills_html(c)}</div>'
        else:
            skb = ('<p>이 클래스의 스킬 창은 아직 공식 홈페이지나 공개 영상에서 확인된 화면이 없어 모으는 중이에요. '
                   + (f'유니크는 짝 에픽 <b>{e(fr["n"])}</b>의 스킬 3개를 이어받으니 그쪽 스킬부터 확인해 보세요. ' if fr and fr.get('sk') else '')
                   + (f'상위 유니크는 <b>{e(up["n"])}</b>예요. ' if up else '')
                   + '스킬 창 화면을 보내 주시면 바로 올려요.</p><div class="act"><a href="/contact/">📸 스킬 창 제보하기 →</a></div>')
        meta = f'<span class="T-{e(c["tier"])}">{e(c["tier"])}</span><span>{e(c["w"])}</span>' + (f'<span>스킬 {len(sk)}개</span>' if sk else '') + ''.join(f'<span>{e(p)}</span>' for p in prob)
        rel = [x for x in CLS if x['w'] == c['w'] and x['tier'] in ('레전드리', '유니크', '에픽') and x is not c]
        links = ''
        if fr: links += f'<p>짝 에픽 (스킬 3개 계승): {link(fr)}</p>'
        if up: links += f'<p>상위 유니크: {link(up)}</p>'
        if c.get('vsrc'):
            v = c['vsrc']; links += f'<p class="note">스킬 · 능력치 출처: <a href="https://www.youtube.com/watch?v={v[0]}&amp;t={v[1]}s" target="_blank" rel="noopener">{e(v[2])} 방송 영상 ({v[1]//3600}:{v[1]%3600//60:02d}:{v[1]%60:02d})</a>에서 확인한 게임 화면</p>'
        role = c.get('role') or ''
        if role.startswith('상위 유니크'): role = ''
        # 설명문
        if sk:
            parts = []
            for s in act[:3]:
                parts.append(f'{s["n"]}(MP {s["mp"]} · {s["cd"]}초)')
            desc = (f'템빨: 오버기어드 {c["tier"]} {c["w"]} 클래스 {c["n"]} 스킬 {len(sk)}개 정리. ' + (role + '. ' if role else '')
                    + ('액티브 ' + ', '.join(parts) + ' ' if parts else '') + '능력치와 짝 클래스, 공식 소환 확률까지.')
        else:
            desc = (f'템빨: 오버기어드 {c["tier"]} {c["w"]} 클래스 {c["n"]} 정보: ' + (f'짝 에픽 {fr["n"]}, ' if fr else '') + (f'상위 유니크 {up["n"]}, ' if up else '')
                    + ('공식 소환 확률 ' + ', '.join(prob) + '. ' if prob else '') + '스킬 창은 확인되는 대로 추가해요.')
        title = f'템빨 {c["n"]} 스킬 — {c["tier"]} {c["w"]} 클래스 ' + ('MP · 쿨타임 · 능력치' if sk else '정보 · 짝 클래스 · 소환 확률')
        faq = []
        if act:
            faq.append({"@type": "Question", "name": f'템빨 {c["n"]} 스킬 MP와 쿨타임은?', "acceptedAnswer": {"@type": "Answer", "text": ' / '.join(f'{s["n"]}: MP {s["mp"]}, 재사용 {s["cd"]}초' for s in act)}})
        if fr or up:
            faq.append({"@type": "Question", "name": f'{c["n"]}의 짝 클래스는?', "acceptedAnswer": {"@type": "Answer", "text": (f'짝 에픽은 {fr["n"]}이고 그 스킬 3개를 이어받아요.' if fr else '') + (f'상위 유니크는 {up["n"]}예요.' if up else '')}})
        if prob:
            faq.append({"@type": "Question", "name": f'{c["n"]} 소환 확률은?', "acceptedAnswer": {"@type": "Answer", "text": '넥슨 공식 확률표 기준 1장당 ' + ', '.join(prob) + '.'}})
        card = (f'<div class="hqs">{im}<p class="bc"><a href="/">대장간노트</a> › <a href="/weapons/">클래스 도감</a> › <a href="{e(quote("/weapons/" + c["tier"] + "/"))}">{e(c["tier"])}</a> › {e(c["n"])}</p>'
                f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">{e(c["n"])} 스킬 · 정보</h1>'
                f'<div class="meta">{meta}</div>' + (f'<p style="margin:0 0 6px;color:var(--champ)">{e(role)}</p>' if role else '') + stat
                + f'<h2 style="clear:both">클래스 스킬</h2>{skb}{links}'
                + (('<h2>이렇게 써요</h2>' + ''.join(f'<p>{x}</p>' for x in PLAY[c['n']])) if c['n'] in PLAY else '')
                + f'<div class="act"><a href="/weapons/?c={e(c["id"])}">🖼 도감에서 게임 원본 화면 보기 →</a><a href="/weapons/%EC%B6%94%EC%B2%9C/">용도별 직업 추천 →</a><a href="/sim/">소환 시뮬레이터 →</a></div>'
                + f'<p class="note" style="margin:10px 0 4px">같은 {e(c["w"])} 클래스</p><div class="rel">' + ''.join(link(x) for x in rel) + '</div></div>')
        ld = [crumbs([('대장간노트', '/'), ('클래스 도감', '/weapons/'), (f'{c["tier"]} 클래스', f'/weapons/{c["tier"]}/'), (c['n'], path)])]
        if faq: ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq})
        urls.append(page(path, title, desc, card, ld))
    return urls


def reco_page():
    L = [c for c in CLS if c['tier'] in ('레전드리', '유니크') and c.get('sk')]
    M = {c['n']: metrics(c) for c in L}

    def rank(key, n=6, tie=None):
        r = sorted(L, key=lambda c: (-M[c['n']][key], -(M[c['n']][tie] if tie else 0), TIERS.index(c['tier'])))
        return [c for c in r if M[c['n']][key] > 0][:n]
    burst = rank('burst', 8)
    rowb = ''.join(f'<tr><td>{i + 1}</td><td>{link(c)} <small class="T-{e(c["tier"])}">{e(c["tier"])}</small></td><td>{e(c["w"])}</td><td>{M[c["n"]]["burst"]:.1f}</td><td>{e(M[c["n"]]["top"][0])} {M[c["n"]]["top"][2]}% / {M[c["n"]]["top"][3]}초</td></tr>' for i, c in enumerate(burst))

    def mini(key, label, tie=None):
        r = rank(key, 6, tie)
        return f'<h3>{label}</h3><ol>' + ''.join(f'<li>{link(c)} <small class="mute">({e(c["w"])} · {e(c.get("role") or "")})</small></li>' for c in r) + '</ol>'
    hunt = sorted([c for c in L if M[c['n']]['aoe'] or M[c['n']]['mob']], key=lambda c: (-(M[c['n']]['aoe'] * 2 + M[c['n']]['mob'] * 2 + M[c['n']]['burst'] / 10), TIERS.index(c['tier'])))[:6]
    pvp = sorted([c for c in L if M[c['n']]['cc']], key=lambda c: (-(M[c['n']]['cc'] * 2 + M[c['n']]['surv'] + M[c['n']]['burst'] / 10), TIERS.index(c['tier'])))[:6]
    sup = sorted([c for c in L if M[c['n']]['party']], key=lambda c: (-M[c['n']]['party'], TIERS.index(c['tier'])))[:6]
    li = lambda r: '<ol>' + ''.join(f'<li>{link(c)} <small class="mute">({e(c["w"])} · {e(c.get("role") or "")})</small></li>' for c in r) + '</ol>'
    tierrow = ''.join(f'<tr><td><b class="T-{t}">{t}</b></td><td>{v}</td></tr>' for t, v in [
        ('초월자', '공격 속도 70% · 시전 속도 50% · 레전드리 4종 스킬 전부'),
        ('레전드리', '공격 속도 60% · 시전 속도 40% · 스킬 9개 (공통 패시브 불사)'),
        ('유니크', '공격 속도 43% · 시전 속도 27% · 스킬 5개 (자기 2 + 짝 에픽 3)'),
        ('에픽', '공격 속도 28% · 시전 속도 15% · 스킬 3개'),
        ('레어', '공격 속도 16% · 시전 속도 7% · 클래스 스킬 없음'),
        ('노멀', '클래스 스킬 없음 · 합성 재료')])
    nosk = [c for c in CLS if c['tier'] in ('레전드리', '유니크') and not c.get('sk') and c['n'] != '초월자']
    title = '템빨 직업 추천 · 클래스 티어 — 용도별(사냥 · 보스 · PvP · 파티) 순위와 등급 차이'
    desc = ('템빨: 오버기어드 클래스 티어와 직업 추천. 등급(레전드리 · 유니크 · 에픽) 능력치 차이, 스킬 설명 수치로 계산한 보스 단일 화력 순위, '
            '사냥(광역) · PvP(제어) · 파티 지원 추천 클래스, 처음 무기 고르는 기준까지 한 페이지에.')
    path = '/weapons/추천/'
    vids = [(v, t, ch) for v, t, ch, cat in re.findall(r'\["([\w-]{11})", "([^"]*(?:직업|클래스)[^"]*)", "([^"]+)", "[^"]*", "[^"]*", "([^"]+)"\]', S) if cat != '원작']
    vh = ''.join(f'<li><a href="https://www.youtube.com/watch?v={v}" target="_blank" rel="noopener">{e(t)}</a> <small class="mute">— {e(ch)}</small></li>' for v, t, ch in vids[:4])
    card = ('<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/weapons/">클래스 도감</a> › 직업 추천</p>'
            '<h1 class="gt" style="font-size:24px;margin:0 0 6px">템빨 직업 추천 · 클래스 티어</h1>'
            f'<p class="note">{TODAY.month}월 {TODAY.day}일 기준 · 게임 스킬 창에 적힌 수치만으로 계산했어요. 장비 · 갓 핸드 · 스킬 강화에 따라 실제 체감은 달라요.</p>'
            '<h2>1. 등급 티어 — 등급이 곧 성능</h2><p>템빨은 같은 무기 안에서 <b>등급 차이가 직업 차이보다 훨씬 커요</b>. 에픽에서 유니크로만 올라가도 공격 속도가 15%p 오르고 스킬이 3개에서 5개로 늘어요. 그래서 “어떤 직업이 1티어냐”보다 <b>지금 가진 가장 높은 등급</b>을 끼는 게 먼저예요.</p>'
            f'<table><thead><tr><th>등급</th><th>클래스 공통 차이 (게임 화면)</th></tr></thead><tbody>{tierrow}</tbody></table>'
            '<h2>2. 보스 단일 화력 순위 (스킬 배율 ÷ 쿨타임)</h2><p class="note">액티브 공격 스킬의 “공격력의 N% 피해”를 재사용 시간으로 나눠 더한 값이에요. 숫자가 클수록 같은 시간에 스킬로 넣는 피해가 커요(평타 · 버프 효과 제외).</p>'
            f'<table><thead><tr><th>#</th><th>클래스</th><th>무기</th><th>초당 배율 %</th><th>가장 센 스킬</th></tr></thead><tbody>{rowb}</tbody></table>'
            '<h2>3. 용도별 추천</h2>'
            '<h3>🌾 사냥 · 쌀먹 (광역 · 몬스터 추가 피해)</h3>' + li(hunt)
            + '<h3>⚔ PvP · 공성 (기절 · 속박 · 교화 + 생존기)</h3>' + li(pvp)
            + '<h3>🛡 파티 · 레이드 지원 (파티원 버프 · 회복)</h3>' + li(sup)
            + '<h2>4. 처음이라면 — 무기부터 고르는 기준</h2><ul>'
            '<li><b>대검</b>: 맨 앞에서 버티며 기절로 끊는 근접. 레전드리 서사시의 마검사(최대 HP 2,025 · 기절 스킬 3개).</li>'
            '<li><b>활</b>: 거리 두고 단일 화력. 레전드리 궁성. 위 화력 순위 상위권이 대부분 활이고, 유니크 6종 스킬이 모두 공개돼 있어요.</li>'
            '<li><b>지팡이</b>: 공식 무기 소개 기준 화상 · 동상 · 감전을 거는 광역 마법. 레전드리 지공. 유니크 스킬은 아직 공개 화면이 적어 모으는 중이에요.</li>'
            '<li><b>바이블</b>: 힐 · 버프 · 해제 서포터. 레전드리 교황. 파티 · 레이드에서 자리가 보장돼요.</li></ul>'
            '<p>클래스는 소환으로 얻고 같은 등급을 합성해 위 등급을 노려요. 유니크는 짝 에픽의 스킬 3개를 그대로 이어받으니, 노리는 유니크의 짝 에픽 스킬부터 확인해 두세요.</p>'
            + (f'<h2>5. 아직 스킬이 공개되지 않은 클래스</h2><p>{" · ".join(link(c) for c in nosk)} — 스킬 창 화면이 확인되는 대로 순위에 넣을게요.</p>' if nosk else '')
            + (f'<h2>영상으로 더 보기</h2><ul>{vh}</ul>' if vh else '')
            + '<div class="act"><a href="/quiz/">🎯 질문 5개로 내 무기 찾기 →</a><a href="/sim/">🎰 소환 · 합성 시뮬레이터 →</a><a href="/vote/">📊 다들 무슨 클래스 키워? 투표 →</a></div>'
            '<div class="rel">' + ''.join(f'<a href="{e(quote("/weapons/" + x + "/"))}">{e(x)} 클래스</a>' for x in WEPS + TIERS[:3]) + '</div></div>')
    faq = [{"@type": "Question", "name": "템빨 클래스 티어는 어떻게 되나요?", "acceptedAnswer": {"@type": "Answer", "text": '등급 순서가 곧 성능이에요: 초월자 > 레전드리 > 유니크 > 에픽 > 레어 > 노멀. 레전드리는 공격 속도 60% · 스킬 9개, 유니크는 43% · 스킬 5개, 에픽은 28% · 스킬 3개예요.'}},
           {"@type": "Question", "name": "보스 잡기 좋은 템빨 직업은?", "acceptedAnswer": {"@type": "Answer", "text": '스킬 배율 ÷ 쿨타임 기준 ' + ', '.join(c['n'] for c in burst[:3]) + ' 순으로 높아요.'}},
           {"@type": "Question", "name": "템빨 사냥(쌀먹)용 직업 추천은?", "acceptedAnswer": {"@type": "Answer", "text": '광역 공격과 몬스터 추가 피해가 있는 ' + ', '.join(c['n'] for c in hunt[:3]) + '이(가) 좋아요.'}}]
    ld = [crumbs([('대장간노트', '/'), ('클래스 도감', '/weapons/'), ('직업 추천 · 클래스 티어', path)]),
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}]
    return [page(path, title, desc, card, ld)]


urls = class_pages() + tier_pages() + reco_page()
# 도감 대표 페이지에 링크 (크롤러가 따라갈 수 있게)
wp = os.path.join(OUT, 'weapons', 'index.html'); s = open(wp, encoding='utf-8').read()
if 'aria-label="클래스별 페이지"' not in s:
    chips = ''.join(f'<a href="{e(quote(cpath(c)))}">{e(c["n"])}</a>' for c in CLS if c['tier'] in ('레전드리', '유니크', '에픽'))
    hub = ''.join(f'<a href="{e(quote("/weapons/" + x + "/"))}"><b>{e(x)}</b></a>' for x in ['추천'] + TIERS + WEPS).replace('>추천<', '>직업 추천 · 클래스 티어<')
    blk = f'<nav class="hqs" aria-label="클래스별 페이지" style="padding:12px 14px"><div class="rel">{hub}</div><p class="note" style="margin:8px 0 4px">클래스별 스킬 페이지</p><div class="rel">{chips}</div></nav>'
    s = s.replace(ANC, ANC + blk, 1).replace('</head>', CSS + '</head>', 1)
    open(wp, 'w', encoding='utf-8').write(s)
sm = os.path.join(OUT, 'sitemap.xml'); t = open(sm, encoding='utf-8').read()
add = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod><priority>0.6</priority></url>\n' for u in urls if f'<loc>{u}</loc>' not in t)
t = t.replace('</urlset>', add + '</urlset>'); open(sm, 'w', encoding='utf-8').write(t)
print('class pages:', len(urls))
