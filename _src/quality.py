"""애드센스 통과 기준 관문 (배포 때마다 마지막에 실행).

1) 하위 페이지 중복 걷어내기: /hidden/·/drops/·/titles/·/weapons/ 아래 하위 페이지는
   위쪽 「그 페이지만의 카드」만 남기고, 모든 하위 페이지에 똑같이 붙던 전체 목록·도구 화면을 뺀다
   (전체 목록은 대표 페이지 한 곳에만). 대신 대표 페이지로 가는 버튼을 단다.
2) 번역(zh-tw) 페이지는 검색 색인에서 뺀다(얇은 번역 페이지).
3) 고유한 글(사이트 전체에서 3쪽 이하에만 나오는 줄)이 MIN자 미만인 페이지는
   <meta name="robots" content="noindex,follow" data-qg="1"> 을 넣고 광고 코드를 뺀다.
   글을 보강해 MIN자를 넘으면 다음 배포 때 자동으로 풀린다.
   페이지 이름(h1)과 숫자만 바꿔 4쪽 이상에 똑같이 나오는 '틀 문장'은 고유 글로 치지 않는다.
4) 검색 제외 페이지는 sitemap.xml 에서 빼고, 다른 페이지의 zh-tw hreflang 연결도 걷어 낸다.
"""
import collections
import html
import os
import re
import sys
from urllib.parse import unquote

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
MIN = 600
STRIP = {
    'hidden': '🗺 히든 퀘스트 156개 전체 보기 · 내 진행으로 거르기 · 깬 것 체크 →',
    'drops': '🔎 드롭 찾기 전체 (보스 35 · 사냥터 95 · 아이템으로 거꾸로 찾기) →',
    'titles': '🏅 칭호 도감 전체 보기 →',
    'weapons': '⚔ 클래스 · 무기 도감 전체 보기 →',
    'starter': '📚 첫날 가이드 · 공략 전체 보기 →',
}
WHITE = {'', 'about', 'contact', 'privacy', 'terms'}
QG = '<meta name="robots" content="noindex,follow" data-qg="1">'
ADS = re.compile(r'<script async src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js\?client=ca-pub-\d+" crossorigin="anonymous"></script>')
ADS_KEEP = '<!--ads-off-qg-->'
ADS_TAG = ['']


def div_end(s, i):
    """s[i] 가 <div 로 시작할 때 짝이 맞는 </div> 끝 위치."""
    depth = 0
    for m in re.compile(r'<div\b|</div>').finditer(s, i):
        depth += 1 if m.group(0).startswith('<div') else -1
        if depth == 0:
            return m.end()
    return -1


def strip_sub(s, view):
    m = re.search(r'<section class="view[^"]*" data-v="%s"[^>]*>' % re.escape(view), s)
    if not m or 'data-qg-strip="1"' in s:
        return s, False
    sec_end = s.find('</section>', m.end())
    cands = [x for x in (s.find('<div class="hqs"', m.end(), sec_end), s.find('<article class="hqs"', m.end(), sec_end)) if x >= 0]
    if not cands:
        return s, False
    i = min(cands)
    if s.startswith('<article', i):
        j = s.find('</article>', i)
        j = j + len('</article>') if j >= 0 else -1
    else:
        j = div_end(s, i)
    if j < 0 or j > sec_end:
        return s, False
    seg = s[m.end():j]
    depth = len(re.findall(r'<div\b', seg)) - len(re.findall(r'</div>', seg))
    if depth != 2:  # band · wrap 두 겹 안이 아니면 손대지 않음
        return s, False
    cta = ('<p data-qg-strip="1" style="margin:14px 0 6px"><a href="/%s/" style="font-weight:800;font-size:15px">%s</a></p>'
           '<p class="small mute" style="margin:0 0 4px">검색 · 필터 · 내 진행 체크 같은 도구는 대표 페이지에서 한 번에 쓸 수 있어요.</p>' % (view, html.escape(STRIP[view])))
    return s[:j] + cta + '</div></div>' + s[sec_end:], True


def lines_of(s):
    b = re.sub(r'.*?<body[^>]*>', '', s, count=1, flags=re.S)
    b = re.sub(r'<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<footer.*?</footer>|<header.*?</header>|<aside.*?</aside>', '', b, flags=re.S)
    m = re.search(r'<section class="view[^"]*" data-v="[^"]*"[^>]*>(.*?)</section>', b, re.S)
    if m:
        b = m.group(1)
    b = re.sub(r'<(br|p|li|h\d|div|tr|td|section|summary)[^>]*>', '\n', b)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', b))
    out = [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n')]
    return [x for x in out if len(x) >= 8]


def name_tokens(s):
    """페이지 이름(h1) 낱말: 이름만 바꿔 끼운 틀 문장을 찾을 때 가린다."""
    v = re.search(r'<section class="view[^"]*" data-v="[^"]*"[^>]*>(.*?)</section>', s, re.S)
    h = re.search(r'<h1[^>]*>(.*?)</h1>', v.group(1) if v else s, re.S)
    name = html.unescape(re.sub(r'<[^>]+>', '', h.group(1))).strip() if h else ''
    return sorted({w for w in re.split(r'[\s·,:()\[\]「」—\-|/]+', name) if len(w) >= 2}, key=len, reverse=True)


def norm(x, toks):
    for w in toks:
        x = x.replace(w, '§')
    return re.sub(r'\d+(?:[.,]\d+)*', '0', x)


def main():
    pages = {}
    for r, _ds, fs in os.walk(OUT):
        rel = os.path.relpath(r, OUT)
        if rel.startswith(('.git', 'img', '_src', 'assets', 'data', 'backup')) or 'index.html' not in fs:
            continue
        f = os.path.join(r, 'index.html')
        s = open(f, encoding='utf-8', errors='ignore').read()
        if 'http-equiv="refresh"' in s[:6000]:
            continue
        key = '' if rel == '.' else rel
        top = key.split('/')[0]
        stripped = False
        if key.count('/') >= 1 and top in STRIP:
            s, stripped = strip_sub(s, top)
        pages[key] = [f, s, stripped]
    for _k, (_f, _s, _st) in pages.items():
        _m = ADS.search(_s)
        if _m:
            ADS_TAG[0] = _m.group(0)
            break
    freq = collections.Counter()
    fnorm = collections.Counter()
    L = {}
    N = {}
    for k, (f, s, _st) in pages.items():
        L[k] = lines_of(s)
        toks = name_tokens(s)
        N[k] = [norm(x, toks) for x in L[k]]
        for x in set(L[k]):
            freq[x] += 1
        for x in set(N[k]):
            fnorm[x] += 1
    nstrip = nqg = nfree = 0
    by = collections.Counter()
    noidx = set()
    for k, v in pages.items():
        f, s, st = v
        nstrip += st
        top = k.split('/')[0]
        uniq = sum(len(x) for x in set(L[k]) if freq[x] <= 3)
        seen = set()
        tuniq = 0
        for x, n in zip(L[k], N[k]):
            if n not in seen:
                seen.add(n)
                if fnorm[n] <= 3:
                    tuniq += len(x)
        uniq = min(uniq, tuniq)  # 이름만 바꾼 틀 문장(4쪽 이상 같은 꼴)은 고유 글로 치지 않음
        has_qg = QG in s
        other = (not has_qg) and re.search(r'<meta[^>]+robots[^>]+noindex', s[:8000])
        want = (top == 'zh-tw') or (k not in WHITE and uniq < MIN)
        if other:
            noidx.add(k)
        elif want:
            if not has_qg:
                s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + QG, 1)
            s = ADS.sub(ADS_KEEP, s)
            nqg += 1
            by[top] += 1
            noidx.add(k)
        elif has_qg:
            s = s.replace(QG, '', 1)
            if ADS_KEEP in s and ADS_TAG[0]:
                s = s.replace(ADS_KEEP, ADS_TAG[0])
            nfree += 1
        v[1] = s
    # zh-tw hreflang 연결 걷어 내기 (검색 제외 페이지를 가리키지 않게)
    for k, v in pages.items():
        if not k.startswith('zh-tw'):
            v[1] = re.sub(r'<link rel="alternate" hreflang="zh[^"]*" href="[^"]*">\s*', '', v[1])
    for k, (f, s, _st) in pages.items():
        if open(f, encoding='utf-8', errors='ignore').read() != s:
            open(f, 'w', encoding='utf-8').write(s)
    # 사이트맵 정리
    sm = os.path.join(OUT, 'sitemap.xml')
    t = open(sm, encoding='utf-8').read()

    def keep(m):
        p = unquote(m.group(1).replace('https://tempalnote.com', '')).strip('/')
        return '' if p in noidx else m.group(0)
    t2 = re.sub(r'[ \t]*<url><loc>([^<]+)</loc>.*?</url>\n?', keep, t, flags=re.S)
    if t2 != t:
        open(sm, 'w', encoding='utf-8').write(t2)
    print('quality: 중복 걷어냄 %d쪽 · 검색 제외 %d쪽 %s · 해제 %d쪽 · 사이트맵 %d → %d' % (
        nstrip, nqg, dict(by), nfree, t.count('<url>'), t2.count('<url>')))


if __name__ == '__main__':
    main()
