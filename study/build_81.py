#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十一 · 六度品之余 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/81.md')
NOTES = os.path.join(ROOT, 'split/81.notes.md')
OUT = os.path.join(ROOT, 'study/81.html')

sys.argv = ['build_81.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十重推进 ----------------
# 结构特例：经文四组问答（住羼提／毗梨耶／禅／般若各取五度）+ 论随经释疑；
# 论中九处设问皆龙树自问自答的决疑，无嵌套攻防 → 全部升级问卡、不立回合组
# （build_71 / build_77 先例）。经组起始块为「须菩提白佛言」合写问答，四组段首
# 同构，链锚用加长锚点区分（先例：4 字锚「时舍利弗」）。
CHAIN = [
    # —— 贰 经一 · 住羼提波罗蜜取五度【经】——
    ('住羼提取五度·经', '须菩提白佛言：“世尊！云何菩萨摩诃萨',
     '忍中行施：受骂支解仍布施一切众生；回向时二心不生——谁回向？回向何处？取尸罗则三种心不生。'),
    # —— 叁 经二 · 住毗梨耶波罗蜜取五度——
    ('住毗梨耶取五度·经', '须菩提白佛言：“世尊！云何菩萨摩诃萨住毗梨耶',
     '身心精进过百千万亿世界，教一人持五戒亦欢喜；自离邪见亦赞不邪见者，功德回向菩提不向二乘。'),
    # —— 肆 经三 · 住禅波罗蜜取五度——
    ('住禅取五度·经', '须菩提白佛言：“世尊！云何菩萨摩诃萨住禅',
     '离欲入四禅八定，心不乱行法施财施；观五众如聚沫芭蕉——割我者谁？截我者谁？'),
    # —— 伍 经四 · 住般若波罗蜜取五度——
    ('住般若取五度·经', '须菩提白佛言：“世尊！云何菩萨摩诃萨住般若',
     '十四空中不得施者受者财物；随顺法忍心不动；八背舍九次第定入师子奋迅、超越三昧——般若取禅最详。'),
    # —— 陆 论一 · 次第所宜故名为主——
    ('在家出家·次第所宜', '菩萨有二种：在家、出家',
     '在家菩萨福德大富，宜先行布施；出家无财，次第宜持戒忍辱禅定——次第所宜，故名为主。'),
    ('忍中行施·不惜不瞋', '菩萨以羼提波罗蜜为主',
     '檀最在初、所重惜无过于身——以身施人不惜不瞋，即具足忍辱、摄取檀波罗蜜。'),
    ('忍与戒·各有其相', '复次，“忍”名自摄其心',
     '戒名不夺他命、忍名不自惜命；忍是心数法、戒是色法——身口清净名戒，意清净名忍。'),
    ('三种心·回向清净', '离三种心，回向阿耨多罗三藐三菩提',
     '无人、无法、无回向处——无有我心、颠倒心，是回向的三轮清净。'),
    ('众生忍→法忍', '“取般若波罗蜜”者，菩萨住众生忍',
     '住众生忍得大福德，心柔软故得法忍；具足二忍不见忍法、忍者、忍处三事——本愿故不证实际。'),
    # —— 柒 论二 · 住毗梨耶取五（论）——
    ('精进更无异体', '“住毗梨耶波罗蜜取檀波罗蜜”者',
     '勤行五度不休不息，精进更无异体——一切处虽有精进，多处受名。'),
    ('一人相即一切人相', '“取羼提波罗蜜”者，菩萨从初发心',
     '过百千国土不得一人入三乘，心亦不悔不没——一人相即是一切人相，诸法相不二故。'),
    ('禅定谁从精进生', '“取禅波罗蜜”者。有人自然得禅定',
     '自然得、因施得、因戒得皆不从精进；日夜经行坐禅与心斗、摄驰散如与贼斗——此从精进生；福德自至与精进而得。'),
    # —— 捌 论三 · 住禅取五（论）——
    ('密室然灯·禅生智慧', '“住禅波罗蜜为主，取五波罗蜜”者',
     '禅中心调柔不动，观诸法实相——譬如密室然灯，光照明了；从禅起而四度增益。'),
    # —— 玖 论四 · 随经决疑——
    ('十四空熏心', '复次，菩萨以十四空熏心故',
     '一切法空法无不尽，故不说后四空；深着有无邪见者，方以余四空对治。'),
    ('柔顺忍与无生忍', '答曰：此中说破五众和合假名众生',
     '柔顺忍破五众和合假名众生、未深破法执；众生忍法忍相成不相妨，但以深浅为别。'),
    ('超越三昧·大小乘法异', '答曰：大小乘法异',
     '不超二是小乘法中说；菩萨福德智慧深故能随意超越——人力超踯不过丈数，天力超之无远难。'),
    # —— 拾 论五 · 般若生五度，一心中具足——
    ('平等施·不二法门', '若得财物布施二种众生',
     '施佛施众生其心平等——不贵诸佛、不贱众生；断一异妄想入不二法门布施。'),
    ('特牛之悟·智慧生禅定', '佛言：虽离智慧无禅定',
     '多用智慧力得禅定——辟支佛见二特牛淫欲斗死而悟舍五欲；五欲乐与禅乐相去悬远。'),
    ('三种律仪·戒为住处', '菩萨尽受诸戒，善心起正语、正业',
     '戒律仪、禅定律仪、无漏律仪——住是戒中施一切众生无畏；戒是菩萨道安立住处。'),
    ('一心中一时具足六度', '菩萨行般若波罗蜜，能观三种布施相',
     '动精进观如幻如梦，不动精进不离般若——菩萨利智慧故，一心中一时能具足六波罗蜜。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 问卡：论主自问自答九处（不立回合组，build_71 / build_77 先例） ----------------
QCARD_ANCHORS = [
    '问曰：何以但一波罗蜜为主',
    '问曰：住忍辱时不为恶即是戒',
    '问曰：禅、智波罗蜜亦是心清净法',
    '问曰：一切布施皆以精进',
    '问曰：佛虽广说，其中犹有不解者',
    '问曰：若尔者，但应说十四',
    '问曰：何以故说“菩萨如诸佛',
    '问曰：此即是无生忍',
    '问曰：超越三昧，不得超二',
]
ROUND_GROUPS = []

# 问难（真疑难）：住戒摄忍之难 / 十四十八自相违 / 无生忍名之难 / 大小乘相违之难
NANnan = {
    '问曰：住忍辱时不为恶即是戒',
    '问曰：若尔者，但应说十四',
    '问曰：此即是无生忍',
    '问曰：超越三昧，不得超二',
}

# 本卷无本生叙事（《佛说辟支佛经》二特牛之喻为论内引经，按论声部呈现）
STORIES = []
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 87, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL
DIVJ = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
DIVL = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert DIVJ == [1], f'经标记异常: {DIVJ}'
assert DIVL == [25], f'论标记异常: {DIVL}'
QCARD = {idx(a) for a in QCARD_ANCHORS}
assert len(QCARD) == len(QCARD_ANCHORS), '问卡锚点重复'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块'
assert not (set(CHAIN_MAP) & set(DIVJ + DIVL)), '链锚不得落在分隔条块'

CAPTION = {0, 86}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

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
    jing_mode = False
    jing_first = False
    for i in range(s, e + 1):
        b = BLOCKS[i]
        o0 = b['orig'].lstrip('◎')
        covered.add(i)
        if o0.startswith('【经】'):
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; RENDER_LOG.append((i, 'divider')); continue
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
            # 经块也挂链轨；仅 ≤60 字且不在链上的经块用经文卡
            if jing_first and len(b['orig'].rstrip('◎')) <= 60 and no is None:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            jing_first = False
            continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note)); RENDER_LOG.append((i, 'seg'))

H = []
RENDER_LOG = []

# ---------------- 章节结构 ----------------
def zishu(s, e):
    n = sum(len(BLOCKS[i]['orig']) for i in range(s, e + 1))
    return f'约{n // 1000}千字' if n >= 1000 else f'约{n}字'

SEC_BOUNDS = [(0, 0), (1, 6), (7, 11), (12, 16), (17, 24),
              (25, 41), (42, 49), (50, 52), (53, 64), (65, 86)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 86
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert idx('须菩提白佛言：“世尊！云何菩萨摩诃萨住禅') == 12
assert idx('问曰：超越三昧，不得超二') == 62

SECTIONS = [
    ('壹', '卷首 · 释六度品第六十八之余', '题与译者',
     '本卷续释〈六度品〉。经文四组问答：住羼提、毗梨耶、禅、般若为主时如何摄取其余五度；'
     '论释则答「何以但一波罗蜜为主」，卷末归结于「一心中一时能具足六波罗蜜」。'),
    ('贰', '经一 · 住羼提波罗蜜取五度【经】', '经文 · 五问五答',
     '忍中行施：众生瞋骂支解仍尽与之；回向时「谁回向、回向何处」二心不生。取尸罗则不夺他命'
     '乃至不邪见、三种心不生；取精进则过百千万亿世界教一人持五戒；取禅则诸禅回向而禅支不可得；'
     '取般若则观寂灭相而不作证——不取不舍故。'),
    ('叁', '经二 · 住毗梨耶波罗蜜取五度', '经文 · 五问五答',
     '身心精进不懈不息，「我必应当得阿耨多罗三藐三菩提」；为一人行十善亦精进不懈。'
     '取尸罗自不杀生亦赞不杀者；取羼提则「割我者谁」正忆念实相；取禅则四禅无量心不受果报、'
     '生利益众生处；取般若则不见诸度法相、于一切法无所著。'),
    ('肆', '经三 · 住禅波罗蜜取五度', '经文 · 五问五答',
     '禅中心不乱行法施财施；不生淫欲瞋痴但行一切智相应心；观色如聚沫、受如泡、想如野马、'
     '行如芭蕉、识如幻——谁骂者？谁受骂者？取精进则依五神通从一佛土至一佛土；'
     '取般若则不得色受想行识、有为无为俱不可得。'),
    ('伍', '经四 · 住般若波罗蜜取五度', '经文 · 五问五答',
     '十四空中观布施空——施者、受者、财物空；不生声闻辟支佛心；随顺法忍心不动摇。'
     '取禅最详：除佛三昧入余一切三昧，逆顺出入八背舍、九次第定，依师子奋迅入超越三昧——'
     '散心与灭尽定互入，得诸法等相。'),
    ('陆', '论一 · 次第所宜故名为主', zishu(*SEC_BOUNDS[5]) + ' · 五节点 · 三问卡',
     '答本卷总问：行因缘次第应尔——在家宜施、出家宜戒忍禅。忍中行施：所重惜无过于身，'
     '不惜不瞋即具足忍摄取檀。辨忍与戒：戒名不夺他命、忍名不自惜命，身口清净名戒、意清净名忍。'
     '回向离三种心；取般若则众生忍入、法忍成，二忍具足不见三事。'),
    ('柒', '论二 · 住毗梨耶取五', zishu(*SEC_BOUNDS[6]) + ' · 三节点 · 一问卡',
     '精进更无异体，即于诸度中勤行不休。过百千国土不得一人入三乘心亦不悔——'
     '一人相即是一切人相。禅定谁从精进生？自然得、因施得皆不名；日夜与心斗、'
     '摄驰散如与贼斗者方名精进生——福德自至与精进而得。'),
    ('捌', '论三 · 住禅取五', zishu(*SEC_BOUNDS[7]) + ' · 一节点',
     '禅中心调柔不动能观实相——譬如密室然灯，光照明了；不恼众生加怜愍是甚深清净戒忍，'
     '神通变化财物具足布施。'),
    ('玖', '论四 · 随经决疑', zishu(*SEC_BOUNDS[8]) + ' · 三节点 · 五问卡',
     '五疑难一一决答：十八空何以不说四空（一切法空法无不尽）；「如诸佛无贪着心」何义'
     '（般若力制结使与断无异）；无生忍何以言柔顺忍（未深破法执、众生忍法忍深浅为别）；'
     '超越三昧不得超二（小乘法中说，菩萨能随意超越）。'),
    ('拾', '论五 · 般若生五度，一心中具足', zishu(*SEC_BOUNDS[9]) + ' · 四节点',
     '般若所生五度重重互摄：平等施入不二法门；特牛之悟明智慧生禅定；三种律仪戒为住处；'
     '灭三业如梦中求渡，觉已梦心即息。末归本卷结穴——菩萨利智慧故，'
     '一心中一时能具足六波罗蜜。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第八十一 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">六度品之余 — 四度各取五 — 次第所宜 — 精进多处受名 — 超越三昧 — 一心中具足六度</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十一：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n'
                    '.sw-jing{background:var(--bronze)}\n</style>', 1)

HERE = 81
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十一</b>（六度品之余 · 一度摄五）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>《大智度论》卷八十一续释〈六度品〉。经文按<b>住羼提（忍辱）、毗梨耶（精进）、禅、般若</b>四度各作五问五答：住一度时如何摄取其余五度——每答多收束于「持是功德与众生共之，回向阿耨多罗三藐三菩提，不向二乘」。论释答「何以但一波罗蜜为主」：<b>次第所宜，故名为主</b>；末归「<b>一心中一时能具足六波罗蜜</b>」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是<b>经文</b>（佛与须菩提的对话现场，四组五问五答格式工整）；朱色「论释」后是<b>龙树的义疏</b>，逐段配平经文并决疑——本卷九处设问皆为龙树自问自答，已升级为问卡。<span class="fu-demo">复次</span>表示再补充一条理由，左侧<b>节点轨</b>标出全卷二十重推进。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-jing"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经文四组各扫一遍格式（15 分钟）→ ② 论一：次第所宜、忍与戒之别（20 分钟）→ ③ 论二：禅定谁从精进生、福德自至与精进而得（15 分钟）→ ④ 论四四疑难：十四空、柔顺忍、超越三昧（20 分钟）→ ⑤ 卷末「一心中一时具足六度」（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">一度为主非定法</div><div class="sub">次第所宜，故名为主</div><div class="tap">点击展开</div></div>
    <div class="back">在家菩萨福德大富，宜先行布施；出家无财，次第宜持戒、忍辱、禅定。一度为主是随行因缘次第而说，非谓余度不修——「次第所宜故名为主」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">忍与戒各有其相</div><div class="sub">戒摄身口 · 忍摄其心</div><div class="tap">点击展开</div></div>
    <div class="back">戒名不夺他命，忍名不自惜命；持戒是色法（心生口说受持），忍辱是心数法（但心生）。身口清净名戒，意清净名忍——虽和合而各各有相，故于忍中别说戒相。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">一心中一时具足六度</div><div class="sub">般若导五度 · 不二法门</div><div class="tap">点击展开</div></div>
    <div class="back">布施时如法舍财是檀，住十善道不向二乘是尸罗，烦恼魔来不动是羼提，身心勤行是精进，摄心无疑无悔是禅，与者受者财物不可得是般若——利智慧故，一念中六度齐现。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="此中说相，不说次第相生。虽和合而各各有相：戒名不夺他命，忍名不自惜命；忍辱是心数法，持戒是色法——身口清净名持戒，意清净名忍辱。若论次第，应先戒后忍。"><b>问一</b>「住忍取戒」与「住戒摄忍」如何区分？</div>
  <div class="qz" data-a="不超二是小乘法中所说；菩萨无量福德智慧、深入禅定力故能随意超越——如人力超踯不过丈数，以天力超之则无广远之难。《阿毗昙》皆为凡夫声闻人说，菩萨不然。"><b>问二</b>超越三昧「不得超二」的疑难如何会通？</div>
  <div class="qz" data-a="柔顺忍破五众和合假名众生，未深破法执、犹有着法爱；无生法忍深入法空。众生忍于众生不可得处立，法忍于法不可得处立——二忍相成不相妨，但以深浅为别。"><b>问三</b>柔顺忍与无生法忍深浅何在？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十二</b>　〈大方便品〉第六十九。般若与方便力如何统摄五度：九喻明「般若导五度」，辨「自性空」与「行六度得佛果」如何相容，「不取不舍、不念不住」的般若行相——大方便之名将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd81-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/81.md 双语对勘版与 split/81.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十一</div>',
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
SEC_SHORT = ['壹 卷首', '贰 经一·住羼提取五', '叁 经二·住毗梨耶取五', '肆 经三·住禅取五',
             '伍 经四·住般若取五', '陆 论一·次第所宜', '柒 论二·住毗梨耶取五',
             '捌 论三·住禅取五', '玖 论四·随经决疑', '拾 论五·一心中具足']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(86)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(87)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(87)), '有段落未落盘'
assert covered == set(range(87)), f'段落覆盖异常: 缺 {sorted(set(range(87)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)

# DivChecker：容器配平（权威检查）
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
dc = DivChecker(); dc.feed(out_html)
assert dc.depth == 0 and dc.extra == 0, f'div 配平异常: 未闭合{dc.depth} 多余{dc.extra}'

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds=0, qcards={len(QCARD)}, '
      f'chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
