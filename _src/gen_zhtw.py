"""繁體中文(台港澳 《裝備仔：OVERGEARED》) 페이지를 만든다.
/zh-tw/          攻略總整理 (開服 · 重置時間 · 四種武器 · 職業結構 · 開放等級 · 迷宮 · 優惠券 · FAQ)
/zh-tw/classes/  職業圖鑑 101 種 (台服官方名稱 = 官方機率表順序 대응, 技能說明 = 韓服原文 번역)
/zh-tw/events/   台服進行中活動 (官方公告 기준 기간 · 보상)
용어는 대만 공식 사이트(tw.nexon.com/overgeared) · 공식 확률표(zh_TW) 표기를 따른다. 단독 HTML(사이트 SPA 아님)."""
import json, os, re, sys, html, datetime
from urllib.parse import quote

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
BASE = 'https://tempalnote.com'
SRC = '/home/claude/tempal/'
S = open(SRC + 'index.html', encoding='utf-8').read()
a = S.find('const CLS=') + len('const CLS=')
CLS, _ = json.JSONDecoder().raw_decode(S[a:])
k = S.find('const SUM=') + len('const SUM='); SUM, _ = json.JSONDecoder().raw_decode(S[k:])
SK = json.load(open(SRC + 'data/skills_zh.json', encoding='utf-8'))
LP = json.load(open(SRC + 'data/lvplan.json', encoding='utf-8'))
TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).date()
e = lambda x: html.escape(str(x if x is not None else ''), quote=True)

# 대만 공식 확률표(職業召喚, zh_TW)의 순서 = 한국 공식 확률표 순서
TW = {
 '유니크': '近衛騎士 特等射手 麗貝卡教祭司 宮廷魔法師 粉碎者 血腥戰士 暴君 破壞戰車 鐵甕城 狙擊手 風暴射手 神弓 德比里翁的使者 紅焰之箭 異教徒審問官 光之賢者 使徒 加里溫的使者 女神的代理人 大魔法師 流向支配者 酷寒的魔法師 風暴術士 爆裂術士',
 '에픽': '精銳戰士 精銳弓箭手 精銳祭司 精銳魔法師 破壞者 魔劍士 狂戰士 大劍術士 守護騎士 遊俠 風行者 名射手 魔物獵人 火焰射手 求道者 朱達爾教祭司 武僧 多米尼恩教祭司 聖者 複合術士 氣功術士 冰雪術士 風之術士 火焰術士',
 '레어': '中級戰士 無名戰士 熟練的戰士 中級弓箭手 無名弓箭手 熟練的弓箭手 中級祭司 無名祭司 熟練的祭司 中級魔法師 無名魔法師 熟練的魔法師 中級騎士 無名騎士 熟練的騎士 中級射手 無名射手 熟練的射手 中級聖職者 無名聖職者 熟練的聖職者 中級魔導士 無名魔導士 熟練的魔導士',
 '노멀': '初級鬥士 菜鳥鬥士 見習鬥士 初級獵人 菜鳥獵人 見習獵人 初級治療師 菜鳥治療師 見習治療師 初級魔力術士 菜鳥魔力術士 見習魔力術士 初級傭兵 菜鳥傭兵 見習傭兵 初級追蹤者 菜鳥追蹤者 見習追蹤者 初級修行者 菜鳥修行者 見習修行者 初級咒術師 菜鳥咒術師 見習咒術師',
}
ZN = {'서사시의 마검사': '魔劍士', '궁성': '弓聖', '교황': '教皇', '지공': '智公', '초월자': '超越者'}
for t, s in TW.items():
    kr = [x[0] for x in SUM['C'][t]]; zh = s.split()
    assert len(kr) == len(zh) == 24, t
    ZN.update(dict(zip(kr, zh)))
for c in CLS: assert c['n'] in ZN, c['n']
TZ = {'레전드리': '傳說級', '유니크': '獨特級', '에픽': '史詩級', '레어': '稀有級', '노멀': '普通級'}
WZ = {'대검': '大劍', '활': '弓箭', '지팡이': '法杖', '바이블': '聖典', '전 무기': '全武器'}
KZ = {'액티브': '主動', '패시브': '被動'}
GZ = {'공격': '攻擊', '버프': '增益', '회복': '恢復'}
byn = {c['n']: c for c in CLS}
byid = {c['id']: c for c in CLS}


def zn(c):
    n = ZN[c['n']]
    return n + ('（傳說級）' if c['tier'] == '레전드리' and c['n'] == '서사시의 마검사' else '')


CSS = '''<style>
:root{--bg:#0a1120;--card:#0f1a2e;--line:#22324d;--txt:#e8edf6;--mute:#93a1b8;--gold:#e2b45a;--champ:#f3d9a4}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:15.5px/1.75 "Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif}
a{color:var(--gold)}header{position:sticky;top:0;z-index:5;background:#0a1120ee;border-bottom:1px solid var(--line);backdrop-filter:blur(6px)}
.hw{max-width:980px;margin:0 auto;padding:10px 16px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}
.hw b{font-size:16px;margin-right:auto}.hw a{text-decoration:none;font-size:14px;color:var(--txt)}.hw a.on{color:var(--gold);font-weight:800}
main{max-width:980px;margin:0 auto;padding:18px 16px 60px}h1{font-size:26px;line-height:1.35;margin:6px 0 8px}h2{font-size:20px;margin:28px 0 8px;padding-top:6px;border-top:1px solid var(--line)}
h3{font-size:16.5px;margin:16px 0 6px}.note{color:var(--mute);font-size:13px}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:10px 0}
table{width:100%;border-collapse:collapse;font-size:14px;margin:6px 0}th,td{border-bottom:1px solid var(--line);padding:7px 6px;text-align:left;vertical-align:top}th{color:var(--mute);font-weight:700}
.tbl{overflow-x:auto}.chip{display:inline-block;font-size:12.5px;padding:2px 9px;border-radius:99px;background:#ffffff12;margin:2px 4px 2px 0}
.L{color:#ffd77a}.U{color:#ff8fa8}.E{color:#c49bff}.R{color:#7fbaff}.N{color:#b9c2d0}
details{border:1px solid var(--line);border-radius:12px;padding:8px 12px;margin:8px 0;background:var(--card)}summary{cursor:pointer;font-weight:800}
.sk{border-top:1px dashed var(--line);padding:8px 0}.sk b{font-size:15px}.mc{color:#ffd27a;font-size:13px}.toc a{margin-right:10px;font-size:14px}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}select,input{background:#0b1424;color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:8px 10px;font:inherit}button{background:var(--gold);color:#1a1205;border:0;border-radius:10px;padding:9px 16px;font:inherit;font-weight:800;cursor:pointer}button.g{background:transparent;color:var(--gold);border:1px solid var(--gold)}.out{font-size:22px;font-weight:900;color:#ffd27a;margin:8px 0}.big{font-size:44px;font-weight:900;text-align:center;margin:10px 0}.log{max-height:180px;overflow:auto;font-size:13px;color:var(--mute);padding-left:18px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px;margin:8px 0}.grid div{background:#ffffff0d;border-radius:10px;padding:6px 8px;font-size:13.5px}
footer{max-width:980px;margin:0 auto;padding:20px 16px 40px;color:var(--mute);font-size:12.5px;border-top:1px solid var(--line)}
</style>'''
NAV = [('/zh-tw/', '攻略總整理'), ('/zh-tw/classes/', '職業圖鑑'), ('/zh-tw/enhance/', '強化模擬'), ('/zh-tw/summon/', '召喚模擬'), ('/zh-tw/trade/', '交易所計算'), ('/zh-tw/events/', '活動整理')]


SCR = lambda js: ('<script>' + js + '</script>') if js else ''


def page(path, title, desc, body, ld, ko, js=''):
    nav = ''.join(f'<a href="{u}"{" class=on" if u == path else ""}>{t}</a>' for u, t in NAV) + f'<a href="{ko}" hreflang="ko" lang="ko">한국어</a>'
    h = ('<!DOCTYPE html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
         f'<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{BASE}{path}">'
         f'<link rel="alternate" hreflang="zh-Hant-TW" href="{BASE}{path}"><link rel="alternate" hreflang="ko" href="{BASE}{ko}">'
         f'<meta property="og:type" content="article"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
         f'<meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/img/og/weapons.jpg"><meta property="og:locale" content="zh_TW">'
         '<link rel="icon" href="/favicon.svg"><meta name="theme-color" content="#0a1120">' + CSS
         + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></head><body>'
         f'<header><div class="hw"><b>裝備仔攻略 · 鐵匠筆記</b>{nav}</div></header><main>{body}</main>{SCR(js)}'
         '<footer>本站為非官方粉絲網站（韓國 tempalnote.com 的繁體中文版），與 NEXON、GRAYGAMES 無關。遊戲名稱、職業名稱依台服官方網站及官方機率表標示；'
         '技能名稱與說明為韓服遊戲畫面的翻譯（暫譯），實際以遊戲內顯示為準。'
         f'<br>最後確認：{TODAY.year}/{TODAY.month}/{TODAY.day} · <a href="https://tw.nexon.com/overgeared/zh" rel="noopener" target="_blank">官方網站</a> · <a href="/">한국어 사이트</a></footer></body></html>')
    d = os.path.join(OUT, path.strip('/')); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(h)
    return BASE + path


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}


def pct(p):
    return (f'{p:.6f}'.rstrip('0').rstrip('.') + '%') if p is not None else '—'


ZLINK = lambda c: (f'<a href="/zh-tw/classes/{quote(ZN[c["n"]] + ("-傳說級" if c["n"] == "서사시의 마검사" else ""))}/">{e(zn(c))}</a>' if c['tier'] in ('레전드리', '유니크', '에픽') else e(zn(c)))
urls = []
# ---------- 職業圖鑑 ----------
TIERS = ['레전드리', '유니크', '에픽', '레어', '노멀']
WEPS = ['대검', '활', '바이블', '지팡이']
CC = {'레전드리': 'L', '유니크': 'U', '에픽': 'E', '레어': 'R', '노멀': 'N'}
rows = ''
for t in TIERS:
    for w in WEPS:
        g = [c for c in CLS if c['tier'] == t and c['w'] == w]
        if not g: continue
        rows += f'<tr><td class="{CC[t]}">{TZ[t]}</td><td>{WZ[w]}</td><td>' + '、'.join(ZLINK(c) for c in g) + '</td></tr>'
pairs = ''
for w in WEPS:
    pl = [c for c in CLS if c['tier'] == '유니크' and c['w'] == w and c.get('from') in byn]
    pairs += f'<tr><td>{WZ[w]}</td><td>' + '<br>'.join(f'{e(ZN[c["from"]])} → <b class="U">{e(ZN[c["n"]])}</b>' for c in pl) + '</td></tr>'
det = ''
for c in CLS:
    if c['tier'] not in ('레전드리', '유니크'): continue
    sks = [s for s in (c.get('sk') or []) if s]
    head = f'<summary><span class="{CC[c["tier"]]}">{e(zn(c))}</span> <span class="note">{TZ[c["tier"]]} · {WZ[c["w"]]} · 韓服：{e(c["n"])}</span></summary>'
    pr = (f'<p class="note">官方機率（每張）：職業召喚 {pct(c.get("p"))} · 高級職業召喚券 {pct(c.get("ph"))}</p>') if (c.get('p') or c.get('ph')) else ''
    fr = byn.get(c.get('from')) if c.get('from') else None
    pa = f'<p>配對史詩級：<b class="E">{e(ZN[fr["n"]])}</b>（繼承其 3 個技能）</p>' if fr else ''
    if c['n'] == '초월자':
        body = '<p>融合 4 種傳說級職業（魔劍士・弓聖・教皇・智公）後開放的最終職業，可使用 4 種傳說級職業的全部技能，更換武器時切換為該武器的傳說級技能。</p>'
    elif sks:
        body = ''
        for s in sks:
            z = SK.get(s['n'])
            nm = f'{e(z[0])} <span class="note">（{e(s["n"])}）</span>' if z else e(s['n'])
            ds = e(z[1]) if z else e(s['d'])
            src = f' · 繼承自{e(ZN.get(s["src"], s["src"]))}' if s.get('src') and s['src'] != c['n'] else ''
            mc = f'<div class="mc">MP {s["mp"]} · 冷卻 {s["cd"]} 秒</div>' if s.get('mp') else ''
            body += f'<div class="sk"><b>{nm}</b> <span class="chip">{KZ.get(s["kind"], s["kind"])}</span>' + (f'<span class="chip">{GZ.get(s["tag"], s["tag"])}</span>' if s.get('tag') else '') + f'<span class="note">{src}</span><br>{ds}{mc}</div>'
    else:
        body = '<p class="note">此職業的技能畫面尚未公開，確認後更新。</p>'
    det += f'<details>{head}{pr}{pa}{body}</details>'
tiers = ''.join(f'<tr><td class="{c}">{t}</td><td>{v}</td></tr>' for c, t, v in [
    ('L', '超越者', '攻擊速度 70% · 施法速度 50% · 4 種傳說級技能全部可用'),
    ('L', '傳說級', '攻擊速度 60% · 施法速度 40% · 技能 9 個（共通被動「不死」）'),
    ('U', '獨特級', '攻擊速度 43% · 施法速度 27% · 技能 5 個（自身 2 個＋配對史詩級 3 個）'),
    ('E', '史詩級', '攻擊速度 28% · 施法速度 15% · 技能 3 個'),
    ('R', '稀有級', '攻擊速度 16% · 施法速度 7% · 無職業技能'),
    ('N', '普通級', '無職業技能，主要作為合成材料')])
title = '裝備仔 職業圖鑑 101 種 — 傳說級・獨特級・史詩級技能、配對與召喚機率（OVERGEARED 台服）'
desc = '《裝備仔：OVERGEARED》全部職業：普通級 24・稀有級 24・史詩級 24・獨特級 24・傳說級 4（魔劍士・弓聖・教皇・智公）與超越者。台服官方職業名稱、獨特級配對史詩級、官方召喚機率、技能 MP 與冷卻時間。'
body = (f'<h1>裝備仔 職業圖鑑（101 種）</h1><p class="note">職業名稱依台服官方機率表（職業召喚）；技能為韓服遊戲畫面翻譯，名稱為暫譯。</p>'
        f'<h2>職業等級差異</h2><div class="tbl"><table><thead><tr><th>等級</th><th>共通差異</th></tr></thead><tbody>{tiers}</tbody></table></div>'
        '<p>同一武器內，<b>等級差距比職業差距大得多</b>。從史詩級升到獨特級，攻擊速度就多 15%p、技能從 3 個變 5 個，所以先穿上手上最高等級的職業最重要。</p>'
        f'<h2>全部職業一覽</h2><div class="tbl"><table><thead><tr><th>等級</th><th>武器</th><th>職業</th></tr></thead><tbody>{rows}</tbody></table></div>'
        f'<h2>史詩級 → 獨特級 配對</h2><p>獨特級職業會繼承配對史詩級的 3 個技能。想要哪個獨特級，先看它的配對史詩級技能。</p><div class="tbl"><table><tbody>{pairs}</tbody></table></div>'
        f'<h2>傳說級・獨特級 技能</h2>{det}'
        '<p class="note">召喚機率：職業召喚（職業 1 次 / 11 次召喚券）中普通級合計約 82.5%，獨特級每種 0.002143%～0.004286%；傳說級只出現在高級職業召喚券（每種 0.000009%）。</p>')
faq = [{"@type": "Question", "name": "裝備仔傳說級職業有哪些？", "acceptedAnswer": {"@type": "Answer", "text": "大劍 魔劍士、弓箭 弓聖、聖典 教皇、法杖 智公，4 種全部融合後開放超越者。"}},
       {"@type": "Question", "name": "獨特級職業的技能怎麼來？", "acceptedAnswer": {"@type": "Answer", "text": "獨特級共有 5 個技能：自身 2 個，加上配對史詩級職業的 3 個技能。"}}]
urls.append(page('/zh-tw/classes/', title, desc, body, [crumbs([('裝備仔攻略', '/zh-tw/'), ('職業圖鑑', '/zh-tw/classes/')]), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}], '/weapons/'))

# ---------- 活動整理 ----------
EV = [
 ('上市紀念14天簽到', '11/25(三) 23:00 ～ 12/16(三) 03:59', '每天上午4點重置，第14天可領「未知職業/神之手記憶1次召喚券選擇箱」×5（30級以上可用）', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3586384'),
 ('新傳說的開始！8週任務', '11/25(三) 23:00 起（每週一上午4點開放下一週）', '每週任務完成獎勵＋累積積分獎勵；第1週含「完成隱藏任務5次」「擊殺魔像迷宮怪物500次」', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3587241'),
 ('裝備強化支援任務', '11/25(三) 23:00 ～ 12/9(三) 03:59', '道具強化 50/100/200 次 → 強化選擇箱 5/5/10；分解、擊殺一般怪物任務另有獎勵', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3586391'),
 ('HOT WEEKEND 上市嘉年華連線禮物', '11/27(五) ～ 12/1(二) 00:59，每天 18:00 / 20:00 / 22:00 三個時段', '時段內登入領取：未知的職業11次召喚券、神之手記憶11次召喚券、寵物寶石召喚券、迷宮時間補充石等（帳號信箱，保存1天）', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3589974'),
 ('紀念首位超越者誕生 登入禮物', '11/26(四) 21:40 ～ 12/1(二) 22:59', '魔像迷宮時間補充券(30分鐘)、鍊金選擇箱 ×5、20萬金幣（35級以上可用迷宮）', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3589192'),
 ('Discord 帳號綁定', '11/25(三) 23:00 起', '首次綁定：豐厚金幣確定箱 ×1、一般製作材料選擇箱 ×20、強化選擇箱 ×10（序號在遊戲「設定 > 帳號 > 優惠券登錄」兌換）', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3587822'),
 ('《裝備仔》× LINE WEBTOON', '11/25(三) 22:00 ～ 12/4(五) 23:59', '在 LINE WEBTOON《裝備仔》任意 10 話按愛心，前 10,000 名以 Email 領取限定虛寶序號', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3587778'),
 ('Google Play 促銷（4 種）', '11/25(三) 23:00 ～ 11/30(一) 22:59（PC 30% 折扣）', 'Google Play Games(PC) 付款 30% 折扣（最高 NT$1,500 / HK$360），限量', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3587722'),
 ('台灣大哥大電信帳單代收', '11/25(三) 23:00 ～ 12/8(二) 23:59', '首次以台灣大哥大帳單代收付款享 7% 折抵（每人最高 NT$100，限 1,000 名，需至活動頁申請）', 'https://tw.nexon.com/overgeared/zh/event/in-progress/3587688'),
 ('次元跨服爭霸戰 S1（預告）', '預計 2027 年 1 月上旬', '資格：完成主線「6-15.清潔森林」與隱藏任務「[次元] 跨越次元」。冠軍服個人貢獻前 10 名瓜分 NT$1,000,000', 'https://tw.nexon.com/events/overgeared/dimension'),
]
er = ''.join(f'<tr><td><b>{e(n)}</b></td><td>{e(p)}</td><td>{e(r)} <a href="{u}" target="_blank" rel="noopener">官方公告</a></td></tr>' for n, p, r, u in EV)
title = f'裝備仔 活動整理 — 簽到・8週任務・HOT WEEKEND・Discord 綁定・LINE WEBTOON（{TODAY.month}月{TODAY.day}日確認）'
desc = '《裝備仔：OVERGEARED》台服進行中活動一覽：上市紀念14天簽到、8週任務、裝備強化支援任務、HOT WEEKEND 連線禮物、首位超越者紀念、Discord 綁定、LINE WEBTOON 合作、次元跨服爭霸戰。期間與獎勵依官方公告整理。'
body = (f'<h1>裝備仔 活動整理</h1><p class="note">{TODAY.year}/{TODAY.month}/{TODAY.day} 依台服官方公告確認（台灣時間）。活動可能提前結束或變更，以官方公告為準。</p>'
        f'<div class="tbl"><table><thead><tr><th>活動</th><th>期間</th><th>重點</th></tr></thead><tbody>{er}</tbody></table></div>'
        '<h2>優惠券（序號）在哪裡輸入？</h2><p>遊戲內「設定 > 帳號 > 優惠券登錄」，或官方網站的「輸入優惠券」頁面。本站只整理官方公告的活動，不刊登未經確認的序號。</p>')
urls.append(page('/zh-tw/events/', title, desc, body, [crumbs([('裝備仔攻略', '/zh-tw/'), ('活動整理', '/zh-tw/events/')])], '/coupons/'))

# ---------- 攻略總整理 ----------
ULZ = {'몬스터 도감': '怪物圖鑑', '비접속 모드': '離線模式', '길드': '公會', '거래소': '交易所', '공격대': '團隊', '장비 연금': '裝備煉金', '던전': '迷宮', '스케줄 모드': '排程模式', '잠재력': '潛力'}
ul = '、'.join(f'{ULZ.get(n, n)} <b>Lv.{lv}</b>' for n, lv in LP['ul'])
legend = '、'.join(f'{WZ[c["w"]]} <b class="L">{ZN[c["n"]]}</b>' for c in CLS if c['tier'] == '레전드리' and c['n'] != '초월자')
title = f'裝備仔攻略總整理 — OVERGEARED 新手必看：武器選擇・職業等級・開放等級・迷宮・每日重置（{TODAY.year}年{TODAY.month}月）'
desc = ('《裝備仔：OVERGEARED》台港澳服攻略：每日上午4點重置、四種武器（大劍・弓箭・法杖・聖典）、職業等級與傳說級職業、離線模式 Lv.30・交易所 Lv.32・迷宮 Lv.35・潛力 Lv.45 開放等級、'
        '魔像迷宮與亞坦神殿、資料方塊 70 個、強化機率、優惠券輸入方法。')
body = (f'<h1>裝備仔 攻略總整理</h1><p class="note">{TODAY.year}/{TODAY.month}/{TODAY.day} 確認 · 數值依遊戲畫面與官方公告。</p>'
        '<p class="toc"><a href="#a1">開服與重置</a><a href="#a2">四種武器</a><a href="#a3">職業</a><a href="#a4">開放等級</a><a href="#a5">迷宮</a><a href="#a6">資料方塊・隱藏任務</a><a href="#a7">強化</a><a href="#a8">優惠券</a></p>'
        '<div class="card"><b>工具</b>　<a href="/zh-tw/enhance/">⚒ 強化模擬器・機率表</a>　<a href="/zh-tw/summon/">✨ 職業召喚模擬器</a>　<a href="/zh-tw/trade/">💰 交易所手續費計算</a>　<a href="/zh-tw/classes/">📖 職業圖鑑 101 種</a>　<a href="/zh-tw/events/">🎁 活動整理</a></div>'
        '<h2 id="a1">開服與每日重置</h2><ul><li>2026/11/25(三) 23:00 在台灣、香港、澳門與韓國同步上市，支援 PC・Android・iOS。</li>'
        '<li>每日重置：<b>每天上午4點</b>（台灣時間）；每週任務在<b>週一上午4點</b>開放下一週。</li><li>臨時維護例：11/27(五) 上午4點～7點30分，維護中無法連線。</li></ul>'
        '<h2 id="a2">四種武器怎麼選</h2><div class="tbl"><table><thead><tr><th>武器</th><th>距離</th><th>定位</th><th>傳說級</th></tr></thead><tbody>'
        '<tr><td>大劍</td><td>近距離</td><td>站在最前線、以暈眩打斷敵人</td><td class="L">魔劍士</td></tr>'
        '<tr><td>弓箭</td><td>遠距離</td><td>保持距離的單體輸出</td><td class="L">弓聖</td></tr>'
        '<tr><td>法杖</td><td>遠距離</td><td>燃燒・凍傷・感電等範圍魔法</td><td class="L">智公</td></tr>'
        '<tr><td>聖典</td><td>支援</td><td>治療・增益・解除，隊伍與團隊必備</td><td class="L">教皇</td></tr></tbody></table></div>'
        f'<h2 id="a3">職業等級</h2><p>職業分為普通級・稀有級・史詩級・獨特級・傳說級，每種武器各 6 種（傳說級各 1 種：{legend}）。4 種傳說級融合後開放最終職業<b>超越者</b>。'
        '獨特級會繼承配對史詩級的 3 個技能。→ <a href="/zh-tw/classes/">職業圖鑑 101 種（技能・配對・機率）</a></p>'
        f'<h2 id="a4">開放等級</h2><p>{ul}</p><ul><li>離線模式最長 12 小時，睡前開啟是基本。</li><li>魔像迷宮 35 級、亞坦神殿 45 級起可進入；次元停留時間補充石 52 級起可用。</li>'
        '<li>次元：完成主線「6-15.清潔森林」與隱藏任務「[次元] 跨越次元」後開放。</li></ul>'
        '<h2 id="a5">迷宮</h2><ul><li><b>魔像迷宮</b>：6 層，怪物 Lv.35～70。</li><li><b>亞坦神殿</b>：第 1～3 室，怪物 Lv.45～85，第 3 室最深處為 Lv.85 首領區域。</li>'
        '<li>停留時間有限，可用「時間補充石」延長（活動常送）。</li></ul>'
        '<h2 id="a6">資料方塊・隱藏任務</h2><p>14 個地區各藏 5 個<b>資料方塊</b>，共 70 個；收集後可在<b>檔案館</b>領取獎勵（召喚券等）。隱藏任務共 156 個，各自在主線第幾幕之後開放。'
        '韓文版地圖（地名為韓服名稱）：<a href="/map/" hreflang="ko">世界地圖・資料方塊位置</a> · <a href="/hidden/" hreflang="ko">隱藏任務 156 個</a></p>'
        '<h2 id="a7">強化機率</h2><p>裝備一般強化 +5 以前 100%，+6 起為 60%，之後逐步下降到 +12 的 1%，失敗會損毀裝備。昂貴裝備先比較祝福強化與保護。'
        '→ <a href="/prob/" hreflang="ko">完整機率表（韓文）</a> · <a href="/sim/" hreflang="ko">召喚・強化模擬器</a></p>'
        '<h2 id="a8">優惠券輸入</h2><p>遊戲內「設定 > 帳號 > 優惠券登錄」或官方網站「輸入優惠券」。Discord 綁定、LINE WEBTOON 合作的序號都在這裡兌換。→ <a href="/zh-tw/events/">目前活動整理</a></p>')
faq = [{"@type": "Question", "name": "裝備仔每天幾點重置？", "acceptedAnswer": {"@type": "Answer", "text": "每天上午4點（台灣時間）重置，每週任務在週一上午4點開放下一週。"}},
       {"@type": "Question", "name": "裝備仔離線模式、交易所、迷宮幾級開放？", "acceptedAnswer": {"@type": "Answer", "text": '、'.join(f'{ULZ.get(n, n)} Lv.{lv}' for n, lv in LP['ul'])}},
       {"@type": "Question", "name": "裝備仔優惠券在哪裡輸入？", "acceptedAnswer": {"@type": "Answer", "text": "遊戲內「設定 > 帳號 > 優惠券登錄」，或官方網站「輸入優惠券」頁面。"}},
       {"@type": "Question", "name": "裝備仔傳說級職業是什麼？", "acceptedAnswer": {"@type": "Answer", "text": "大劍 魔劍士、弓箭 弓聖、聖典 教皇、法杖 智公。"}}]
urls.append(page('/zh-tw/', title, desc, body, [crumbs([('裝備仔攻略', '/zh-tw/')]), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq}], '/starter/%EC%B4%9D%EC%A0%95%EB%A6%AC/'))

import importlib.util as _iu
_sp = _iu.spec_from_file_location('gzt', SRC + 'gen_zhtw_tools.py'); _m = _iu.module_from_spec(_sp); _sp.loader.exec_module(_m)
urls += _m.build_tools(globals())

# 한국어 대응 페이지에 hreflang
for ko, zh in [('weapons', '/zh-tw/classes/'), ('coupons', '/zh-tw/events/'), ('starter', '/zh-tw/'), ('', '/zh-tw/'), ('enhance', '/zh-tw/enhance/'), ('trade', '/zh-tw/trade/')]:
    p = os.path.join(OUT, ko, 'index.html') if ko else os.path.join(OUT, 'index.html')
    if not os.path.exists(p): continue
    t = open(p, encoding='utf-8').read()
    if 'hreflang="zh-Hant-TW"' not in t:
        t = t.replace('</head>', f'<link rel="alternate" hreflang="zh-Hant-TW" href="{BASE}{zh}"><link rel="alternate" hreflang="ko" href="{BASE}/{ko + '/' if ko else ''}"><link rel="alternate" hreflang="x-default" href="{BASE}/{ko + '/' if ko else ''}"></head>', 1)
        open(p, 'w', encoding='utf-8').write(t)
sm = os.path.join(OUT, 'sitemap.xml'); t = open(sm, encoding='utf-8').read()
add = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod><priority>0.7</priority></url>\n' for u in urls if f'<loc>{u}</loc>' not in t)
t = t.replace('</urlset>', add + '</urlset>'); open(sm, 'w', encoding='utf-8').write(t)
print('zh-tw pages:', len(urls))
