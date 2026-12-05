"""히든 퀘스트마다 · 지역마다 검색용 정적 페이지를 만든다.
/hidden/<지역>/            지역 히든 퀘스트 목록 + 데이터 큐브 5곳
/hidden/<지역>/<퀘스트>/   퀘스트 하나 (열리는 때 · 시작 위치 · 조건 · 단계별 보상)
틀은 이미 만들어진 /hidden/index.html 을 쓰고, 화면 위쪽에 정적 카드를 끼워 넣는다. sitemap.xml 에도 추가."""
import json, os, re, sys, html, datetime
from urllib.parse import quote

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
BASE = 'https://tempalnote.com'
SRC = '/home/claude/tempal/'
H = json.load(open(SRC + 'data/hidden.json', encoding='utf-8'))
S = open(SRC + 'index.html', encoding='utf-8').read()
CUBE = json.loads(re.search(r'const CUBE=(\{.*?\});\n', S).group(1))
MAIN = H['main']
TPL = open(os.path.join(OUT, 'hidden', 'index.html'), encoding='utf-8').read()
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()
e = lambda x: html.escape(str(x if x is not None else ''), quote=True)


def slug(s):
    s = re.sub(r'[\s/·:,()\[\]「」<>?#%&"\']+', '-', s.strip()).strip('-')
    return s or 'q'


def num(n):
    return f'{n:,}'


def mq(code):
    return f'메인 [{code}]' + (f' 「{MAIN[code]}」' if code in MAIN else '')


def conds(cs):
    out = []
    for c in cs:
        if c[0] == 'm':
            out.append(mq(c[1]) + ' 완료')
        elif c[0] == 'c':
            out.append(f'단서 「{c[1]}」' + (f' ({c[2]})' if len(c) > 2 and c[2] else ''))
        elif c[0] == 'p':
            out.append(f'선행 퀘스트 「{c[1]}」')
        else:
            out.append(' · '.join(str(x) for x in c[1:] if x))
    return out


def reward(r):
    exp, gold, coin = r[0], r[1], r[2]
    items = r[4] if len(r) > 4 else []
    p = []
    if exp: p.append(f'경험치 {num(exp)}')
    if gold: p.append(f'골드 {num(gold)}')
    if coin: p.append(f'템빨 코인 {num(coin)}')
    p += [str(x) for x in items]
    return ' · '.join(p)


QS = H['q']
by_region = {}
for i, q in enumerate(QS):
    by_region.setdefault(q[0], []).append(q)
used = {}
paths = {}
for q in QS:
    s = slug(q[1]); k = (q[0], s)
    if k in used:
        used[k] += 1; s = f'{s}-{used[k]}'
    else:
        used[k] = 1
    paths[id(q)] = f'/hidden/{slug(q[0])}/{s}/'

CSS = ('<style>.hqs ol.stp{margin:4px 0 2px;padding-left:20px;font-size:13.5px}.hqs ol.stp li{margin:1px 0}.hqs{border:1px solid var(--gold);border-radius:16px;background:#0d1626;padding:16px 16px 12px;margin:0 0 16px}'
       '.hqs h2{margin:0 0 6px;font-size:21px}.hqs .bc{font-size:12.5px;color:var(--mute);margin:0 0 8px}.hqs .bc a{color:inherit}'
       '.hqs .meta{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}.hqs .meta span{font-size:12.5px;padding:3px 9px;border-radius:10px;background:#ffffff10}'
       '.hqs ol{margin:0 0 8px;padding-left:20px}.hqs ol li{margin:0 0 10px;line-height:1.65}.hqs ol b{font-size:15px}'
       '.hqs .rw{color:#ffd27a}.hqs .rel{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}.hqs .rel a{font-size:12.5px;padding:4px 10px;border-radius:12px;border:1px solid var(--line2);text-decoration:none}'
       '.hqs .act{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 2px}.hqs .act a{font-size:13px;font-weight:800}</style>')


def page(path, title, desc, card, ld):
    s = TPL
    url = BASE + quote(path)
    s = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', s, count=1)
    s = s.replace('</head>', CSS + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></head>', 1)
    a = '<div class="ph"><span class="med lg"><svg><use href="#i-map"/></svg></span><h1 class="gt">히든 퀘스트 156개</h1></div>'
    assert a in s, 'anchor'
    s = s.replace(a, card + a.replace('<h1 class="gt">', '<h2 class="gt" style="font-size:22px">').replace('</h1>', '</h2>'), 1)
    d = os.path.join(OUT, path.strip('/'))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)
    return url


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + quote(u)} for i, (n, u) in enumerate(items)]}


def MODE(m):
    a = {'o': '원래 차원에서 진행', 'a': '어느 차원에서든 진행', 'd': '다른 차원에서 진행(차원 이동 뒤)'}.get((m or ' ')[0], '')
    b = {'t': '퀘스트 추적창에서 완료', 'z': '목표를 채우면 자동 완료'}.get((m or '  ')[1:2], '')
    return ' · '.join(x for x in (a, b) if x)



def steps_li(steps):
    li = ''
    for n, st in enumerate(steps, 1):
        cs = conds(st[2]); sp = st[3]
        li += (f'<li><b>{e(st[0])}</b><br>시작: {e(sp[0])}' + (f' — {e(sp[1])}' if sp[1] else '')
               + (f'<br>조건: {e(" · ".join(cs))}' if cs else '')
               + (('<br><b>진행 순서</b><ol class="stp">' + ''.join(f'<li>{e(x[0])}' + (f' <small class="mute">— {e(x[1])}</small>' if len(x) > 1 and x[1] else '') + '</li>' for x in st[5]) + '</ol>') if len(st) > 5 and st[5] else '')
               + (f'<br><small class="mute">⚙ {MODE(st[6])}</small>' if len(st) > 6 and st[6] else '')
               + (f'<br><span class="rw">보상: {e(reward(st[4]))}</span>' if reward(st[4]) else '') + '</li>')
    return li


urls = []
for rg, qs in by_region.items():
    rpath = f'/hidden/{slug(rg)}/'
    cubes = CUBE.get(rg, [])
    # 퀘스트 페이지
    for q in qs:
        name, mreq, steps = q[1], q[2], q[4]
        path = paths[id(q)]
        first = steps[0] if steps else None
        start = first[3] if first else ['', '', []]
        tot = [0, 0, 0]
        for st in steps:
            for i in range(3): tot[i] += (st[4][i] or 0)
        li = steps_li(steps)
        rel = [x for x in qs if x is not q][:14]
        relh = ''.join(f'<a href="{e(quote(paths[id(x)]))}">{e(x[1])}</a>' for x in rel)
        when = mq(mreq) + ' 이후' if mreq else '처음부터'
        title = f'템빨 히든퀘스트 「{name}」 — {rg} 시작 위치 · 조건 · 진행 순서 · 보상'
        desc = (f'템빨: 오버기어드 {rg} 히든 퀘스트 「{name}」({len(steps)}단계): {when} 열림. '
                + (f'{start[0]}' + (f' — {start[1]}' if start[1] else '') + '에서 시작. ' if start[0] else '')
                + f'단계별 조건 · 진행 순서 · 보상(경험치 {num(tot[0])}' + (f' · 템빨 코인 {num(tot[2])}' if tot[2] else '') + ')을 정리했어요.')
        card = (f'<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/hidden/">히든 퀘스트</a> › <a href="{e(quote(rpath))}">{e(rg)}</a></p>'
                f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">「{e(name)}」 히든 퀘스트</h1>'
                f'<div class="meta"><span>📍 {e(rg)}</span><span>🔓 {e(when)}</span><span>{len(steps)}단계</span>'
                + (f'<span>경험치 합계 {num(tot[0])}</span>' if tot[0] else '') + (f'<span>템빨 코인 {num(tot[2])}</span>' if tot[2] else '')
                + f'</div><ol>{li}</ol>'
                f'<div class="act"><a href="/map/?hq={e(quote(rg + "|" + name))}">🗺 월드맵에서 시작 위치 보기 →</a><a href="{e(quote(rpath))}">{e(rg)} 히든 퀘스트 전체 · 데이터 큐브 →</a></div>'
                + (f'<p class="small mute" style="margin:10px 0 4px">같은 지역 히든 퀘스트</p><div class="rel">{relh}</div>' if relh else '')
                + '<p class="small mute" style="margin:10px 0 0">내 메인 퀘스트 진행으로 지금 할 수 있는 히든만 거르거나 깬 퀘스트를 체크하려면 <a href="/hidden/">히든 퀘스트 전체</a>에서 할 수 있어요(체크는 이 기기에 저장).</p></div>')
        ld = [crumbs([('대장간노트', '/'), ('히든 퀘스트', '/hidden/'), (rg, rpath), (name, path)]),
              {"@context": "https://schema.org", "@type": "HowTo", "name": f'템빨 히든 퀘스트 「{name}」 하는 법', "description": desc,
               "step": [{"@type": "HowToStep", "name": st[0], "text": (st[3][0] + (' — ' + st[3][1] if st[3][1] else '') + (' / 조건: ' + ' · '.join(conds(st[2])) if st[2] else '') + (' / 진행: ' + ' → '.join(x[0] for x in st[5]) if len(st) > 5 and st[5] else ''))} for st in steps]}]
        urls.append(page(path, title, desc, card, ld))
    # 지역 페이지
    rows = ''.join(f'<li style="margin:0 0 14px"><a href="{e(quote(paths[id(q)]))}"><b>{e(q[1])}</b></a> <small class="mute">· {e(mq(q[2]) + " 이후" if q[2] else "처음부터")} · {len(q[4])}단계'
                   + (f' · 시작 {e(q[4][0][3][0])}' if q[4] and q[4][0][3][0] else '') + '</small>'
                   + (f'<ol style="margin:6px 0 0;padding-left:20px;font-size:14px">{steps_li(q[4])}</ol>' if q[4] else '') + '</li>' for q in qs)
    cl = ''.join(f'<li>{i + 1}. {re.sub(r"<[^>]+>", "", c)}</li>' for i, c in enumerate(cubes))
    rt = [sum((st[4][i] or 0) for q in qs for st in q[4]) for i in range(4)]
    nst = sum(len(st[5]) for q in qs for st in q[4] if len(st) > 5 and st[5])
    ndim = sum(1 for q in qs for st in q[4] if len(st) > 6 and (st[6] or ' ')[0] == 'd')
    rsum = (f'<p class="small" style="margin:4px 0 10px">{e(rg)} 히든을 전부 깨면 <b>경험치 {num(rt[0])}</b> · 골드 {num(rt[1])}' + (f' · <b>템빨 코인 {num(rt[2])}</b>' if rt[2] else '') + (f' · 탐험의 증표 {rt[3]}' if rt[3] else '')
            + f'. 진행 순서 {nst}개를 단계마다 적었어요' + (f' · 다른 차원에서만 되는 퀘스트 {ndim}개' if ndim else '') + '.</p>')
    title = f'템빨 {rg} 히든퀘스트 {len(qs)}개' + (' · 데이터 큐브 5곳 위치' if cubes else '') + ' — 시작 위치 · 보상'
    desc = f'템빨: 오버기어드 {rg} 히든 퀘스트 {len(qs)}개를 열리는 순서대로 정리' + (f'하고, {rg} 데이터 큐브 {len(cubes)}곳이 어느 사냥터에 있는지 월드맵과 함께 보여 줘요.' if cubes else '했어요.')
    card = (f'<div class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/hidden/">히든 퀘스트</a> › {e(rg)}</p>'
            f'<h1 class="gt" style="font-size:24px;margin:0 0 6px">{e(rg)} 히든 퀘스트 {len(qs)}개' + (' · 데이터 큐브' if cubes else '') + '</h1>'
            + rsum + f'<ol style="list-style:none;padding-left:0">{rows}</ol>'
            + (f'<h3 style="margin:12px 0 6px;font-size:16px">📦 {e(rg)} 데이터 큐브 {len(cubes)}곳</h3><ul style="margin:0 0 8px;padding-left:18px">{cl}</ul>' if cubes else '')
            + f'<div class="act"><a href="/map/?r={e(quote(rg))}">🗺 월드맵에서 {e(rg)} 보기 (큐브 · 히든 위치 체크) →</a><a href="/archive/">탐사 · 아카이브 →</a></div></div>')
    ld = [crumbs([('대장간노트', '/'), ('히든 퀘스트', '/hidden/'), (rg, rpath)]),
          {"@context": "https://schema.org", "@type": "ItemList", "name": f'{rg} 히든 퀘스트', "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": q[1], "url": BASE + quote(paths[id(q)])} for i, q in enumerate(qs)]}]
    urls.append(page(rpath, title, desc, card, ld))

# 히든 퀘스트 대표 페이지에 지역 링크 (크롤러가 따라갈 수 있게)
hp = os.path.join(OUT, 'hidden', 'index.html'); s = open(hp, encoding='utf-8').read()
chips = ''.join(f'<a href="{e(quote("/hidden/" + slug(rg) + "/"))}">{e(rg)} {len(qs)}</a>' for rg, qs in by_region.items())
blk = f'<nav class="hqs" aria-label="지역별 히든 퀘스트" style="padding:12px 14px"><p class="small mute" style="margin:0 0 6px">지역별 히든 퀘스트 · 데이터 큐브 페이지</p><div class="rel">{chips}</div></nav>'
a = '<div class="card" style="margin-bottom:14px;border-color:var(--gold)">'
if 'aria-label="지역별 히든 퀘스트"' not in s and a in s:
    s = s.replace(a, blk + a, 1).replace('</head>', CSS + '</head>', 1)
    open(hp, 'w', encoding='utf-8').write(s)
# sitemap
sm = os.path.join(OUT, 'sitemap.xml'); t = open(sm, encoding='utf-8').read()
add = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.6</priority></url>\n' for u in urls if u not in t)
t = t.replace('</urlset>', add + '</urlset>'); open(sm, 'w', encoding='utf-8').write(t)
print('hidden pages:', len(urls))
