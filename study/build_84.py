#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十四 · 三慧品之余 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / lemma-card / v-jing / jing_next 持久到下一个【论】（build_55 先例）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/84.md')
NOTES = os.path.join(ROOT, 'split/84.notes.md')
OUT = os.path.join(ROOT, 'study/84.html')

sys.argv = ['build_84.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十三重推进 ----------------
CHAIN = [
    ('立疑总起·三乘三聚', '“世尊！若诸法无所为', 2,
     '诸法无作无起，云何分别三乘、三聚？——佛答：皆世俗法故说，非第一义。'),
    ('五眼不见·云何得菩提', '“世尊！若佛以五眼观', 3,
     '五眼不见众生生死中可度者，云何得阿耨多罗三藐三菩提？——四句征问，引出化人喻。'),
    ('化人喻·不住二相', '“须菩提！譬如佛所化人', 6,
     '化人有来去坐立而不住有为无为相——佛得菩提亦如是，无所住。'),
    ('真化无差·供养等福', '“世尊！若一切法如化', 8,
     '佛与化人有何差别？——无差别；供养化佛乃至无余涅槃，福德不尽。'),
    ('一称南无佛·福毕苦不尽', '佛告须菩提：“置是化佛', 11,
     '置化佛不论——但以敬心念佛，乃至一称南无佛，福德至毕苦不尽。'),
    ('名相不坏实相', '“世尊！若诸法实相不应', 13,
     '佛分别说是色是受，岂不坏诸法相？——但以名字相示法令众生解；名相亦空。'),
    ('三智分齐', '尔时，须菩提白佛言', 17,
     '一切智是二乘智、道种智是菩萨智、一切种智是佛智——本卷判教分齐。'),
    ('实际作证·四句征问', '“世尊！如佛说菩萨摩诃', 22,
     '应具足诸道，不应实际作证耶？——住道、住非道皆有过，佛反问须菩提。'),
    ('断惑无异·断习有异', '“世尊！一切智、道种智', 27,
     '三乘断烦恼无差别；断习有差别——蜜婆私诧猕猴跳树、毕陵伽婆蹉唤「小婢」。'),
    ('习不名真烦恼', '“世尊！若无为法中不可', 31,
     '无为法中无差别，何以说习断不断？——习不名真烦恼，身口惯习似烦恼非烦恼。'),
    ('般若名义·第一度', '“世尊！常说般若波罗蜜', 36,
     '何以名般若波罗蜜？——第一度、到彼岸、析法至微尘不得坚实、如法性实际摄入。'),
    ('行深般若义·义与非义', '“复次，须菩提！菩萨摩诃萨欲', 39,
     '应行无常苦空无我义乃至十智；义与非义皆不可得——贪欲非义、无记非义非非义。'),
    ('有为般若·无为般若', '“世尊！菩萨摩诃萨不学', 45,
     '不学无为般若得一切种智耶？——学有为住十地具足六度，学无为灭烦恼习成佛道。'),
    ('不以二法·不以不二法', '“世尊！不二法能得不二', 46,
     '不二法能得不二法？二法能得不二法？皆不也——云何当得一切种智？'),
    ('无所得即是得', '佛言：“不也！”须菩提言', 48,
     '不以二法、不以不二法云何得？——无所得即是得，以是得无所得。'),
    ('释三乘三聚·世俗法故说', '释曰：须菩提复问世尊', 50,
     '凡夫着五众故生疑；佛观众生一聚不可得——三乘三聚皆世俗说，非第一义。'),
    ('供养等福·真化无异', '须菩提意已信伏，种种因缘', 58,
     '供养化佛真佛其福不异——佛得诸法实相故，福无尽；一称南无佛亦毕苦不尽。'),
    ('名相释·随世俗说', '尔时，须菩提问佛：“世', 72,
     '圣人随世俗言说，于中无有名相著——如凡夫说苦著名取相，佛说苦而心不着。'),
    ('三智结断释', '尔时，须菩提欲难故，先定佛语', 76,
     '佛自说三智差别；次明断习——习不名真烦恼，二乘习在、佛习都尽。'),
    ('一切种智·摄有无二事', '“一切种智”是佛智。', 89,
     '一切种智通达三世无碍，知大小精粗无事不知——摄有无二事故名一切种智。'),
    ('蜜婆私诧·习相之喻', '有人虽断一切烦恼', 94,
     '猕猴跳树、唤恒神「小婢」——习在；骂赞无异、食马麦、空钵——佛习都尽，如真金烧磨色不变。'),
    ('第一度·到彼岸', '佛言：“以第一度，一切法', 102,
     '声闻下智度、辟支佛中智度、菩萨上智度；彼岸名尽一切智慧边——如、法性、实际摄入。'),
    ('义非义·云何行般若', '若深般若中义、非义不', 119,
     '深般若中义与非义皆不可得，云何为义故行？——贪欲非义不应行；虚空如不能益损众生。'),
    ('着心说非义·无著说实义', '以着心故，说般若无“义”', 125,
     '以世谛故说义，第一义中无义无非义——学有为般若住十地，学无为般若成佛道。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('第一义之辩', [
        ('问曰：佛实住第一义中得道',
         '佛实住第一义得道，何以答「不」？',
         '答：须菩提为新发意著者故问；颠倒有法尚不可住，何况第一义——实得菩提而无所住。'),
    ], 56),
    ('化行之辩', [
        ('问曰：化人来去说法可尔',
         '化人说法可尔，云何能行六度？',
         '答：不言化人实能行，众生眼见似有所行——如经中说，乃至「须扇多」。'),
        ('问曰：化佛无十力等诸功德',
         '化佛无十力，云何与真佛等？',
         '答：十力等功德皆入诸法实相；离实相则非佛法，堕颠倒邪见。'),
        ('问曰：若尔，真、化中定有',
         '恶心出佛身血，何以不说化佛？',
         '答：经中不辩真化；供养化佛得具足福，恶心毁谤亦应得逆罪。'),
        ('问曰：若尔者，毗尼',
         '毗尼何以言杀化人不犯杀戒？',
         '答：毗尼为世间事摄众僧结戒，逐假名不论实相——意业最大。'),
        ('问曰：云何但空称佛名字',
         '空称佛名，何以福毕苦不尽？',
         '答：曾闻佛功德故称名得无量福；真化无异，佛福田供养福无量。'),
    ], 72),
    ('实际作证之辩', [
        ('问曰：佛何以故不直答',
         '佛何以不直答而反问须菩提？',
         '答：须菩提自了无惑、贵尚佛证；着心四句戏论故问——佛借问显义。'),
        ('问曰：须菩提住金刚三昧',
         '住金刚三昧，云何言「不住道中」？',
         '答：住名取相定有是法；汝以无所住心得解脱——菩萨不住四句而证实际。'),
    ], 89),
    ('般若名义之问', [
        ('问曰：上来常说般若波罗蜜相',
         '上来常说般若相，今何以更问？',
         '答：不但问相——问般若以何义故名般若波罗蜜。'),
    ], 102),
    ('如实智之辩', [
        ('问曰：如先品说，若常、若无',
         '常无常不名行般若，今何言行无常义？',
         '答：着心戏论无常不名行；无著不戏论、为破常倒——行无常即是行般若。'),
        ('问曰：三藏中但有十智',
         '三藏但有十智，此中何以有如实智？',
         '答：大法能受小法，小不能受大——是故名大乘。'),
        ('问曰：十智各各有体相',
         '十智各有体相，如实智有何相？',
         '答：能知诸法实相——如、法性、实际，是名如实智相。'),
        ('问曰：若除佛更无如实知者',
         '除佛更无如实知，二乘云何得涅槃？',
         '答：如实智有具足与不具足；如闇室然灯——初灯已除一分，后来灯明益增。'),
    ], 119),
]

PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：佛实住第一义中得道', '问曰：化人来去说法可尔',
          '问曰：化佛无十力等诸功德', '问曰：若尔，真、化中定有',
          '问曰：若尔者，毗尼', '问曰：云何但空称佛名字',
          '问曰：须菩提住金刚三昧', '问曰：如先品说，若常、若无',
          '问曰：三藏中但有十智', '问曰：若除佛更无如实知者'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 132, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 38, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [1] and lun_mk == [49], f'经论标记异常: {jing_mk}/{lun_mk}'

CHAIN_MAP = {}
for n, (lab, anchor, exp, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i == exp, f'链{n}锚点错位: {anchor} -> {i} (期望 {exp})'
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    assert isinstance(gend, int)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else gend
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {53, 56, 60, 62, 64, 69, 84, 87, 100, 108, 110, 112, 115}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 131}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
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
    inner = bt.termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def emit_range(s, e, covered, jing=False):
    lr = [r for r in ROUND_SPANS if s <= r[0] <= e]
    assert all(b2[0] >= a[1] for a, b2 in zip(lr, lr[1:])), '回合区间重叠'
    k = 0
    jing_mode = jing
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
        if o0 == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0 == '【论】':
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o0), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if no:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            elif len(o0) <= 60:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            covered.add(i); continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note)); RENDER_LOG.append((i, 'seg'))
        covered.add(i)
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

a1 = idx('“世尊！若诸法实相不应')
a2 = idx('尔时，须菩提白佛言')
a3 = idx('须菩提白佛言：“世尊！常说般若波罗蜜')
a4 = lun_mk[0]
a5 = idx('尔时，须菩提问佛：“世')
a6 = idx('佛言：“以第一度，一切法')
a7 = idx('问曰：如先品说，若常、若无')
assert a1 == 13 and a2 == 17 and a3 == 36 and a4 == 49 and a5 == 72 and a6 == 102 and a7 == 108

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, a3 - 1), (a3, a4 - 1),
              (a4, a5 - 1), (a5, a6 - 1), (a6, 131)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 131
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, True, True, False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 立疑总起与化人喻', '经 · 三慧品之余 · ' + zishu(*SEC_BOUNDS[0]),
     '本卷续释〈三慧品〉。总疑难只有一句：诸法无所为、无所作、如幻如化，为什么还有三乘、三聚、'
     '断惑高下？佛以化人喻作答：化人行六度、得菩提、转法轮，实无众生可度——佛亦如是。'),
    ('贰', '经二 · 名相不坏与三智分齐', '经 · 三慧品之余 · ' + zishu(*SEC_BOUNDS[1]),
     '佛分别说是色是受，岂不坏诸法相？——但以名字相示法令众生解。继而判三智高下：一切智是'
     '二乘智、道种智是菩萨智、一切种智是佛智；断惑无异，断习有异。'),
    ('叁', '经三 · 般若名义：义与非义', '经 · 三慧品之余 · ' + zishu(*SEC_BOUNDS[2]),
     '般若何以名般若波罗蜜？——第一度、到彼岸、析法至微尘不得坚实。行深般若义：义与非义'
     '皆不可得；终以「不以二法、不以不二法——无所得即是得」收束经文。'),
    ('肆', '论一 · 真化之辩', '论释 · 五回合 · ' + zishu(*SEC_BOUNDS[3]),
     '龙树随文作疏：化人何能行六度？化佛无十力云何等？恶心出佛身血、毗尼结戒、空称佛名——'
     '五个回合连环攻防，收在「真佛化佛无异，佛福田供养福无量」。'),
    ('伍', '论二 · 名相三智断习之释', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[4]),
     '圣人随世俗说名相而不著；三智何故不直答而反问？——住金刚三昧云何言不住？末以蜜婆私诧、'
     '毕陵伽婆蹉、食马麦诸例，明习不名真烦恼。'),
    ('陆', '论三 · 般若名义之辩', '论释 · ' + zishu(*SEC_BOUNDS[5]),
     '「上来常说般若相，今何以更问？」——不但问相，问般若以何义故名般若：第一度、到彼岸、'
     '如法性实际摄入，般若能生一切智慧乐说辩才。'),
    ('柒', '论四 · 如实智之辩与无所得', '论释 · 四回合 · ' + zishu(*SEC_BOUNDS[6]),
     '着心戏论无常不名行般若；三藏十智外何以有如实智？如闇室然灯——二乘菩萨未遍，唯佛具足。'
     '收束全卷：无所得即是得，以是得无所得。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷八十四 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">化人喻 — 真化无差 — 三智分齐 — 断习有异 — 般若名义 — 如实智 — 无所得即是得</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十四：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 84
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十四</b>（三慧品之余）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷释〈三慧品〉后半。总疑难一句：诸法无所为、无所作、如幻如化，为什么还有三乘、三聚、断惑高下、般若之名？佛以<b>化人喻</b>作答，论中广辩真佛与化佛无异；再判<b>三智分齐</b>（一切智／道种智／一切种智）、<b>断习有异</b>，末归于「<b>无所得即是得</b>」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>页内以分隔条标出<b>经文</b>与<b>论释</b>：<span class="fu-demo">【经】</span>是《摩诃般若波罗蜜经》的原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>是龙树的义疏，以<b>问曰／答曰</b>推进。左侧<b>节点轨</b>标出全卷二十四重推进，紫签<b>回合</b>标出论中攻防。</p>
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
    <p>① 经一「化人喻」与论一「真化之辩」五回合（30 分钟）→ ② 三智分齐与断习之喻（15 分钟）→ ③ 般若名义与如实智四回合（20 分钟）→ ④ 「无所得即是得」收束（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">真佛化佛无差别</div><div class="sub">同以诸法实相为福田</div><div class="tap">点击展开</div></div>
    <div class="back">佛与化人无有差别，同以诸法实相为体；供养化佛乃至一称南无佛，福德至毕苦不尽——以一切法实相无别无异故。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三智分齐，断习有异</div><div class="sub">二乘智 · 菩萨智 · 佛智</div><div class="tap">点击展开</div></div>
    <div class="back">一切智总相知法是二乘智；道种智遍知一切道度生而不取证是菩萨智；一切种智寂灭遍知、习气都尽是佛智。烦恼断无差别，习不名真烦恼。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无所得即是得</div><div class="sub">不以二法 · 不以不二法</div><div class="tap">点击展开</div></div>
    <div class="back">不二法即是无为，无有得不得相；二法虚诳不实——二俱不可得。无所得即是得，以是得无所得：得一切种智不以二法故。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="化佛虽无十力别相，十力等功德皆入诸法实相；若离实相则非佛法——佛得诸法实相故，供养福无尽，化佛亦不离实相。"><b>问一</b>化佛无十力等功德，云何与真佛等？</div>
  <div class="qz" data-a="习是断后残留的身口惯习，似烦恼而非真烦恼：如蜜婆私诧猕猴跳树、毕陵伽婆蹉唤恒神「小婢」；佛则骂赞无异、食马麦、空钵而出——习都尽。"><b>问二</b>「烦恼断无差别，断习有差别」——习是什么？</div>
  <div class="qz" data-a="不二法即是无为，无为无有得不得相；二法虚诳不实，行不实云何得实法？二俱不可得故——无所得即是得，以是得无所得。"><b>问三</b>「不以二法、不以不二法」云何得一切种智？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十五</b>　〈道树品〉〈菩萨行品〉〈种善根品〉。不得众生而为众生求菩提——如于虚空种树；正因一切法无所有，才能不受果报、纯为众生而修。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd84-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/84.md 双语对勘版与 split/84.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十四</div>',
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
    emit_range(s, e, covered, jing=SEC_JING[k])
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split(' · ')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(132)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(132)), '有段落未落盘'
assert covered == set(range(132)), f'段落覆盖异常: 缺 {sorted(set(range(132)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
