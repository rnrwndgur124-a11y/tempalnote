"""繁體中文 도구 페이지 + 직업 개별 페이지. gen_zhtw.py 끝에서 불러 쓴다(같은 이름공간: S, SUM, CLS, ZN, ...)."""


def build_tools(G):
    import json, re
    from urllib.parse import quote
    S, SUM, CLS, ZN, SK = G['S'], G['SUM'], G['CLS'], G['ZN'], G['SK']
    TZ, WZ, KZ, GZ, CC = G['TZ'], G['WZ'], G['KZ'], G['GZ'], G['CC']
    e, page, crumbs, pct, zn, byn, byid = G['e'], G['page'], G['crumbs'], G['pct'], G['zn'], G['byn'], G['byid']
    urls = []

    def arr(name):
        return json.loads(re.search(name + r'=(\[[^\]]*\])', S).group(1))

    def obj(name):
        return json.loads(re.sub(r'(\d+):', r'"\1":', re.search(name + r'=(\{[^;]*\});', S).group(1)))

    NORMAL, SIG, PICK = arr('const NORMAL'), arr('SIG'), arr('PICK')
    BL, PICKB = obj('const BL'), obj('const PICKB')

    # ---------- 強化模擬器 ----------
    trs = ''.join(f'<tr><td>+{i} → +{i + 1}</td><td>{NORMAL[i]}%</td><td>{SIG[i]}%</td><td>{" / ".join(str(x) for x in BL[str(i + 1)])}</td><td>{PICK[i]}%</td></tr>' for i in range(12))
    ejs = ('const N=' + json.dumps(NORMAL) + ',SG=' + json.dumps(SIG) + ',PK=' + json.dumps(PICK) + ',BL=' + json.dumps(BL) + ',PB=' + json.dumps(PICKB) + ';\n'
           + open('/home/claude/tempal/parts/zh_enhance.js', encoding='utf-8').read())
    opt = lambda a, b, sel: ''.join(f'<option value="{i}"{" selected" if i == sel else ""}>+{i}</option>' for i in range(a, b))
    body = ('<h1>裝備仔 強化模擬器・強化機率</h1><p class="note">機率依官方公告（與韓服相同）。結果為模擬，實際不會消耗道具。</p>'
            '<div class="card"><div class="row"><select id="eq"><option value="n">一般裝備</option><option value="s">招牌裝備</option><option value="p">十字鎬（失敗重置）</option></select>'
            '<select id="md"><option value="n">一般強化</option><option value="b">祝福強化</option></select></div>'
            '<div class="big" id="lv">+0</div><p class="note" id="nx" style="text-align:center"></p><div class="row" style="justify-content:center"><button id="go">強化！</button><button class="g" id="rs">重新開始</button></div>'
            '<p id="st" class="note" style="text-align:center"></p><ol class="log" id="log"></ol></div>'
            f'<div class="card"><h2 style="border:0;margin-top:0">從 +N 到目標平均要幾次？</h2><div class="row">目前 <select id="from">{opt(0, 12, 0)}</select> → 目標 <select id="to">{opt(1, 13, 9)}</select></div><div class="out" id="res"></div>'
            '<p class="note">一般強化失敗會損毀裝備，需要用新裝備從 +0 重來；「平均損毀」就是要多準備的裝備件數。</p></div>'
            f'<h2>強化機率表</h2><div class="tbl"><table><thead><tr><th>階段</th><th>一般強化</th><th>招牌裝備</th><th>祝福強化（+1 / +2 / 維持 / 損毀）</th><th>十字鎬</th></tr></thead><tbody>{trs}</tbody></table></div>'
            '<ul><li>一般強化：+5 以前 100%，+6 為 60%，之後 35% → 20% → 12% → 7% → 3% → +12 為 1%，失敗即損毀。</li>'
            '<li>祝福強化：可能一次 +2，也可能維持原等級；+6 起有損毀機率。</li><li>招牌裝備：+7 以前 100%（祝福強化 +7 以前 70% / +2 30%）。</li><li>十字鎬：失敗時重置為 +0，不會損毀。</li></ul>')
    faq = [{"@type": "Question", "name": "裝備仔強化機率是多少？", "acceptedAnswer": {"@type": "Answer", "text": "一般強化 +5 以前 100%，+6 60%、+7 35%、+8 20%、+9 12%、+10 7%、+11 3%、+12 1%，失敗會損毀裝備。"}}]
    urls.append(page('/zh-tw/enhance/', '裝備仔 強化模擬器 — 強化機率表・+12 平均要幾次・祝福強化（OVERGEARED）',
                     '《裝備仔：OVERGEARED》強化模擬器與官方強化機率表：一般強化 +6 60%～+12 1%、祝福強化 +2 與維持機率、招牌裝備、十字鎬。計算從目前等級到目標平均強化次數與要準備幾件裝備。',
                     body, [crumbs([('裝備仔攻略', '/zh-tw/'), ('強化模擬器', '/zh-tw/enhance/')]), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}], '/sim/', ejs))

    # ---------- 召喚模擬器 ----------
    kH = S.find(',HI={"C"') + 4
    HI, _ = json.JSONDecoder().raw_decode(S[kH:])
    G2 = {'레전드리': '傳說級', '유니크': '獨特級', '에픽': '史詩級', '레어': '稀有級', '노멀': '普通級'}
    TB = {'C': {G2[t]: [[ZN[n], p] for n, p in L] for t, L in SUM['C'].items()},
          'H': {G2[t]: [[ZN.get(n, n), p] for n, p in L] for t, L in HI['C'].items()}}
    tsum = ''.join(f'<tr><td>{G2[t]}</td><td>{round(sum(p for _, p in SUM["C"].get(t, [])), 6)}%</td><td>{round(sum(p for _, p in HI["C"].get(t, [])), 6)}%</td></tr>'
                   for t in ['레전드리', '유니크', '에픽', '레어', '노멀'])
    sjs = 'const T=' + json.dumps(TB, ensure_ascii=False) + ';\n' + open('/home/claude/tempal/parts/zh_summon.js', encoding='utf-8').read()
    body = ('<h1>裝備仔 職業召喚模擬器・召喚機率</h1><p class="note">依官方機率表（職業召喚，台服官方職業名稱）模擬，不會消耗任何道具。</p>'
            '<div class="card"><div class="row"><select id="bn"><option value="C">職業 1次／11次召喚券</option><option value="H">高級職業召喚券</option></select></div>'
            '<div class="row"><button data-k="1">召喚 1 次</button><button data-k="11">召喚 11 次</button><button data-k="110">110 次</button><button data-k="1100">1,100 次</button><button class="g" id="rs">清除</button></div>'
            '<p class="out" id="sum" style="font-size:16px"></p><div class="grid" id="res"></div><p class="note" id="best"></p></div>'
            f'<h2>各等級合計機率（每次）</h2><div class="tbl"><table><thead><tr><th>等級</th><th>職業召喚</th><th>高級職業召喚券</th></tr></thead><tbody>{tsum}</tbody></table></div>'
            '<p>傳說級（魔劍士・弓聖・教皇・智公）只出現在高級職業召喚券，每種 0.000009%。獨特級中精銳系配對（近衛騎士・特等射手・麗貝卡教祭司・宮廷魔法師）機率是其他獨特級的 2 倍。'
            '→ <a href="/zh-tw/classes/">職業圖鑑（全部職業與配對）</a></p>')
    faq = [{"@type": "Question", "name": "裝備仔職業召喚獨特級機率多少？", "acceptedAnswer": {"@type": "Answer", "text": "職業召喚每次獨特級合計約 " + str(round(sum(p for _, p in SUM['C']['유니크']), 4)) + "%，每種 0.002143%～0.004286%。"}}]
    urls.append(page('/zh-tw/summon/', '裝備仔 召喚模擬器 — 職業召喚機率・獨特級・傳說級 11 抽 / 110 抽（OVERGEARED）',
                     '《裝備仔：OVERGEARED》職業召喚模擬器：依官方機率表 1 抽、11 抽、110 抽、1,100 抽，台服官方職業名稱。各等級合計機率、高級職業召喚券的傳說級（魔劍士・弓聖・教皇・智公）機率。',
                     body, [crumbs([('裝備仔攻略', '/zh-tw/'), ('召喚模擬器', '/zh-tw/summon/')]), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}], '/sim/', sjs))

    # ---------- 交易所計算 ----------
    tjs = open('/home/claude/tempal/parts/zh_trade.js', encoding='utf-8').read()
    body = ('<h1>裝備仔 交易所手續費計算機</h1><p class="note">輸入值只存在這個瀏覽器。手續費率請填交易所上架畫面顯示的數字。</p>'
            '<div class="card"><h2 style="border:0;margin-top:0">賣出實收金額</h2><div class="row">總售價 <input id="p" type="number" min="0" inputmode="numeric" placeholder="例：1000"> 手續費率(%) <input id="f" type="number" min="0" max="100" step="0.1" inputmode="decimal" placeholder="上架畫面數字" style="width:120px"></div>'
            '<div class="row">想實收（選填）<input id="w" type="number" min="0" inputmode="numeric" placeholder="例：900"></div><div class="out" id="o1">—</div></div>'
            '<div class="card"><h2 style="border:0;margin-top:0">組合單價比較</h2><p class="note">同一種材料不同數量的價格，算出每個多少錢。</p>'
            + ''.join(f'<div class="row">{x} 價格 <input id="a{i}" type="number" min="0" inputmode="numeric" style="width:120px"> 數量 <input id="n{i}" type="number" min="0" inputmode="numeric" style="width:90px"></div>' for i, x in [(1, 'A'), (2, 'B'), (3, 'C')])
            + '<div class="out" id="o2">—</div></div>'
            '<ul><li>交易所在角色 <b>Lv.32</b> 開放，以鑽石買賣。</li><li>賣出多件時請填「總額」。</li><li>綁定道具無法上架。</li></ul>')
    urls.append(page('/zh-tw/trade/', '裝備仔 交易所手續費計算機 — 實收金額・上架價格・單價比較（OVERGEARED）',
                     '《裝備仔：OVERGEARED》交易所計算機：扣掉手續費實收多少、想拿到多少要上架多少、不同數量組合的單價比較。交易所 Lv.32 開放。',
                     body, [crumbs([('裝備仔攻略', '/zh-tw/'), ('交易所計算機', '/zh-tw/trade/')])], '/trade/', tjs))

    # ---------- 職業個別頁 ----------
    def zslug(c):
        return ZN[c['n']] + ('-傳說級' if c['n'] == '서사시의 마검사' else '')

    for c in CLS:
        if c['tier'] not in ('레전드리', '유니크', '에픽'):
            continue
        path = '/zh-tw/classes/' + zslug(c) + '/'
        sks = [x for x in (c.get('sk') or []) if x]
        fr = byn.get(c.get('from')) if c.get('from') else None
        up = byid.get(c.get('up')) if c.get('up') else None
        if c['n'] == '초월자':
            sb = '<p>融合 4 種傳說級職業後開放，可使用 4 種傳說級職業的全部技能。</p>'
        elif sks:
            sb = ''
            for x in sks:
                z = SK.get(x['n'])
                sb += (f'<div class="sk"><b>{e(z[0]) if z else e(x["n"])}</b> <span class="note">（韓服：{e(x["n"])}）</span> <span class="chip">{KZ.get(x["kind"], x["kind"])}</span>'
                       + (f'<span class="chip">{GZ.get(x["tag"], x["tag"])}</span>' if x.get('tag') else '')
                       + (f'<span class="note"> · 繼承自{e(ZN.get(x["src"], x["src"]))}</span>' if x.get('src') and x['src'] != c['n'] else '')
                       + f'<br>{e(z[1]) if z else e(x["d"])}' + (f'<div class="mc">MP {x["mp"]} · 冷卻 {x["cd"]} 秒</div>' if x.get('mp') else '') + '</div>')
        else:
            sb = '<p class="note">此職業的技能畫面尚未公開，確認後更新。' + (f'獨特級會繼承配對史詩級 <b>{e(ZN[fr["n"]])}</b> 的 3 個技能。' if fr else '') + '</p>'
        st = c.get('st')
        stt = '<p>基本能力值：力量 {} · 敏捷 {} · 智力 {} · 體力 {}</p>'.format(*st['base']) if st and len(st.get('base') or []) == 4 else ''
        pr = ' · '.join(x for x in [f'職業召喚 {pct(c["p"])}' if c.get('p') is not None else '', f'高級職業召喚券 {pct(c["ph"])}' if c.get('ph') is not None else ''] if x)
        rel = '、'.join(f'<a href="/zh-tw/classes/{quote(zslug(x))}/">{e(ZN[x["n"]])}</a>' for x in CLS if x['w'] == c['w'] and x['tier'] in ('레전드리', '유니크', '에픽') and x is not c)
        nm = zn(c)
        body = (f'<p class="note"><a href="/zh-tw/">裝備仔攻略</a> › <a href="/zh-tw/classes/">職業圖鑑</a> › {e(nm)}</p><h1>{e(nm)} 技能・資訊</h1>'
                f'<p><span class="chip {CC[c["tier"]]}">{TZ[c["tier"]]}</span><span class="chip">{WZ[c["w"]]}</span><span class="chip">韓服：{e(c["n"])}</span>' + (f'<span class="chip">技能 {len(sks)} 個</span>' if sks else '') + '</p>'
                + stt + (f'<p class="note">官方召喚機率（每次）：{pr}</p>' if pr else '')
                + (f'<p>配對史詩級：<a href="/zh-tw/classes/{quote(zslug(fr))}/">{e(ZN[fr["n"]])}</a>（繼承其 3 個技能）</p>' if fr else '')
                + (f'<p>上位獨特級：<a href="/zh-tw/classes/{quote(zslug(up))}/">{e(ZN[up["n"]])}</a></p>' if up else '')
                + f'<h2>職業技能</h2>{sb}<h2>同武器職業</h2><p>{rel}</p><p><a href="/zh-tw/summon/">召喚模擬器 →</a>　<a href="/zh-tw/enhance/">強化模擬器 →</a></p>')
        act = [x for x in sks if x['kind'] == '액티브']
        desc = (f'《裝備仔：OVERGEARED》{TZ[c["tier"]]}{WZ[c["w"]]}職業「{nm}」'
                + (f'技能 {len(sks)} 個：' + '、'.join((SK.get(x['n']) or [x['n']])[0] + f'（MP {x["mp"]}・{x["cd"]}秒）' for x in act[:3]) if sks else '資訊')
                + (f'。配對史詩級 {ZN[fr["n"]]}' if fr else '') + (f'。官方召喚機率 {pr}' if pr else '') + '。')
        title = f'裝備仔 {nm} 技能 — {TZ[c["tier"]]}{WZ[c["w"]]}職業' + ('・MP・冷卻時間' if sks else '・配對・召喚機率')
        ko = '/weapons/' + quote(re.sub(r'[\s/·:,()\[\]「」<>?#%&"\']+', '-', c['n']).strip('-')) + '/'
        urls.append(page(path, title, desc, body, [crumbs([('裝備仔攻略', '/zh-tw/'), ('職業圖鑑', '/zh-tw/classes/'), (nm, path)])], ko))
    return urls
