#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十四 · 转不转品第五十六之余 / 灯炷品第五十七(首) · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
本卷为经论交替卷（三组【经】/【论】）；论中五处设问皆龙树自问自答，升级为问卡，
并入两组回合（「何始不退之辩」二回合、「深奥之辩」三回合）；本卷无他宗问难（NANnan 空）。
特例：卷七十五预告按 split/75.md 实题「灯喻品第五十七之余」撰写。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/74.md')
NOTES = os.path.join(ROOT, 'split/74.notes.md')
OUT = os.path.join(ROOT, 'study/74.html')

sys.argv = ['build_74.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十一重单元 ----------------
CHAIN = [
    # —— 壹 经一 · 转不转品之余（blocks 4–22）——
    ('今当更说·不说五众等', '“复次，须菩提！今当更说',
     '佛再细说不退相：常不离菩提心故，不说五众、十二入、十八界事——常念观其空相。'),
    ('不喜说世间事', '“是菩萨摩诃萨不好说官事',
     '不好说官、贼、军、斗、妇女事——住空相、如中，不见贵贱得失憎爱好丑。'),
    ('但好说般若·六度无弊', '但好说般若波罗蜜，不远离',
     '不说聚落城邑国事我事，但好说般若；行六度不为悭贪破戒等六弊事。'),
    ('念佛心·方便生欲界', '“是人常愿欲见诸佛',
     '昼夜念佛、随愿往生有佛国土；虽得诸禅，以方便力留生欲界度众生。'),
    ('住诸空·自地了了', '行般若波罗蜜时，住内空、外空',
     '住十八空、四念处乃至三解脱门，于自地了了——不见少法若转若不转，故不疑。'),
    ('五逆喻·心常不动', '住是地中，净佛世界、成就',
     '如五逆罪心至死相随，不退心常随逐；天人阿修罗不能动转——出一切世间上。'),
    ('魔作佛身来试', '是菩萨摩诃萨若恶魔作佛身来',
     '魔作佛身劝取罗汉、言汝无受记无生忍——心不异不没不惊不畏，自知必受记。'),
    ('护法不惜身命', '为护持诸法故，不惜身命',
     '不为护一佛法，为护三世十方诸佛法——愚痴人谤「一切诸法真空」时，以身殉之。'),
    ('陀罗尼·闻持不忘', '阿鞞跋致菩萨摩诃萨闻佛说法',
     '闻法不疑不悔、受持不忘——得闻持等陀罗尼故；凡有所说皆能持。'),
    # —— 贰 论释一（blocks 24–67）——
    ('乐毕竟空·不说决定相', '是菩萨常不离阿耨多罗三藐',
     '常不离菩提心，乐行毕竟空故，不喜分别五众等决定相；外道说诸国事，菩萨不尔。'),
    ('留爱慢·生欲界', '是菩萨虽离欲得诸禅定',
     '「生欲界」者故留爱、慢分，不以禅定果报生色无色界——但以禅定柔和其心。'),
    ('自地证·树杌疑喻', '复次，是菩萨安住内空等诸',
     '安住即深入通达；「疑」名取相——如夜见树杌；无相三昧不取相，则无生疑处。'),
    ('须陀洹喻·三结断', '此中佛说譬喻：“如须陀洹',
     '须陀洹三结断故自知得无漏法、于四谛不疑；不退菩萨得实相时亦不生疑。'),
    ('二譬喻·心厚重', '此中佛说二譬喻',
     '须陀洹心常不却、五逆心罪毕乃除——如人着衰鬼常随逐；不退心复过于是。'),
    ('魔试无生忍', '佛为验是菩萨故作譬喻',
     '魔言「无生忍法即是无一切法，云何可得忍」——闻已心不退没，自知必从佛受记。'),
    ('试金弹声·佛不与二乘记', '若菩萨不随此变化佛身语',
     '身是而言非——如试金钱弹之声出；诸佛欲令一切入佛道，终不与声闻记。'),
    ('大军退败喻·闻法现相', '譬如大军，退败则怖懅',
     '军败卧地似死，鞭之瘾疹起则知必活——闻深法衣毛皆竖者，决定成佛之相。'),
    ('狂人谤空·没命护法', '若佛、若佛弟子，于大会',
     '狂人着毕竟空出其过罪，菩萨没命佐助破邪见——为法而死，胜无益而生。'),
    ('般若正义·无生忍入位', '此般若波罗蜜中，若菩萨具',
     '具足六度、深观不生不灭而不着——信力通达，得无生忍入菩萨位，名阿鞞跋致。'),
    # —— 叁 灯炷品经一（blocks 70–79）——
    ('大功德·四无碍智', '世尊！是阿鞞跋致',
     '须菩提赞大、无量、无边功德成就；佛言：得不共二乘之智，生四无碍智。'),
    ('何等是深奥处', '何等是深奥处',
     '空、无相、无作乃至如、法性、实际、涅槃——佛叹须菩提能为不退问深奥义。'),
    ('色如深奥·非即非离', '“世尊！云何色深奥',
     '色如深奥故色深奥——如非是色、非离色，如泥非即是瓶、不离泥有瓶。'),
    ('离色处涅槃·微妙方便', '微妙方便力故，令阿鞞跋致',
     '佛以微妙方便，令菩萨离色等一切法处涅槃——不着涅槃、不住世间。'),
    ('淫欲人喻·一念超劫', '譬如多淫欲人，与端正净洁',
     '念念在彼者一日夜多念——与般若相应，一念顷超越劫数，近阿耨多罗三藐三菩提。'),
    # —— 肆 论释二（blocks 81–107）——
    ('四无碍·问难无穷', '菩萨住是般若波罗蜜中',
     '义、法、辞、乐说四无碍——安住其中，众生问难如大海水不可倾竭。'),
    ('空无所有·以何为深', '得是空已，观一切法相',
     '得道空非口说空——内不见我、外不见实法；空亦复空，不着空故深。'),
    ('离二边·毕竟空中道', '离是二边说中道',
     '不以三昧力故空、不缘外故空——因缘生法无自性，即毕竟空，从本以来空。'),
    ('实相深浅·一念福无量', '诸法实相，得有深浅',
     '福田深浅在实相：凡夫行慈悲不如须陀洹——菩萨深入实相，一念福德无量。'),
    # —— 伍 经二 · 七番校量（blocks 109–128）——
    ('离般若·恒沙劫布施', '远离般若波罗蜜，如恒河沙等劫布施三宝',
     '七番校量之首：离般若恒沙劫布施三宝，不如深般若中一日如说修行。'),
    ('因缘起法虚诳之难', '须菩提白佛言：“世尊！如佛所说',
     '须菩提难：因缘起法从妄想生非实，云何得福？——佛答：菩萨知其亦空，心不着故。'),
    # —— 陆 论释三（blocks 130–151）——
    ('般若是诸佛母', '又复远离般若，恒河沙等劫',
     '六度、法施、四念处、回向、随喜，一切校量同归一因——般若是诸佛母。'),
    ('须菩提难·金刚摧山', '尔时，须菩提难佛',
     '有为法虚诳，云何一日福德胜？——心不着故福德清净：如金刚虽小摧破大山。'),
    ('四名一义·毕竟空', '是空法即不可尽，不可尽故',
     '无尽、无数、无量、边不可得——四事名异义一，所谓毕竟空。'),
    ('不可说·无增无减', '诸法实相虽不可说',
     '实相不可说，佛以方便强名而说；不可说义无增无减——六度乃至十八不共法亦尔。'),
    ('寂灭相·结归无上道', '“寂灭”者，不增不减',
     '寂灭者不增不减、灭诸戏论；常念无上道寂灭相，一切法同寂灭——疾得无上道。'),
]
CHAIN_TOTAL = len(CHAIN)

# 论中五处设问皆龙树自问自答；升级为问卡并入两组回合（build_61 先例：问卡居回合首）
QCARD_ANCHORS = [
    '问曰：得何事来，名阿鞞跋致', '问曰：若尔者',
    '问曰：诸有法种种细分别', '问曰：此中说空等法深', '问曰：二乘无漏法',
]

ROUND_GROUPS = [
    ('何始不退之辩', [
        ('问曰：得何事来，名阿鞞跋致',
         '得何事来，方名阿鞞跋致？',
         '答引毗昙与毗尼譬喻：过三僧祇劫种相因缘、见然灯佛受记——自此名不退；般若中则无生忍入位。'),
        ('问曰：若尔者',
         '读诵随顺而未得定者，退不退？',
         '答：不名不退——甚深法尚无疑，何况初门；未得者分信疑多少二种，习柔顺忍断法爱方入。'),
    ], 67),
    ('深奥之辩', [
        ('问曰：诸有法种种细分别',
         '空无所有，以何为深？',
         '答：得道空非口说空——观诸相虚诳、不更愿生三界；空亦复空，于空不着故深。'),
        ('问曰：此中说空等法深',
         '此中空等法，是何等空？',
         '答：非三昧力故空、非缘外故空——离二边说中道：因缘生法无自性，即毕竟空。'),
        ('问曰：二乘无漏法',
         '二乘无漏尚无福德，况毕竟空观？',
         '答：二乘证实际烧尽功德；菩萨不证、更有生故有福——深入实相，一念福无量。'),
    ], 107),
]

# 本卷五处设问皆论主自设，无他宗问难
NANnan = set()

STORIES = []
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 153, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

DIVJ = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
DIVL = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert DIVJ == [3, 69, 108], f'经标记异常: {DIVJ}'
assert DIVL == [23, 80, 129], f'论标记异常: {DIVL}'

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL
assert not (set(CHAIN_MAP) & set(DIVJ + DIVL)), '链锚不得落在分隔条块'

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

QCARD = {idx(a) for a in QCARD_ANCHORS}
assert len(QCARD) == len(QCARD_ANCHORS), '问卡锚点重复'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块'
assert not (QCARD & set(DIVJ + DIVL)), '问卡不得落在分隔条块'

CAPTION = {0, 1, 2, 68, 152}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论', 'story': '缘'}

def clean(b):
    o = b['orig'].rstrip('◎')
    t = b['trans'].rstrip('◎') if b['trans'] else ''
    return o, t

def seg_block(b, voice, no=None, label=None, note=''):
    o, t = clean(b)
    inner = bt.mark_inline(bt.termify(html.escape(o), TERMS))
    if '\n' in o:
        inner = inner.replace('\n', '<br>')
    t = html.escape(t)
    has = ' has-trans' if t else ''
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{has}"{attrs}>{rail}'
            f'<span class="who">{VOICE[voice]}</span>'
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
    o, t = clean(b)
    inner = bt.termify(html.escape(o), TERMS)
    t = html.escape(t)
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def emit_range(s, e, covered):
    lr = [r for r in ROUND_SPANS if s <= r[0] <= e]
    assert all(b2[0] >= a[1] for a, b2 in zip(lr, lr[1:])), '回合区间重叠'
    k = 0
    jing_mode = False
    open_stack = []
    for i in range(s, e + 1):
        b = BLOCKS[i]
        o0 = b['orig'].lstrip('◎')
        covered.add(i)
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
            jing_mode = True; RENDER_LOG.append((i, 'divider')); continue
        if o0.startswith('【论】'):
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(b["orig"]), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if len(o0) <= 60 and no is None:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note)); RENDER_LOG.append((i, 'seg'))
    while open_stack:
        H.append('</div></div>'); open_stack.pop()

H = []
RENDER_LOG = []

# ---------------- 章节结构 ----------------
def zishu(s, e):
    n = sum(len(BLOCKS[i]['orig']) for i in range(s, e + 1))
    return f'约{n // 1000}千字' if n >= 1000 else f'约{n}字'

s0, s1, s2, s3, s4, s5 = 0, DIVL[0], 68, DIVL[1], DIVJ[2], DIVL[2]
assert s0 == 0 and s1 == 23 and s2 == 68 and s3 == 80 and s4 == 108 and s5 == 129

SEC_BOUNDS = [(0, 22), (23, 67), (68, 79), (80, 107), (108, 128), (129, 152)]
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert SEC_BOUNDS[-1][1] == 152

SECTIONS = [
    ('壹', '卷首 · 转不转品之余【经】', '经文 · 十九段',
     '佛更细说不退菩萨之相：不说五众、不说官贼军斗妇女、不说聚落城邑国事我事，'
     '但好说般若、不远离萨婆若心；念佛随愿往生，以方便力生欲界度众生；'
     '住自地了了不疑，心常不动；魔作佛身来试亦不惊不没；护持诸法不惜身命。'),
    ('贰', '论释一 · 释不退相之行事', zishu(*SEC_BOUNDS[1]) + ' · 论释 · 二回合',
     '龙树逐句释经：乐毕竟空故不喜分别决定相；为度众生留爱慢分生欲界；'
     '「疑」名取相——如夜见树杌；须陀洹三结断故不疑，五逆心至死相随，不退心过于是。'
     '魔试以无生忍难之，菩萨自知必受记；狂人着空谤法，菩萨没命护法。'),
    ('叁', '灯炷品【经】 · 深奥处', '经文 · 十段',
     '灯炷品开篇：须菩提赞不退菩萨大功德成就；佛说深奥处——空、无相、无作乃至涅槃；'
     '又推而广之，色乃至一切种智皆深奥，以其「如」深奥故——如非是色、非离色。'
     '末以淫欲人忆念喻：与般若相应一念，超越劫数。'),
    ('肆', '论释二 · 释深奥处', zishu(*SEC_BOUNDS[3]) + ' · 论释 · 三回合',
     '龙树释四无碍智与「深」之所以为深：得道空非口说空；空亦复空，不着空故深；'
     '离二边说中道——因缘生法无自性即毕竟空。又答二乘福德之难：证实际者烧尽功德，'
     '菩萨不证更有生故有福；福田深浅在实相，一念福德无量无边。'),
    ('伍', '经二 · 七番校量', '经文 · 二十段',
     '七番校量：离般若虽恒河沙劫布施三宝、供养圣众、行六度、法施、修四念处、'
     '回向、随喜——皆不如深般若中一日如说修行。须菩提难：因缘起法虚诳云何得福？'
     '佛答心不着故福德清净；无数、无量、无边义即毕竟空，不可说义无增无减。'),
    ('陆', '论释三 · 释校量与不可说', zishu(*SEC_BOUNDS[5]) + ' · 论释',
     '龙树总结：般若是诸佛母，故一日胜恒沙劫；须菩提之难得佛印可——心不着故胜，'
     '如金刚虽小摧破大山；虽观空而能行诸功德。末结归：四名一义即毕竟空；'
     '实相不可说，佛以方便强名而说；常念寂灭相，疾得无上道。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十四 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">转不转品之余 — 不说世间事 — 护法不惜身命 — 灯炷深奥处 — 一念超劫 — 七番校量 — 不可说</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十四：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 74
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十四</b>（转不转品之余 · 灯炷品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十四</b>，释〈转不转品〉之余并〈灯炷品〉开头。前半收束<b>不退转菩萨</b>：不谈世间事、但说般若，念佛生欲界，护法不惜身命，魔不能动；后半〈灯炷品〉以<b>深奥处</b>（空乃至涅槃）与<b>七番校量</b>收束——离般若虽恒河沙劫布施，不如一日如说修行。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>；朱色「论释」后是<b>龙树的义疏</b>。本卷五处设问皆龙树自问自答，升级为问卡，并入两组回合：<b>「何始不退之辩」</b>与<b>「深奥之辩」</b>——论主设问，非他宗问难。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-jing"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一「不说世间事」诸相连读（15 分钟）→ ② 精读三喻：<b>树杌疑喻</b>、<b>大军退败喻</b>、<b>泥瓶喻</b>（15 分钟）→ ③ 深奥之辩三回合（15 分钟）→ ④ 七番校量与「不可说」（20 分钟）→ ⑤ 金刚摧山与寂灭相结成（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">不谈世间事，但说般若</div><div class="sub">住空相如中 · 不见贵贱得失</div><div class="tap">点击展开</div></div>
    <div class="back">官事、贼事、军事、斗事、妇女事、聚落城邑国事我事——菩萨一概不喜说，因为住诸法空相、如、实际、法性中，不见贵贱得失憎爱好丑。行六度亦不为六弊，昼夜念佛、方便生欲界度众生。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">护法不惜身命</div><div class="sub">狂人谤空时 · 没命佐助</div><div class="tap">点击展开</div></div>
    <div class="back">护的不是一佛之法，是三世十方诸佛之法。愚痴人着毕竟空出其过罪时，菩萨没命佐助——无量世为烦恼邪见丧身无数，今为诸佛法有益而死，胜无益而生。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">一日般若胜恒沙劫布施</div><div class="sub">心不着故福德清净 · 金刚摧山</div><div class="tap">点击展开</div></div>
    <div class="back">离般若虽恒河沙劫布施三宝、随喜回向，不如深般若中一日如说修行——般若是诸佛母；知福德虚诳而心不著，清净故胜：如金刚虽小，能摧破大山。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="因为住诸法空相、如、实际、法性中——不见法若贵若贱、若得若失、若憎若爱、若好若丑。我未得佛道，但应说度众生法，不应说余事。"><b>问一</b>为什么不退菩萨「不好说官事、贼事、军事」等世间事？</div>
  <div class="qz" data-a="「疑」名取相有所得——如人夜见树杌，寻复生念「人形亦尔」，取此二相故名疑。菩萨行无相三昧，一切法中不取相，疑无住处故无疑；如须陀洹三结断故于四谛不疑。"><b>问二</b>「疑」是怎么生起的？菩萨为什么能无疑？</div>
  <div class="qz" data-a="般若是诸菩萨道与诸佛母，乘是道疾得菩提；且菩萨知所作福德虚诳不实，心不著——福德清净故胜，如金刚虽小摧破大山；不远离般若，于萨婆若终不退转。"><b>问三</b>离般若恒河沙劫布施，为什么不如一日行般若？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十五</b>　〈灯喻品〉第五十七之余。灯喻正面展开：初心与后心不俱，善根云何增益？——如灯炷虽念念灭，而照用相续烧尽膏油；一灯燃百千灯，灯灯相续、本洞无缺。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd74-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/74.md 双语对勘版与 split/74.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十四</div>',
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
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
SEC_SHORT = ['壹 转不转品余·经', '贰 论释·不退相行事', '叁 灯炷品·深奥处·经', '肆 论释·释深奥处',
             '伍 经·七番校量', '陆 论释·校量与不可说']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(153)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(153)), '有段落未落盘'
assert covered == set(range(153)), f'段落覆盖异常: 缺 {sorted(set(range(153)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}({len(ROUND_GROUPS)}组), '
      f'qcards={len(QCARD)}, chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
