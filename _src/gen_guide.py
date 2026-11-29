"""「템빨 공략」 검색용 총정리 글 페이지: /starter/총정리/
레벨 구간별 사냥터 · 열리는 기능 · 보스 · 던전 · 핵심 시스템을 한 글로 묶고 도구 페이지로 이어 준다.
틀은 /starter/index.html. sitemap.xml 에도 추가."""
import json, os, re, sys, html, datetime
from urllib.parse import quote

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
BASE = 'https://tempalnote.com'
SRC = '/home/claude/tempal/'
LP = json.load(open(SRC + 'data/lvplan.json', encoding='utf-8'))
HQ = json.load(open(SRC + 'data/hidden.json', encoding='utf-8'))
S = open(SRC + 'index.html', encoding='utf-8').read()
TPL = open(os.path.join(OUT, 'starter', 'index.html'), encoding='utf-8').read()
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date()
e = lambda x: html.escape(str(x if x is not None else ''), quote=True)
ANC = '<div class="ph"><span class="med lg"><svg><use href="#i-guide"/></svg></span><h1 class="gt">첫날 가이드</h1></div>'
CSS = ('<style>.hqs{border:1px solid var(--gold);border-radius:16px;background:#0d1626;padding:16px 16px 12px;margin:0 0 16px;line-height:1.7}'
       '.hqs h2{margin:18px 0 8px;font-size:18px}.hqs .bc{font-size:12.5px;color:var(--mute);margin:0 0 8px}.hqs .bc a{color:inherit}'
       '.hqs table{width:100%;border-collapse:collapse;font-size:13.5px;margin:6px 0}.hqs th,.hqs td{border-bottom:1px solid var(--line2);padding:6px;text-align:left;vertical-align:top}'
       '.hqs th{color:var(--mute)}.hqs ol,.hqs ul{padding-left:20px;margin:4px 0 8px}.hqs .note{font-size:12.5px;color:var(--mute)}'
       '.hqs .toc{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.hqs .toc a{font-size:12.5px;padding:4px 10px;border-radius:12px;border:1px solid var(--line2);text-decoration:none}</style>')

# 지역별 필드 사냥터 (보스 · 특수 구역 = 형식 1 제외, 던전 = 형식 3 중 던전 이름 제외)
DUN = {'골렘의 미궁', '야탄 신전 1실', '야탄 신전 2실', '야탄 신전 3실', '9번 뱀파이어 도시', '13번 뱀파이어 도시'}
reg = {}
for n, r, lo, hi, xp, ty in LP['g']:
    if ty == 1 or r in DUN: continue
    reg.setdefault(r, []).append((lo, n))
rows = ''
for r, L in sorted(reg.items(), key=lambda kv: min(x[0] for x in kv[1])):
    L.sort()
    rows += f'<tr><td><b>Lv.{L[0][0]}~{L[-1][0]}</b></td><td>{e(r)}</td><td>' + ' → '.join(f'{e(n)} <small class="mute">{lo}</small>' for lo, n in L) + '</td></tr>'
dun = {}
for n, r, lo, hi, xp, ty in LP['g']:
    if r in DUN: dun.setdefault(r, []).append(lo)
drows = ''.join(f'<li><b>{e(r)}</b> — Lv.{min(v)}~{max(v)}</li>' for r, v in sorted(dun.items(), key=lambda kv: min(kv[1])))
ul = ' · '.join(f'{e(n)} <b>Lv.{lv}</b>' for n, lv in LP['ul'])
uq = ''.join(f'<li><b>{e(n)}</b> — {e(q)}</li>' for n, q in LP['uq'])
fb = [b for b in LP['b'] if b[1] == '필드 보스']
oc = [b for b in LP['b'] if b[1] == '오염된 존재']
fbr = ''.join(f'<li><b>{e(b[0])}</b> Lv.{b[2]} — {e(b[3])}</li>' for b in fb)
nq = len(HQ['q'])
title = f'템빨 공략 총정리 — 레벨 구간별 사냥터 · 열리는 기능 · 보스 · 던전 · 히든 퀘스트 ({TODAY.year}년 {TODAY.month}월)'
desc = (f'템빨: 오버기어드 공략을 한 페이지에: 레벨 구간별 사냥터와 지역 순서, Lv.20~45 열리는 기능(비접속 모드 30 · 거래소 32 · 던전 35 · 잠재력 45), '
        f'필드 보스 {len(fb)}마리 · 오염된 존재 {len(oc)}마리 위치, 던전 레벨, 히든 퀘스트 {nq}개 · 데이터 큐브 70개, 강화 확률과 매일 할 일.')
path = '/starter/총정리/'
toc = ''.join(f'<a href="#g{i}">{t}</a>' for i, t in enumerate(['레벨 구간', '열리는 기능', '보스', '던전', '히든 · 큐브', '강화 · 성장', '매일 할 일', '막힐 때'], 1))
card = ('<article class="hqs"><p class="bc"><a href="/">대장간노트</a> › <a href="/starter/">공략 · 초보 가이드</a> › 공략 총정리</p>'
        '<h1 class="gt" style="font-size:24px;margin:0 0 6px">템빨 공략 총정리</h1>'
        f'<p class="note">{TODAY.month}월 {TODAY.day}일 기준 · 게임 화면과 공식 공지로 확인한 숫자만 썼어요. 각 항목의 → 링크에서 계산기 · 지도 · 체크리스트로 바로 이어져요.</p>'
        f'<nav class="toc">{toc}</nav>'
        '<h2 id="g1">1. 레벨 구간별 사냥터 · 지역 순서</h2><p>메인 퀘스트를 따라가면 지역이 아래 순서로 열려요. 숫자는 사냥터 몬스터 레벨이에요. 시간당 경험치는 아래 계산기로 비교해 보세요.</p>'
        f'<table><thead><tr><th>레벨</th><th>지역</th><th>사냥터 (몬스터 레벨)</th></tr></thead><tbody>{rows}</tbody></table>'
        '<p>→ <a href="/hunt/">사냥터 61곳 · 시간당 경험치 계산기</a> · <a href="/lvplan/">내 레벨 넣고 할 일 보기</a> · <a href="/map/">월드맵</a></p>'
        f'<h2 id="g2">2. 레벨 · 퀘스트로 열리는 기능</h2><p>{ul}</p><ul>{uq}</ul>'
        '<p>비접속 모드(Lv.30)는 최대 12시간이라 자기 전에 켜 두는 게 기본이에요. 거래소(Lv.32)가 열리면 수수료를 빼고 받는 금액부터 확인하세요. → <a href="/trade/">거래소 수수료 계산기</a></p>'
        f'<h2 id="g3">3. 보스 — 필드 보스 {len(fb)} · 오염된 존재 {len(oc)}</h2><ul>{fbr}</ul>'
        f'<p>오염된 존재는 Lv.{min(b[2] for b in oc)}({e(oc[0][0])})부터 Lv.85까지 사냥터 곳곳에 있어요. → <a href="/timer/">보스 타이머 (처치 시각 공유)</a> · <a href="/drops/">보스 드롭 찾기</a></p>'
        f'<h2 id="g4">4. 던전</h2><ul>{drows}</ul><p>→ <a href="/dungeon/">던전 층별 몬스터 · 경험치 · 드롭</a></p>'
        f'<h2 id="g5">5. 히든 퀘스트 {nq}개 · 데이터 큐브 70개</h2><p>히든 퀘스트는 메인 퀘스트 몇 장을 깨야 열리는지가 정해져 있어요. 지역마다 데이터 큐브 5개가 숨어 있고, 다 찾으면 아카이브 보상(소환권 · 탐험의 증표)을 받아요. 무과금 유저들이 “늦게 챙겨서 후회한 것”으로 자주 꼽는 콘텐츠라, 지역을 넘어가기 전에 체크해 두세요.</p>'
        '<p>→ <a href="/hidden/">히든 퀘스트 내 진행으로 걸러 보기</a> · <a href="/archive/">데이터 큐브 70곳</a> · <a href="/here/">지금 지역에서 남은 것만 보기</a></p>'
        '<h2 id="g6">6. 강화 · 성장</h2><ul><li>장비 일반 강화: <b>+5까지 100%</b>, +6부터 60%로 떨어지고 실패하면 파괴돼요. 비싼 장비는 축복 강화 · 파괴 보호를 먼저 계산해 보세요.</li>'
        '<li>오버기어드 슬롯 · 스킬 강화 · 잠재력(Lv.45) · 무기 개조 · 갓 핸드 마스터리는 골드와 재료가 많이 들어요. 목표 단계까지 평균 비용을 보고 순서를 정하세요.</li>'
        '<li>수집 1,091개는 필요한 장비를 등록하면 능력치가 붙어요. 원하는 능력치(명중 · 공격력 등)를 주는 수집을 효과 큰 순으로 골라 보세요.</li></ul>'
        '<p>→ <a href="/prob/">강화 확률표</a> · <a href="/calc/">강화 기대값 계산기</a> · <a href="/growth/">성장 계산기</a> · <a href="/collect/">수집 플래너</a> · <a href="/weapons/%EC%B6%94%EC%B2%9C/">직업 추천 · 클래스 티어</a></p>'
        '<h2 id="g7">7. 매일 할 일</h2><p>일일 콘텐츠는 매일 <b>오전 5시</b>에 초기화돼요. 기본 숙제는 일일 미션 · 히든 퀘스트 · 던전(골렘의 미궁 · 야탄 신전) · 오염된 존재 · 인마대전 · 장비 분해 · 왕실 무기고 납품(+6 이상) · 오버기어드 강화 · 차원 리그 · 비접속 모드예요. 쿠폰은 공식 공지에 올라온 것만 쓰세요.</p>'
        '<p>→ <a href="/homework/">숙제 체크리스트</a> · <a href="/coupons/">쿠폰 · 이벤트</a> · <a href="/daily/">오늘의 퀴즈</a></p>'
        '<h2 id="g8">8. 막힐 때</h2><p>Lv.43~45와 49는 많이 막히는 구간이에요. 이때는 히든 퀘스트 경험치 보상 · 던전 · 비접속 모드를 같이 쓰는 게 빨라요. 첫 주 체크리스트와 무기 고르기는 첫날 가이드에 있어요.</p>'
        '<p>→ <a href="/starter/">첫날 가이드 · 첫 주 체크리스트</a> · <a href="/faq/">자주 묻는 질문</a> · <a href="/videos/">조회수 1만+ 공략 영상</a></p></article>')
faq = [{"@type": "Question", "name": "템빨 레벨업 순서(사냥터 지역 순서)는?", "acceptedAnswer": {"@type": "Answer", "text": ' → '.join(r for r, L in sorted(reg.items(), key=lambda kv: min(x[0] for x in kv[1])))}},
       {"@type": "Question", "name": "템빨 거래소 · 던전 · 비접속 모드는 몇 레벨에 열리나요?", "acceptedAnswer": {"@type": "Answer", "text": ', '.join(f'{n} Lv.{lv}' for n, lv in LP['ul'])}},
       {"@type": "Question", "name": "템빨 필드 보스 위치는?", "acceptedAnswer": {"@type": "Answer", "text": ', '.join(f'{b[0]} Lv.{b[2]} {b[3]}' for b in fb)}}]
ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "대장간노트", "item": BASE + '/'},
    {"@type": "ListItem", "position": 2, "name": "공략 · 초보 가이드", "item": BASE + '/starter/'},
    {"@type": "ListItem", "position": 3, "name": "공략 총정리", "item": BASE + quote(path)}]},
      {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "inLanguage": "ko", "dateModified": TODAY.isoformat(),
       "author": {"@type": "Organization", "name": "템빨 : 대장간노트"}, "mainEntityOfPage": BASE + quote(path)},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}]
s = TPL
url = BASE + quote(path)
s = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', s, count=1)
s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', s, count=1)
s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', s, count=1)
s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', s, count=1)
s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', s, count=1)
s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', s, count=1)
s = s.replace('</head>', CSS + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></head>', 1)
assert ANC in s
s = s.replace(ANC, card + ANC.replace('<h1 class="gt">', '<h2 class="gt" style="font-size:22px">').replace('</h1>', '</h2>'), 1)
d = os.path.join(OUT, 'starter', '총정리'); os.makedirs(d, exist_ok=True)
open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)
# 첫날 가이드에서 총정리로 링크
sp = os.path.join(OUT, 'starter', 'index.html'); t = open(sp, encoding='utf-8').read()
if 'href="/starter/%EC%B4%9D%EC%A0%95%EB%A6%AC/"' not in t:
    t = t.replace(ANC, ANC + '<p style="margin:-4px 0 12px"><a href="/starter/%EC%B4%9D%EC%A0%95%EB%A6%AC/" style="font-weight:800">📚 템빨 공략 총정리 — 레벨 구간 · 보스 · 던전 · 히든 · 강화 한 페이지 →</a></p>', 1)
    open(sp, 'w', encoding='utf-8').write(t)
sm = os.path.join(OUT, 'sitemap.xml'); t = open(sm, encoding='utf-8').read()
if f'<loc>{url}</loc>' not in t:
    t = t.replace('</urlset>', f'  <url><loc>{url}</loc><lastmod>{TODAY.isoformat()}</lastmod><priority>0.8</priority></url>\n</urlset>'); open(sm, 'w', encoding='utf-8').write(t)
print('guide page ok')
