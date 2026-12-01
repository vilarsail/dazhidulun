#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十二 · 照明品第四十（兼信谤品第四十一起首） · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/62.md')
NOTES = os.path.join(ROOT, 'split/62.notes.md')
OUT = os.path.join(ROOT, 'study/62.html')

sys.argv = ['build_62.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷十六重推进 ----------------
CHAIN_TOTAL = 16
CHAIN = [
    ('舍利弗叹般若·与佛不二', '舍利弗白佛言：“世尊',
     '慧命舍利弗闻随喜义起坐合掌：般若能照一切法、毕竟净故——一叠十余叹，直赞到「世尊即是般若」。'),
    ('供养之问·当如供世尊', '应云何供养般若波罗蜜',
     '般若无相，求定相不得者反生慢心——故问云何供养；佛答：当如供养世尊。'),
    ('帝释疑·随喜回向因缘', '尔时，释提桓因',
     '帝释疑：漏尽阿罗汉何故赞般若如着法人？——舍利弗自说因缘：为般若守护、能随喜回向故问。'),
    ('般若将导五度·盲人喻', '憍尸迦！菩萨摩诃萨般若',
     '五度如百千生盲，无般若前导不能入城；得般若将导，方名有眼、方得波罗蜜之名。'),
    ('帝释反问·何以独赞般若', '释提桓因语舍利弗',
     '帝释反诘：无檀等五度，五度亦不得波罗蜜名——何以独赞般若？'),
    ('云何生般若·诸法不生', '云何应生般若波罗蜜',
     '舍利弗进而问：云何生般若？佛答：色不生故般若生——诸法不起不生不得不失，般若应生。'),
    ('般若何所合·无所合', '如是生般若波罗蜜',
     '般若无生，与何法合？——无所合：不为得诸法故生，善与不善、世间出世间、有为无为皆不合。'),
    ('萨婆若亦不合耶', '尔时，释提桓因白佛言',
     '帝释独问：连佛果萨婆若也不合吗？——爱未断故问；佛答亦不合、亦不得。'),
    ('舍般若二缘·合念与恶取空', '若菩萨摩诃萨行般若波罗蜜时',
     '作「合与不合」念是舍般若；执「无所有空虚不坚固」亦是舍——两边皆失。'),
    ('信般若·为信何法', '信般若波罗蜜，为信何法',
     '空亦不可得，决定心信于何法？——佛答：色等一切法不可得故不可信；信般若即不信一切法。'),
    ('摩诃波罗蜜·不作大小', '是般若波罗蜜名为摩诃波罗蜜',
     '经二换题：须菩提赞般若为大波罗蜜——于色乃至佛不作大小、合散、广狭、有力无力。'),
    ('凡夫作大小·般若随法性', '凡夫人心，于诸法中随意',
     '急则心缩、乐则心宽；指业指数合为色是作大，执微尘是作小——般若随色性如实观，不作大小。'),
    ('力不成就·重问再破', '问曰：先说“色等诸法不作',
     '先说不作有力无力，今何以又说力不成就？——恐听者谓「般若能观即有大力」，故再破之。'),
    ('信解者从何来·信谤品', '有菩萨摩诃萨，信解是般若',
     '经三换题信谤品：信解深般若者从何处终、发心几时、供养几佛？——从他方佛土来，无量劫常行六度。'),
    ('破法人堕大地狱', '是人毁呰三世诸佛一切智',
     '闻深般若舍去毁谤者：从阿鼻至阿鼻遍历十方，罪薄生畜生下贱之家——破法之报。'),
    ('五逆与破法·不相似', '尔时，舍利弗白佛言：“世尊',
     '五逆但坏肉身，谤般若坏佛母法藏——自失亦令他失，相去悬远；故佛不听问其受身大小。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('盲喻之辩', [
        ('问曰：五波罗蜜，应以五盲人作喻',
         '五盲足矣，何以说「百千」？',
         '答：此中说力势不论多少；导五不足为贵故说百千——波罗蜜实有八万四千种。'),
        ('问曰：檀波罗蜜亦有眼',
         '檀度有眼（信罪福破邪见），何故喻无眼？',
         '答：布施中智慧是客非正体；如盲有手足力，得有眼人示导方随意成办。'),
        ('帝释问：“汝自说诸波罗蜜和合',
         '六度和合互助，何以独归功般若？',
         '答：六事和合互相佐助，但般若力大——如合散众药随石得名、大军摧敌功归主将。'),
    ], '舍利弗已问供养般若事'),
    ('萨婆若之辩', [
        ('问曰：若尔者，帝释已知',
         '何以独问「萨婆若不合」？',
         '答：帝释深着般若，于萨婆若爱未断，故问「乃至萨婆若亦不合耶」。'),
        ('问曰：云何如佛心合？',
         '云何如佛心合？',
         '答：不取相、不受、不住、不着、不断——深入大悲救众生，菩萨应如佛心合。'),
    ], '帝释欢喜，赞言'),
    ('力不成就之辩', [
        ('问曰：先说“色等诸法不作',
         '不作有力无力，何以又说力不成就？',
         '答：上说般若能观，听者或谓「能观即有大力」——故再说众生色等力不成就，般若力亦不成就。'),
    ], '如是等种种因缘故'),
    ('破法之辩', [
        ('问曰：上已问“菩萨发意几时',
         '前已问过发心几时，何以再问？',
         '答：佛二相说般若——亦言见经如见佛，亦言不可见闻；故问云何行有行无而不堕。'),
        ('问曰：何以不说生饿鬼中？',
         '破法者何以不说生饿鬼？',
         '答：破法者多瞋恚愚痴二烦恼；悭贪方堕饿鬼，此中无悭故不说。'),
        ('问曰：舍利弗何以言“五逆罪',
         '五逆与破法，相似否？',
         '答：五逆坏肉身，谤般若坏佛母法藏；父母爱子不能施眼，般若菩萨头目髓脑施众生——相去悬远。'),
        ('问曰：舍利弗何以问是人受身大小',
         '问受身大小，佛何不答？',
         '答：说则彼或吐热血而死，或人不信反受久剧之苦——佛止不说，为未来作明诫。'),
    ], '今虽以二因缘故不说'),
]

NANnan = {
    '问曰：檀波罗蜜亦有眼',
    '问曰：舍利弗何以言“五逆罪',
    '问曰：舍利弗何以问是人受身大小',
}

STORIES = []
PREF_LEADS = {}
CUES = ()

QCARD_ANCHORS = [
    '问曰：五波罗蜜，应以五盲人作喻', '问曰：檀波罗蜜亦有眼',
    '问曰：若尔者，帝释已知', '问曰：云何如佛心合？',
    '问曰：先说“色等诸法不作', '问曰：上已问“菩萨发意几时',
    '问曰：何以不说生饿鬼中？', '问曰：舍利弗何以言“五逆罪',
    '问曰：舍利弗何以问是人受身大小',
]

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
for b in BLOCKS:                      # 去掉经论交替处的段尾「◎」标记
    if b['orig'].endswith('◎'):
        b['orig'] = b['orig'][:-1].rstrip()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 132, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL
assert sorted(CHAIN_MAP) == [4, 7, 10, 12, 13, 15, 18, 20, 25, 27, 58, 65, 75, 80, 87, 89], \
    f'链锚点定位异常: {sorted(CHAIN_MAP)}'

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    e = gend if isinstance(gend, int) else idx(gend)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else e
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b2[0] for a, b2 in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {idx(a): a for a in QCARD_ANCHORS}
assert sorted(QCARD) == [38, 40, 49, 52, 75, 105, 117, 119, 126], \
    f'问卡定位异常: {sorted(QCARD)}'

CAPTION = {0, 1, 2, 78, 131}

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
        rail = (f'<span class="rail" title="因缘 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    attrs, rail = '', ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="因缘 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="qcard{nan} has-trans"{attrs}><span class="qk">{qk}</span>{rail}'
            f'{note_html}<p class="orig">{inner}</p>'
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
        if o0.startswith('【经】'):
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0.startswith('【论】'):
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
            H.append(qcard(b, no, lab, note)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if jing_first and len(o0) <= 60 and '造' not in o0[:6] and not no:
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

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎') == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎') == '【论】']
assert jing_mk == [3, 57, 79], f'经标记异常: {jing_mk}'
assert lun_mk == [29, 63, 94], f'论标记异常: {lun_mk}'
assert BLOCKS[131]['orig'].strip() == '大智度论卷第六十二', BLOCKS[131]['orig']

SEC_BOUNDS = [(0, 14), (15, 28), (29, 56), (57, 62), (63, 77), (78, 93), (94, 131)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 131
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'

SECTIONS = [
    ('壹', '卷首 · 经一：舍利弗叹般若', '经一 · 十五段',
     '卷六十二释〈照明品〉第四十。舍利弗闻随喜义甚深，从坐而起，以十余叠赞叹礼敬般若——'
     '能照一切法、毕竟净、是诸菩萨母；问云何供养，佛答「当如供养世尊」。帝释与舍利弗往复，'
     '抛出本卷第一个大喻：五度如盲，般若为导。'),
    ('贰', '经一下：云何生 · 无所合 · 信何法', '经一 · 十四段',
     '舍利弗连问三题：云何生般若？——色不生故般若生。般若与何法合？——无所合，不为得诸法故生。'
     '帝释追到极处：连萨婆若也不合吗？佛答亦不合、亦不得。须菩提收尾：信般若，即不信一切法。'),
    ('叁', '论释一：叹辞逐句与盲喻三难', zishu(*SEC_BOUNDS[2]) + ' · 三回合攻防',
     '龙树逐句释舍利弗的赞叹，随后连起三场问难：何以说「百千」盲人？檀度信罪福破邪见，何故喻无眼？'
     '六度和合如四大不相离，何以独归功般若？末以「石散得名、大军归将」二喻作答。'),
    ('肆', '经二：摩诃波罗蜜', '经二 · 六段',
     '须菩提疑心开解而赞叹：般若名大波罗蜜——于色乃至佛，不作大小、不合散、不无量非无量、'
     '不广狭、不有力无力。新发意若离五度而作此念，即是「不行般若波罗蜜」。'),
    ('伍', '论释二：不作大小与二法无生', zishu(*SEC_BOUNDS[4]) + ' · 一问难',
     '凡夫随心作大小：急则心缩、乐则心宽；般若随色性如实观。龙树又申「复有大因缘」：离五度行般若'
     '则堕空相——先着大小是失，着不大不小亦是失。二法（众生、法）无生故，般若诸相俱不成就。'),
    ('陆', '经三：信谤品——破法之诫', '经三 · 十六段',
     '卷末换题〈信谤品〉。信解深般若者从他方佛土来、无量劫常行六度；反面是破法人——'
     '闻深般若舍去毁谤，堕大地狱展转十方。五逆与破法孰重？佛言不相似，且不听问其受身大小。'),
    ('柒', '论释三：破法罪与五逆之校量', zishu(*SEC_BOUNDS[6]) + ' · 四回合攻防',
     '龙树校量罪报：五逆但坏肉身，谤般若坏佛母法藏，自失亦令他失——如父母不能施眼，'
     '般若菩萨头目髓脑施众生。释「衰浊黑性」：善法不增如浊水不中饮。佛止不说受身大小，为未来世作明诫。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十二 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">照明品 — 舍利弗叹般若 — 盲人喻 — 摩诃波罗蜜 — 信谤品 · 破法之诫</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十二：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 62
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十二</b>（照明品 · 信谤品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>卷六十二释〈照明品〉第四十，卷末开〈信谤品〉第四十一。前半是一卷<b>赞歌</b>：舍利弗以十余叠赞叹礼敬般若——能照一切法、毕竟净、与世尊不二；帝释问难五度与般若的关系，抛出著名的<b>盲人喻</b>。后半是一记<b>警钟</b>：信解深般若者从何方来，毁谤破法者受何等报。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>页内以分隔条标出<b>经文</b>与<b>论释</b>：<span class="fu-demo">【经】</span>是《摩诃般若波罗蜜经》原经文，用青铜色「经」声部；<span class="fu-demo">【论】</span>是龙树的解释。论中<b>问曰</b>多是设问或代人发难，<b>答曰</b>是作答；左侧<b>因缘轨</b>标出全卷十六重推进。</p>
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
    <p>① 经一：叹般若与盲人喻（20 分钟）→ ② 经一下：无所合·信何法（15 分钟）→ ③ 论释一：三场问难与石散喻（20 分钟）→ ④ 经二＋论释二：摩诃波罗蜜（15 分钟）→ ⑤ 经三＋论释三：破法之诫（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">般若与世尊不二</div><div class="sub">当如供养世尊</div><div class="tap">点击展开</div></div>
    <div class="back">世尊不异般若波罗蜜，般若不异世尊；诸佛贤圣皆从般若出生，般若修集即变为一切智——供养般若即是供养佛，故佛答「当如供养世尊」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">五度如盲，般若为导</div><div class="sub">石散得名 · 大军归将</div><div class="tap">点击展开</div></div>
    <div class="back">六度和合互助，如四大不相离；但般若力大——如合散众药因石势大随石得名、大军摧敌功归主将。五度得般若将导，方名有眼、方得波罗蜜之名。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">破法罪重于五逆</div><div class="sub">宁失身命 · 终不破法</div><div class="tap">点击展开</div></div>
    <div class="back">五逆但坏肉身，毁谤般若则坏佛母法藏——自失大利亦令他失，堕大地狱展转十方。佛不听问破法人受身大小，闻受苦久远足为未来世明诫。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="世尊不异般若波罗蜜——般若修集即变为一切智，诸佛、菩萨乃至一切善法皆从般若出生；供养般若即供养佛。"><b>问一</b>为什么供养般若当如供养世尊？</div>
  <div class="qz" data-a="六事和合互相佐助，但般若力大：如合散众药因石势大名为石散、大军摧敌功归主将——五法因般若方得波罗蜜名字。"><b>问二</b>六度和合互助如四大不相离，何以独赞般若？</div>
  <div class="qz" data-a="五逆出佛身血、杀罗汉但坏肉身，不坏法身；毁谤般若则坏佛母法藏——自失亦令他失，相去悬远，故佛言不相似。"><b>问三</b>五逆罪与破法罪为什么不相似？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十三</b>　〈信谤品〉后半。毁谤与受持的对照将步步展开：破法者的「衰浊黑性」之报、两舌教人弃舍般若之罪，以及受持读诵者的功德校量。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd62-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/62.md 双语对勘版与 split/62.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十二</div>',
              FOOT, count=1, flags=re.S)
FOOT = FOOT.replace("querySelectorAll('.seg[id^=\"ch-\"]')",
                    "querySelectorAll('.seg[id^=\"ch-\"],.qcard[id^=\"ch-\"]')")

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
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split('：')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(131)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(132)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(132)), '有段落未落盘'
assert covered == set(range(132)), f'段落覆盖异常: 缺 {sorted(set(range(132)) - covered)}'
n_no_trans = sum(1 for b in BLOCKS if not b['trans'])
assert n_no_trans == 0, f'无译文块: {n_no_trans}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, qcards={len(QCARD)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
