#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十五 · 无作实相品之余 + 诸波罗蜜品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/65.md')
NOTES = os.path.join(ROOT, 'split/65.notes.md')
OUT = os.path.join(ROOT, 'study/65.html')

sys.argv = ['build_65.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷十五重推进 ----------------
CHAIN_TOTAL = 15
CHAIN = [
    ('受持功德：不病不横死', '须菩提白佛言：“世尊！若善男子',
     '受持亲近正忆念：五根不病、身无刑残、终不横死，诸天随从听受。'),
    ('六斋日·诸天来集', '月八日、二十三日',
     '六斋日说法，诸天来集——得无量无边、不可思议、不可称量福德。'),
    ('般若是大珍宝', '般若波罗蜜是大珍宝',
     '佛自说因缘：般若拔三途贫苦、与三乘圣果——故名大珍宝。'),
    ('无所得·无染珍宝', '“珍宝波罗蜜',
     '珍宝波罗蜜中无有法可得：无所得、无染污，方名「珍宝」。'),
    ('不知不分别而行', '若菩萨摩诃萨行般若波罗蜜时',
     '不知、不分别、不得、不戏论——是为能修行；游诸佛国，成就众生。'),
    ('无力无非力·法相常住', '是般若波罗蜜，于诸法无有力',
     '不与不舍诸法，非三世摄——有佛无佛，法相常住不异。'),
    ('譬如良药·非般若过', '譬如良药，能破众病',
     '药须将顺、器须善用：不如说行不得般若力，非般若之过。'),
    ('诸天何以下听', '答曰：天上有经卷',
     '天上经卷只是传闻；阎浮提人三事胜天——故天来下礼拜闻法。'),
    ('第二法轮转', '尔时，诸天子虚空中立',
     '诸天散华赞「第二转法轮」；无量百千天子得无生法忍。'),
    ('转法轮非一非二', '“转法轮非一非二”者',
     '法轮即是般若：无起无作相，故无转无还。'),
    ('烦恼无定相·无转无还', '诸佛虽说法，令他得道',
     '烦恼虚诳无定相，无所断故——虽转法轮，亦无转无还。'),
    ('九十波罗蜜赞·开篇', '释曰：“无边波罗蜜”者',
     '须菩提以九十名叹般若，佛以「不可得」一一印可。'),
    ('喻亦是空', '释曰：须菩提赞般若波罗蜜',
     '梦、响、影、焰、幻：本事空故，喻亦空——空亦复空。'),
    ('无常之辩', '释曰：般若波罗蜜中',
     '上言法性常住，今言无常：有为般若观因缘法故无常，所缘法性故常。'),
    ('常住与有用般若', '答曰：有二种般若',
     '二种般若：赞「有用」破无明，佛说「常住」——痴慧不可得。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('受持之辩', [
        ('问曰：若受持般若',
         '受持犹有众患，何言「终不病」？',
         '答：非必受报业故无患；又如良药须将顺——不如说行，非般若过。'),
        ('问曰：天上亦有般若波罗蜜',
         '天上有般若，何须下听人间？',
         '答：天上经卷只是传闻；阎浮提人三事胜天，能书持受学，故天来下礼拜。'),
    ], '如如意宝珠'),
    ('转法轮之辩', [
        ('问曰：初说法令人得道',
         '今何以言「第二法轮转」？',
         '答：初转名定实一法轮，因初乃至法尽通名为转；今会多众得忍，故赞第二转。'),
        ('问曰：今转法轮',
         '多人得道，云何以大喻小？',
         '答：佛事有密、现二种：声闻见少，菩萨见无量——初转亦是密转大法轮。'),
    ], '“转法轮非一非二”者'),
    ('空答之辩', [
        ('问曰：须菩提何以作是问',
         '既问空义，佛何以还以空答？',
         '答：破四句邪行；恐新发意于无法有法空中生邪见——有法无法亦自相空。'),
        ('尔时，须菩提及大众欢喜',
         '大波罗蜜之赞：空故无所碍',
         '须菩提与众叹般若——虽得无所得、虽转无所转；难者问：既皆空，何必赞摩诃？'),
    ], '能如是不取相'),
    ('无常之辩', [
        ('问曰：上来说般若波罗蜜',
         '法性常住，今何以说无常？',
         '答：般若智是有为、观因缘和合故无常；所缘如、法性、实际无为故常。'),
        ('问曰：若尔者，佛何以说',
         '无为法无破坏相，何言一切破坏？',
         '答：一切法即六情内外作法，必归破坏；离有为无无为——因有为相说无为不生不灭。'),
        ('问曰：余法可以赞般若',
         '云何复以般若赞般若？',
         '答：二种般若：常住般若、与五度共行有用般若；赞有用，佛说常住——痴慧不可得。'),
    ], '行是般若波罗蜜菩萨'),
]

PREF_LEADS = {}
STORIES = []
CUES = ()
# 真疑难（代怀疑者发问）：标「问难」
NANnan = {
    '问曰：天上亦有般若波罗蜜', '问曰：若诸法空',
    '问曰：上来说般若波罗蜜', '问曰：余法可以赞般若',
}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 238, f'段落数异常: {len(BLOCKS)}'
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

# 问卡：所有以「问曰」起头的回合首块
QCARD = {s for s, _, _, _, _, _ in ROUND_SPANS
         if BLOCKS[s]['orig'].startswith('问曰：')}
assert len(QCARD) == 8, f'问卡数异常: {len(QCARD)}'

CAPTION = {0, 1, 2, 76}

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
assert jing_mk == [3, 40, 77, 113, 161], f'经标记异常: {jing_mk}'
assert lun_mk == [17, 47, 95, 140, 212], f'论标记异常: {lun_mk}'
assert BLOCKS[237]['orig'].strip() == '大智度论卷第六十五'

SEC_BOUNDS = [(0, 16), (17, 39), (40, 46), (47, 75), (76, 112), (113, 160), (161, 236)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 236
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert all(a < b2 for a, b2 in SEC_BOUNDS), '章节起点须单调递增'

SECTIONS = [
    ('壹', '经一 · 大珍宝波罗蜜', '经文 · 十三段',
     '本卷承上品而来。须菩提先立受持功德：五根不病、终不横死、诸天随从；'
     '佛印可并自说因缘——般若波罗蜜是大珍宝：拔三途之贫、与三乘之乐，'
     '而珍宝体中无有一法可得，无所得、无染污，故名「无所得珍宝波罗蜜」。'),
    ('贰', '论释一 · 受持功德与诸天来听', zishu(*SEC_BOUNDS[1]) + ' · 两番问答',
     '受持犹有众患，何言不病？——非必受报业故无患，又如良药须将顺，非般若之过。'
     '天上有般若，诸天何须下听人间？——阎浮提人以断淫、强识、精勤三事胜天，故天来下礼拜。'
     '末以如意宝珠喻收束：世间珍宝得而能失、令人生慢；般若不生不灭、毕竟无忧。'),
    ('叁', '经二 · 第二法轮转', '经文 · 六段',
     '诸天散四色莲华，赞言「于阎浮提见第二法轮转」，无量天子得无生法忍。'
     '佛随遮：法轮非第一非第二——般若不为转故出、不为还故出，无法有法空故。'
     '须菩提叹「摩诃波罗蜜」，佛说般若相空乃至一切种智相空。'),
    ('肆', '论释二 · 转法轮非一非二', zishu(*SEC_BOUNDS[3]) + ' · 四回合攻防',
     '第二法轮何以立？——初转通名、密现二种，以后喻前无咎。'
     '佛何以还以空答？——破四句邪行，有法无法亦自相空。'
     '烦恼虚诳无定相，无所断故无转无还；末释「清净说」十义与无说无受无证。'),
    ('伍', '品二 · 诸波罗蜜赞（一至十七）', zishu(*SEC_BOUNDS[4]),
     '〈诸波罗蜜品〉第四十四开篇：须菩提一一立名——无边、等、离、不坏、无彼岸……'
     '佛皆以「不可得」答。龙树逐条释：无常是一边，般若离诸边故无边；'
     '此岸生死彼岸涅槃，而般若无彼岸。'),
    ('陆', '品二 · 六喻诸赞（十八至四十三）', zishu(*SEC_BOUNDS[5]),
     '梦、响、影、焰、幻——须菩提以六喻赞般若如幻如化；佛更进一层：'
     '本事空故喻亦空。以下不垢、无净、不戏论、无念、不动、无染……'
     '龙树释「非是离欲故名无欲」——欲从本以来不可得。'),
    ('柒', '品二 · 四十四至九十与卷终', zishu(*SEC_BOUNDS[6]),
     '无常、苦、无我、十八空、四念处乃至六度——须菩提以一切法相赞般若，'
     '佛举一切法答。三场辩论收束：常住与有为般若之分、二种般若之义，'
     '末归于「不以佛身故名为佛波罗蜜，但以一切种智故」。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十五 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">无作实相品之余 — 大珍宝波罗蜜 — 第二法轮转 — 诸波罗蜜品九十赞</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十五：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 65
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十五</b>（无作实相品之余 · 诸波罗蜜品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷含两事：前半释〈无作实相品〉之余——受持般若的功德与「<b>第二法轮转</b>」之辩；后半是〈<b>诸波罗蜜品</b>〉——须菩提一口气以<b>九十种名</b>赞叹般若（无边、等、离、梦、响、影、焰、幻……），佛一一以「不可得」印可。</p>
  </div>
  <div class="icard">
    <h3>怎么读「九十赞」？</h3>
    <p>九十赞是经文里的<b>排比长列</b>：每一句「某波罗蜜，是般若波罗蜜」，佛答一句「某不可得故」。不必逐句读完——抓住手法即可：<b>以不可得立名</b>。龙树的释文（伍陆柒三节）挑关键条目细讲，其余一笔带过。</p>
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
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一「大珍宝」三名义（15 分钟）→ ② 论一：良药喻与诸天来听（15 分钟）→ ③ <b>第二法轮转之辩</b>四回合（20 分钟）→ ④ 九十赞选读：梦响影焰幻六喻与「非是离欲故名无欲」（20 分钟）→ ⑤ 卷末「二种般若」（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">般若是大珍宝</div><div class="sub">拔三途贫 · 与三乘乐</div><div class="tap">点击展开</div></div>
    <div class="back">如意宝能满众愿，般若能满一切众生离苦得乐之愿；但世间珍宝得而能失、令人生慢——般若不生不灭常不失，无所得、无染污，才是「大珍宝波罗蜜」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">法轮无转无还</div><div class="sub">不为转故出 · 不为还故出</div><div class="tap">点击展开</div></div>
    <div class="back">法轮即是般若：无起无作相故无转无还。烦恼虚诳无定相，无所断故亦无转还——佛事有密有现，初转已是密转大法轮，以后喻前无咎。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">以不可得立名</div><div class="sub">九十赞的共同手法</div><div class="tap">点击展开</div></div>
    <div class="back">无边（离诸边）、梦响影焰幻（本事空故喻亦空）、无欲（欲从本不可得，非离欲故名无欲）、不尽不失——每一名都以「不可得」立义，空亦复空。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="非般若之过：先世重罪、今世不如所说行，如良药须将顺服、利器须善用；非必受报之业则不受，故真受持亲近正忆念者无众患。"><b>问一</b>受持般若犹有众患，云何言「终不病」？</div>
  <div class="qz" data-a="佛事有二种：密与现。声闻见初转仅八万诸天得忍、憍陈如一人得初道；菩萨见无量众生发心得忍乃至坐道场——初转亦是密转大法轮，故以后喻前无咎。"><b>问二</b>初转法轮得道者少，今会得道者多，云何以大喻小？</div>
  <div class="qz" data-a="二种般若：常住般若与五波罗蜜共行的有用般若。须菩提赞有用般若能破无明、与真智慧；佛说常住般若——「痴慧不可得故」。"><b>问三</b>云何复以般若赞般若？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十六</b>　〈叹信行品〉第四十五。九十赞之后，转向「信」：深般若难信难解，何等人能信受奉行？信行的功德与相貌将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd65-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/65.md 双语对勘版与 split/65.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十五</div>',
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
        H.append('<div class="caption">大智度论卷第六十五'
                 '<span class="ctrans">《大智度论》第六十五卷</span></div>')
        RENDER_LOG.append((237, 'caption'))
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
covered.add(237)
import collections as _c
_cnt = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(238)) - set(_cnt)) and not [i for i, n in _cnt.items() if n > 1], \
    f'段落未覆盖或重复: {sorted(set(range(238)) - set(_cnt))}'
assert sorted(i for i, _ in RENDER_LOG) == list(range(238)), '有段落未落盘'
assert covered == set(range(238)), f'段落覆盖异常: 缺 {sorted(set(range(238)) - covered)}'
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
