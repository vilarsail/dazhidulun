#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十六 · 学空不证品第六十 / 梦中不证品第六十一(首) · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
全卷主题「学空而不取证」：经一立宗（学时非证时）配三喻，论释一以「观空不证之辩」
一回合呈现（涅槃道云何不取证→菅草喻→深入与不专心）；梦中不证品广说验相与微细魔事。
论中六处设问皆龙树自问自答，升级为问卡；本卷无他宗问难（NANnan 空）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/76.md')
NOTES = os.path.join(ROOT, 'split/76.notes.md')
OUT = os.path.join(ROOT, 'study/76.html')

sys.argv = ['build_76.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十三重单元 ----------------
CHAIN = [
    # —— 壹 经一 · 学空不证品（blocks 4–21）——
    ('云何学空·云何入空', '须菩提白佛言：“世尊！若菩萨',
     '行般若时云何学入空、无相、无作三昧与四念处八圣道？——佛答观三界空而不令心乱。'),
    ('云何住空不作证', '如佛所说，菩萨摩诃萨不应空',
     '须菩提追问：既入空中，云何不作证？——先作愿「我今学时非是证时」，不专系在缘。'),
    ('学时非证时', '我是学檀波罗蜜时，非是证',
     '学六度、三十七品、三三昧、十力诸法乃至一切种智时，皆非取证须陀洹乃至辟支佛道时。'),
    ('行三十七品而不取证', '学空观，住空中；学无相',
     '学空观住空中、修四念处不证四念处——虽学虽行三十七品，不作二乘果证。'),
    ('壮夫过险道喻', '譬如壮夫劲勇猛健',
     '壮夫扶将老弱过险道，智力具足不遇贼害——菩萨住四无量心、具足六度，不取漏尽证。'),
    ('有翼鸟·不住空', '譬如有翼之鸟',
     '飞腾虚空而不堕坠，虽在空中亦不住空——学三解脱门亦不作证，故不堕二乘地。'),
    ('后箭射前箭喻', '譬如健人，学诸射法',
     '仰射虚空以后箭拄前箭，箭箭相拄不令堕地——善根未具足则不于实际作证，成就则证。'),
    ('叹难·学而不堕落', '菩萨摩诃萨所为甚难',
     '虽学实际、如、法性、毕竟空乃至三解脱门，终不中道堕落——以不舍众生本愿故。'),
    ('欲观甚深·先念众生', '欲观是诸甚深法',
     '众生长夜着我相知者见者相——为断众生诸相故当说法；以是心不取实际证。'),
    ('智慧成就·不住三界', '须菩提！若菩萨摩诃萨学六',
     '学六度十八空三十七品十力等，智慧成就——若著作法、若住三界，无有是处。'),
    ('试问验相', '是菩萨摩诃萨学助道法',
     '学助道法时应试问：云何观空不证实际？——以问答验其得记与否。'),
    ('不能示不能答·未受记', '若试问时，是菩萨若如是答',
     '答「但应观空不应学助道法」者，不能说阿鞞跋致所学相——诸佛未与授记。'),
    ('受记者善根明了', '多有菩萨求佛道，少有菩萨',
     '多有求佛道者，少有能如是答——得授记行阿鞞跋致慧地者，善根明了、天人不能坏。'),
    # —— 贰 论释一（blocks 23–47）——
    ('涅槃道·行而不证', '三解脱门、三十七品，是声',
     '三解脱门是二乘涅槃道而佛敕菩萨行——深入禅定不见是空法，不见故无所证。'),
    ('深入自相空·不留一念', '色法中乃至微尘，不留遗余',
     '声闻断吾我直趣涅槃；菩萨善学自相空，色法不留微细分、无色法不留一念。'),
    ('执菅草喻·深入无证', '知空亦空、涅槃亦空',
     '深入故能不作证——如执菅草，捉缓则伤手，急捉则无伤；知空亦空，故无所证。'),
    ('壮夫喻配释', '“壮夫”是菩萨',
     '壮夫是菩萨、险道是三界生死、恶贼是魔与烦恼、器仗是方便力——安立不动住毕竟空。'),
    ('善射喻配释', '“弓”是菩萨禅定',
     '弓是禅定、箭是智慧、虚空是三解脱门、地是涅槃——方便力以后箭拄前箭，不令堕涅槃地。'),
    ('行空不证·本愿大悲', '须菩提欢喜白佛言',
     '须菩提叹行空不作证甚希有；佛答：本愿令众生离苦，大悲心所持故虽行空不作证。'),
    ('先生悲心·不堕二边', '行者若直观甚深法，或得声',
     '直观甚深法或得声闻道或堕邪见——以无怜愍不能深入自相空；故先念众生长夜着我。'),
    ('未得记者亦能答', '颇有菩萨未得阿鞞跋致',
     '未得阿鞞跋致亦能如是答——或从师闻、或自思惟；虽未得无生忍，能求诸法相。'),
    # —— 伍 论释二（blocks 81–116）——
    ('得记未记·四种分别', '有二种阿鞞跋致：一者、已',
     '阿鞞跋致分得记未记，得记分现前不现前，不现前又分具足不具足授记因缘。'),
    ('二处退转·梦觉不退', '菩萨于二处退转',
     '着世间乐则转、取二乘则转——坚心深入空与慈悲，梦中亦不贪三界二乘，何况觉时。'),
    ('梦中誓火·鬼神助灭', '作誓，火即灭；觉已，取是',
     '常修慈悲故梦中见地狱火作誓即灭；觉已取相——实火亦可灭，鬼神龙王助灭之。'),
    ('破法业·般若最重', '重罪”者，所谓破法业',
     '烧一家置一家，是破法余殃——法即般若波罗蜜，诸余法利益无及，故破者罪重。'),
    ('魔遣鬼去·自恃己力', '是菩萨自未有力，魔来遣鬼',
     '未得无生忍者闻咒故鬼去便作咒——实是魔遣鬼神，自恃为己力，佛示令觉知。'),
    ('假受莂名字·重于五逆', '魔来与授记：“汝当作佛',
     '不知五众和合边更有名字相——魔说佛号合其本念，遂生憍慢轻蔑余人；着空名字罪过五逆。'),
    ('魔赞远离·真远离在心', '菩萨在远离处，魔来赞叹',
     '魔赞独处深山是真菩萨道——佛所许远离是心离二乘三界；身远心愦闹，佛所不许。'),
    ('深心求道·内因外缘', '有二因缘故得无上道',
     '深心名一心重心；得无上道有内外二因——内是正忆念思惟筹量，外是诸善知识。'),
    ('舍利弗·迦叶奉身待弥勒', '如舍利弗六十劫求佛道',
     '小乘人先世求佛道故利根——舍利弗能为菩萨说大乘，迦叶持身待弥勒作得道因缘。'),
    ('法如佛·不可坏', '如佛无异，佛现在亦以是法',
     '六波罗蜜等法与佛无异——佛现在亦以是法度人，故说六波罗蜜是世尊、不可坏。'),
    ('般若是母·五度是父', '般若波罗蜜“是母”',
     '般若是母、五度是父，和合说故六波罗蜜是父母——三世十方诸佛皆从是法中出生。'),
    ('自利利他·当学般若', '“不随他教”名自知诸法',
     '不随他教者自知诸法实相，乃至化佛来说异法亦不信随——欲得是者当学般若。'),
]
CHAIN_TOTAL = len(CHAIN)

# 论中六处设问皆龙树自问自答，升级为问卡（b30 兼作「观空不证之辩」回合首）
QCARD_ANCHORS = [
    '问曰：“学空”、“入空”有何差别', '问曰：上言“深入禅定',
    '问曰：云何知是菩萨未得道', '问曰：〈阿鞞跋致品〉中',
    '问曰：佛及菩萨、六波罗蜜', '问曰：六波罗蜜摄一切法',
]

ROUND_GROUPS = [
    ('观空不证之辩', [
        ('三解脱门、三十七品，是声',
         '涅槃道，云何行而不取证？',
         '三解脱门是二乘涅槃道而佛敕菩萨行——深入禅定心不可乱，不见空法故无所证。'),
        ('佛虽答，须菩提未达佛意',
         '更问：入空云何不作证？',
         '须菩提未达佛意更问；佛答深入故不作证——如执菅草，捉缓伤手、急捉无伤。'),
        ('问曰：上言“深入禅定',
         '深入与不专心，相违吗？',
         '不专心是初入时防不能自出；深入是入已深、知空亦空——二说不违，答自分明。'),
    ], 32),
]

# 本卷设问皆论主自设，无他宗问难
NANnan = set()

STORIES = []   # 梦中见佛、地狱火誓皆为经文场景，按经声部呈现
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 118, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

DIVJ = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
DIVL = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert DIVJ == [3, 49], f'经标记异常: {DIVJ}'
assert DIVL == [22, 80], f'论标记异常: {DIVL}'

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

CAPTION = {0, 1, 2, 48, 117}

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

s0, s1, s2, s3, s4 = 0, DIVL[0], 48, 59, DIVL[1]
assert s0 == 0 and s1 == 22 and s2 == 48 and s3 == 59 and s4 == 80

SEC_BOUNDS = [(0, 21), (22, 47), (48, 58), (59, 79), (80, 117)]
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert SEC_BOUNDS[-1][1] == 117

SECTIONS = [
    ('壹', '卷首 · 学空不证品【经】', '经文 · 十八段',
     '须菩提问：云何学空、入空乃至八圣道分？佛答：观三界空不令心乱，「我今学时非是证时」。'
     '继以三喻——壮夫扶老弱过险道、有翼鸟飞空不住空、健人以后箭射前箭；'
     '末说试问验相：能答「应学空亦学助道法」者，已入薄地。'),
    ('贰', '论释一 · 释学空不证', zishu(*SEC_BOUNDS[1]) + ' · 论释 · 一回合',
     '学空是因、入空是果；三解脱门本是二乘涅槃道，菩萨深入不见空法故无所证。'
     '「观空不证之辩」三回合：涅槃道云何不取证——须菩提未达佛意更问——'
     '深入与不专心相违吗？末释试问验相与「少有能答」之由。'),
    ('叁', '梦中不证品【经】 · 梦中验相', '经文 · 九段',
     '梦中不贪二乘三界、观诸法如梦如幻；梦中见佛闻法即解中义、见佛神通化人他方；'
     '梦中见兵起失火亲族死亡而不惊怖——觉已思惟三界皆如梦；'
     '梦中见三恶道发愿国中无三恶道，地狱火誓、昼日火誓为验。'),
    ('肆', '梦中不证品【经】 · 微细魔事', '经文 · 二十一段',
     '非人持者至诚誓则远去；未入位者魔遣非人、恃为己力生增上慢；魔说宿世名字、'
     '赞头陀功德、假与授记——着空名字罪重四禁过五逆；魔赞空闲独处为真远离——'
     '佛许的是心离二乘三界；末说善知识与六波罗蜜是诸佛父母。'),
    ('伍', '论释二 · 释梦中不证', zishu(*SEC_BOUNDS[4]) + ' · 论释',
     '何以更说不退相——得记未记四种分别；二处退转而梦觉不退；地狱火誓、破法余殃、'
     '魔遣鬼去、假受莂名字、魔赞远离，皆微细魔事应觉而远。末释善知识：人与法通名，'
     '般若是母、五度是父，三世诸佛从六波罗蜜生——欲不随他教，当学般若。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十六 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">学空不证 — 学时非证时 — 壮夫鸟射三喻 — 梦中不证 — 微细魔事 — 真远离 — 六度父母</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十六：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 76
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十六</b>（学空不证品 · 梦中不证品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十六</b>，释〈学空不证品〉并〈梦中不证品〉开头。核心一问：<b>三解脱门本是二乘涅槃道，菩萨行而不取证，凭什么？</b>佛以「学时非证时」与壮夫、有翼鸟、善射三喻作答；〈梦中不证品〉更以梦中验相与<b>微细魔事</b>（魔假授记、假远离）教菩萨善觉自免。</p>
  </div>
  <div class="icard">
    <h3>怎么读「回合」与「问卡」？</h3>
    <p>论释一有组<b>「观空不证之辩」</b>三回合：须菩提行涅槃道而不取证之问——未达佛意更问——深入与不专心相违之难，层层攻防。论中另六处设问（学空入空之别、何以更说不退相等）升级为问卡，皆龙树自问自答。</p>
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
    <p>① 经一「学时非证时」与三喻（20 分钟）→ ② 观空不证之辩三回合与<b>菅草喻</b>（15 分钟）→ ③ 梦中验相选读（10 分钟）→ ④ <b>微细魔事</b>：假授记、假远离、菩萨旃陀罗（20 分钟）→ ⑤ 善知识与六度父母（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">学时非证时</div><div class="sub">深入故能不作证</div><div class="tap">点击展开</div></div>
    <div class="back">学六度、三十七品、三解脱门、十力诸法时，皆非取证二乘果时——深入故不见空法，不见故无所证；如执菅草，捉缓伤手、急捉无伤；知空亦空、涅槃亦空，故无所证。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">本愿大悲，行空不堕</div><div class="sub">壮夫 · 有翼鸟 · 善射三喻</div><div class="tap">点击展开</div></div>
    <div class="back">不舍一切众生的本愿与大悲心所持，故虽行空不中道堕落——壮夫扶老弱过险道，有翼鸟飞空不住空，善射者以后箭拄前箭：善根未具足则不证实际，成就则证。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">微细魔事，当觉当远</div><div class="sub">假授记 · 假远离 · 菩萨旃陀罗</div><div class="tap">点击展开</div></div>
    <div class="back">魔说宿世名字、赞头陀功德、假与授记，令生增上慢轻蔑余人——着空名字罪重四禁过五逆。魔赞空闲独处，佛许的远离是心离二乘三界；身远心愦闹者，名菩萨旃陀罗，不应亲近。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="深入禅定故心不可乱，深入自相空故不见是空法——色法不留微细分、无色法不留一念，直入毕竟空，不见空法可以为证；且知空亦空、涅槃亦空，故无所证。如执菅草，捉缓伤手、急捉无伤。"><b>问一</b>菩萨入空而不作证，凭什么可能？</div>
  <div class="qz" data-a="不违：不专心是初入空时防「心柔软不能自出」；深入是入已深、知空亦空不令心在余事——一约初入，一约入后，二说不违。"><b>问二</b>「深入禅定不令心乱」与「不专心系在缘中」相违吗？</div>
  <div class="qz" data-a="着空名字、自谓受记而生增上慢，轻蔑余人——罪重于比丘四重禁、过于五逆；魔赞的空闲独处是假远离，心在愦闹；佛所许真远离是心离声闻辟支佛心，昼夜修行。"><b>问三</b>「着空名字菩萨」之罪为什么重于四禁、过于五逆？真远离是什么？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十七</b>　〈梦中不证品〉之余并〈愿乐品〉。梦中验相之外更广说不退之行，菩萨以愿乐心供养诸佛、殖众德本——「愿乐」将把般若的深行引向成佛的资粮。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd76-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/76.md 双语对勘版与 split/76.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十六</div>',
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
SEC_SHORT = ['壹 学空不证品·经', '贰 论释·释学空不证', '叁 梦中不证·经上', '肆 梦中不证·经下',
             '伍 论释·释梦中不证']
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
assert not (set(range(118)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(118)), '有段落未落盘'
assert covered == set(range(118)), f'段落覆盖异常: 缺 {sorted(set(range(118)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}({len(ROUND_GROUPS)}组), '
      f'qcards={len(QCARD)}, chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
