#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十六 · 叹信行品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/66.md')
NOTES = os.path.join(ROOT, 'split/66.notes.md')
OUT = os.path.join(ROOT, 'study/66.html')

sys.argv = ['build_66.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷十五重推进 ----------------
CHAIN_TOTAL = 15
CHAIN = [
    ('闻经耳者·宿有善根', '尔时释提桓因',
     '得闻般若经耳，已是前世作功德、随善知识——何况受持读诵如说行。'),
    ('不惊不怖·如阿鞞跋致', '尔时，舍利弗',
     '舍利弗印：闻深不惊不怖、受持修行者，如不退转菩萨；毁谤者先世亦毁谤。'),
    ('礼般若即礼一切智', '释提桓因语舍利弗',
     '不久行功德者不信，有何可怪；帝释顶礼般若——礼般若即礼三世十方诸佛。'),
    ('欲得何法·当习般若', '佛告释提桓因：“如是',
     '佛印可：一切智从般若生；欲住一切智、断结习、转法轮、教众生——当习行般若。'),
    ('空中种殖·是为甚难', '如人空中种殖',
     '般若无相可信可受，能信受是为希有——如人空中种殖、尺蠖到树端还归本处。'),
    ('毁谤者何以再闻', '答曰：有人言',
     '三说：罪毕还来毁呰；积业未厚未得果报；五逆次后身必受，余罪或久后受。'),
    ('不住而习', '佛语释提桓因：“善哉',
     '不住色中为习般若：不得色可住可习处——不住六度十八空，是名真习行。'),
    ('甚深·难测量·无量', '舍利弗白佛言：“世尊！是般若',
     '舍利弗三叹连发，佛皆以「色等故」答——色如甚深故般若甚深，众流入海乃名甚深。'),
    ('不行甚深为行般若', '佛告舍利弗：“若菩萨',
     '行色甚深则失般若，不行色甚深是为得——色甚深相为非色。'),
    ('新发意前不应说', '不应在新发意菩萨前说',
     '甚深相难见难解，不应在新发意前说——恐惊怖疑悔种三恶道业；深水不应使小儿渡。'),
    ('深浅无定·喻水', '凡夫钝根，故言甚深',
     '水于小儿深、长者浅，大海于人深、于罗睺阿修罗王浅——为利钝初久，分别说深浅。'),
    ('未受记而能信', '释提桓因问舍利弗：“颇有未受记',
     '未受记菩萨闻深般若不惊怖，当知受记不久——不过一佛两佛。'),
    ('险道先相喻', '“世尊！譬如人欲过百由旬',
     '旷野险道先见牧人疆界园林，知城邑不远——闻般若受持，即近受记先相，不畏堕二乘地。'),
    ('善付菩萨事', '尔时，须菩提白佛言：“希有',
     '须菩提叹佛善付菩萨事：四摄十善自教教他，方便力令众生得果而自不证。'),
    ('四摄法·自利利他', '“利益事”者，所谓四摄法',
     '财法二施摄取、爱语随宜、利益今后世、同事同行善法——慈悲善付，不以爱着。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('毁谤之辩', [
        ('问曰：若先世毁呰诽谤',
         '先世毁谤应堕地狱，何缘再闻？',
         '答：罪毕还来毁呰；或积业未厚未得果报，以余福德生人而续不信；五逆次后身必受，余罪不定。'),
    ], '尔时，帝释语舍利弗'),
    ('六度不住之辩', [
        ('问曰：何以故不住六波罗蜜',
         '不住六度，何以言各习其行？',
         '答：六度等皆是善法行法——不住六度等，言各习其行；不住众、界、入，为习行般若波罗蜜。'),
    ], '若于是法中不着'),
    ('重说甚深之辩', [
        ('问曰：上说“菩萨不行甚深',
         '前已说不行为行，何以复说甚深？',
         '答：舍利弗得佛意趣为人故说：不应于新发意前说——如深水不应使小儿渡，应教大人令渡。'),
    ], '帝释问舍利弗'),
]

PREF_LEADS = {}
STORIES = []
CUES = ()
# 真疑难：标「问难」
NANnan = {
    '问曰：若先世毁呰诽谤', '问曰：上说“菩萨不行甚深',
}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 86, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
_chain_prev = -1
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    assert i > _chain_prev, f'链锚点非单调: {anchor} @ {i}'
    _chain_prev = i
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    e = gend if isinstance(gend, int) else idx(gend)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else e
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {s for s, _, _, _, _, _ in ROUND_SPANS
         if BLOCKS[s]['orig'].startswith('问曰：')}
assert len(QCARD) == 3, f'问卡数异常: {len(QCARD)}'

CAPTION = {0, 1, 2}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has = ' has-trans' if t else ''
    is_nan = voice == 'q' and b['orig'].startswith(tuple(NANnan))
    kind = ' nan' if is_nan else ''
    vtag = '问难' if is_nan else VOICE[voice]
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card(b):
    inner = bt.termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def emit_range(s, e, covered):
    lr = [r for r in ROUND_SPANS if s <= r[0] <= e]
    assert all(b2[0] >= a[1] for a, b2 in zip(lr, lr[1:])), '回合区间重叠'
    k = 0
    jing_mode = False
    jing_first = False
    open_stack = []
    for i in range(s, e + 1):
        b = BLOCKS[i]
        o = b['orig']
        o0 = o.lstrip('◎')
        while open_stack and lr[open_stack[-1]][1] <= i:
            H.append('</div></div>'); open_stack.pop()
        while k < len(lr) and lr[k][0] == i:
            _, _, gname, lab, lead, rno = lr[k]
            H.append(f'<div class="round"><div class="rtag"><span class="rg">{gname}</span>'
                     f'<span class="rl">回合 {rno} · {lab}</span>'
                     + (f'<em class="rn">{lead}</em>' if lead else '')
                     + '</div><div class="rbody">')
            open_stack.append(k); k += 1
        if o0.strip() == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0.strip() == '【论】':
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if jing_first and len(o0) <= 60 and '造' not in o0[:6]:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            jing_first = False
            covered.add(i); continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note))
        covered.add(i); RENDER_LOG.append((i, 'seg'))
    while open_stack:
        H.append('</div></div>'); open_stack.pop()

H = []
RENDER_LOG = []

# ---------------- 章节结构 ----------------
def chat(s, e):
    return sum(len(BLOCKS[i]['orig']) for i in range(s, e + 1))

def zishu(s, e):
    n = chat(s, e)
    return f'约{n // 1000}千字' if n >= 1000 else f'约{n}字'

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].strip() == '【论】']
assert jing_mk == [3, 17, 52], f'经标记异常: {jing_mk}'
assert lun_mk == [8, 31, 64], f'论标记异常: {lun_mk}'
assert BLOCKS[85]['orig'].strip() == '大智度论卷第六十六'

SEC_BOUNDS = [(0, 7), (8, 16), (17, 30), (31, 51), (52, 63), (64, 84)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 84
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert all(a < b2 for a, b2 in SEC_BOUNDS), '章节起点须单调递增'

SECTIONS = [
    ('壹', '经一 · 闻深般若不惊不怖', '经文 · 四段',
     '帝释先念：得闻般若经耳者，已是前世作功德、随善知识——何况受持如说行。'
     '舍利弗印可：闻深般若不惊不怖、如说习行，当知如阿鞞跋致菩萨；毁谤者先世亦毁谤。'
     '帝释乃顶礼般若——礼般若波罗蜜，即是礼一切智、礼三世十方诸佛。'),
    ('贰', '论释一 · 信受与毁谤之由', zishu(*SEC_BOUNDS[1]) + ' · 一番问答',
     '龙树释信受之由：久修福德如湿毳不可动，新发意如干毳随风东西。'
     '能信受般若是为希有——如人空中种殖、尺蠖无所依止还归本处。'
     '又答「毁谤者何以再闻」：罪毕还来、积业未厚、余罪不定。'),
    ('叁', '经二 · 不住而习', '经文 · 十三段',
     '帝释问：云何名住六波罗蜜乃至十八不共法？佛答：不住色中为习般若，'
     '不住六度十八空是名真习——不得色可住可习处。舍利弗三叹甚深、难可测量、无量，'
     '佛皆以「色等故」答；末明甚深不应在新发意菩萨前说。'),
    ('肆', '论释二 · 甚深与深浅', zishu(*SEC_BOUNDS[3]) + ' · 三番问答',
     '龙树释「不住而习」与三叹之义：如雨渧渧不名甚深，众流入海乃名甚深。'
     '更深一层：深浅无定——水于小儿深、长者浅，大海于人深、于罗睺阿修罗王浅；'
     '为众生利钝初久，分别说深浅。'),
    ('伍', '经三 · 受记先相五喻', '经文 · 十一段',
     '帝释问：未受记菩萨闻深般若能不惊怖否？舍利弗答：如是者受记不过一佛两佛。'
     '连说五喻：梦中行六度、旷野险道先相、大海平地无树无山、初春陈叶落新叶生、'
     '怀妊母身重厌本所习——闻般若受持，即近受记先相。'),
    ('陆', '论释三 · 喻之对位与善付菩萨事', zishu(*SEC_BOUNDS[5]),
     '龙树为五喻一一配位：险道是世间、聚落柔顺忍、邑无生忍、城无上道；'
     '贼是六十二邪见、恶虫是烦恼；如吞钩之鱼出在不久。末释「善付菩萨事」：'
     '四摄十善自教教他，方便力令众生得果而自不证——慈悲善付，不以爱着。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十六 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">叹信行品第四十五 — 闻即信受 — 不住而习 — 受记先相五喻 — 善付菩萨事</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十六：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 66
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十六</b>（叹信行品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷释〈<b>叹信行品</b>〉：深般若难信难解，<b>何等人能信受</b>？答案是「信行」——前世久修六度、多供养诸佛、与善知识相随，故今生闻深般若<b>不惊不怖</b>。后半舍利弗连说<b>五喻</b>：闻般若受持，即是受记不久的先相。</p>
  </div>
  <div class="icard">
    <h3>关键一句：不住而习</h3>
    <p>佛答「云何住般若」：<b>不住色中，为习般若</b>；不住六度十八空，是名真习行。为什么？——不得色可住可习处。这也是全卷「深浅无定」的伏笔：般若深浅，随众生根利钝而说。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（45–75 分钟）</h3>
    <p>① 经一「闻即信受」（10 分钟）→ ② 论一：空中种殖与湿毳喻（10 分钟）→ ③ 经二「不住而习」与三叹（15 分钟）→ ④ <b>五喻连读</b>：险道、大海、初春、怀妊（15 分钟）→ ⑤ 喻之对位与四摄法（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">闻经耳者已不退</div><div class="sub">宿善 · 善知识 · 久行六度</div><div class="tap">点击展开</div></div>
    <div class="back">得闻般若经耳，已是前世供养诸佛、随善知识的结果；能不惊不怖、受持如说行，虽未入菩萨位，当知如阿鞞跋致——信根是久劫积集来的，非一时侥幸。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不住而习，是真习行</div><div class="sub">不得色可住可习处</div><div class="tap">点击展开</div></div>
    <div class="back">凡夫见色着色，起颠倒烦恼而失般若道；菩萨见色无常苦等过故不住色——不住六度十八空、不见可住可习处，即是习行般若波罗蜜。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">深浅无定，随时节说</div><div class="sub">大海于人深，于修罗王浅</div><div class="tap">点击展开</div></div>
    <div class="back">般若深浅非有定相：于凡夫新发意懈怠者甚深，于久积德阿鞞跋致则浅，诸佛得无碍解脱则无有深者——为众生利钝初久，分别说深浅。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="三说：一是堕地狱罪毕还来毁呰，非次后身；二是前世积业未厚未得果报，以余福德生人中而续不信；三是五逆罪次后身必受，余罪或次后身或久后身。"><b>问一</b>先世毁谤般若应堕地狱，何缘今生还能听闻？</div>
  <div class="qz" data-a="菩萨见色无常苦等过罪故不住色；不得色可住可习处——不住内空乃至十八不共法，即是习行；凡夫见色着色起颠倒，失般若道。"><b>问二</b>「不住般若波罗蜜中，为习般若波罗蜜」怎么讲？</div>
  <div class="qz" data-a="梦行六度福德轻微犹近受记；险道先见牧人疆界园林知城邑不远；大海平地无树无山；初春陈叶落知新叶生；怀妊身重知产生不久——闻般若受持，即近受记先相。"><b>问三</b>舍利弗的「受记先相」诸喻各指什么？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十七</b>　〈叹信行品〉之余。信行的路上多有留难——魔事娆乱、说法遭谤；佛与十方诸佛以佛眼护念书持行者，般若南传西传北传，「北方当作佛事」的授记将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd66-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/66.md 双语对勘版与 split/66.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十六</div>',
              FOOT, count=1, flags=re.S)

# ---------------- 组装 ----------------
H.clear()
covered = set()
H.append(HEAD)
H.append(MAP)
H.append(INTRO)

for k, (num, title, meta, lead) in enumerate(SECTIONS):
    s, e = SEC_BOUNDS[k]
    H.append(f'''<section class="chapter" id="sec-{k}">
<div class="ch-head"><span class="num">{num}</span><h2>{title}</h2><span class="meta">{meta}</span></div>
<p class="lead">{lead}</p>''')
    emit_range(s, e, covered)
    if k == len(SECTIONS) - 1:
        H.append('<div class="caption">大智度论卷第六十六'
                 '<span class="ctrans">《大智度论》第六十六卷</span></div>')
        RENDER_LOG.append((85, 'caption'))
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split(' · ')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(85)
import collections as _c
_cnt = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(86)) - set(_cnt)) and not [i for i, n in _cnt.items() if n > 1], \
    f'段落未覆盖或重复: {sorted(set(range(86)) - set(_cnt))}'
assert sorted(i for i, _ in RENDER_LOG) == list(range(86)), '有段落未落盘'
assert covered == set(range(86)), f'段落覆盖异常: 缺 {sorted(set(range(86)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)

# div 配平自检
from html.parser import HTMLParser
class DivChecker(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth = 0; self.extra = 0
    def handle_starttag(self, tag, attrs):
        if tag == 'div': self.depth += 1
    def handle_endtag(self, tag):
        if tag == 'div':
            if self.depth: self.depth -= 1
            else: self.extra += 1
_dc = DivChecker(); _dc.feed(out_html)
assert _dc.depth == 0 and _dc.extra == 0, f'div 配平异常: 未闭合{_dc.depth} 多余{_dc.extra}'

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
