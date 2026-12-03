#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十 · 无尽方便品 / 六度相摄品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/80.md')
NOTES = os.path.join(ROOT, 'split/80.notes.md')
OUT = os.path.join(ROOT, 'study/80.html')

sys.argv = ['build_80.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十四重推进 ----------------
# 结构特例：经论交替两品（无尽方便品 / 六度相摄品）；论中六处设问皆龙树
# 自问自答，无嵌套攻防 → 全部升级问卡、不立回合组（build_71 / build_77 先例）。
CHAIN = [
    # —— 贰 经一 · 无尽方便品【经】——
    ('须菩提问·般若不可尽', '尔时，须菩提作是念',
     '须菩提初闻毕竟空、中闻嘱累、后还闻空——三闻故问：般若不可尽吗？佛答：虚空不可尽故。'),
    ('云何应生般若', '“世尊！云何应生般若波罗蜜',
     '佛答两重：色、六度乃至一切种智不可尽故般若应生；无明乃至老死空不可尽故般若应生。'),
    ('十二因缘·独菩萨法', '“须菩提！是十二因缘',
     '十二因缘是独菩萨法，能除诸边颠倒；坐道场时应如是观，当得一切种智。'),
    ('转还病根·方便力', '“须菩提！若求菩萨道而转还',
     '退转者皆离般若念、不得方便力；不退者皆得方便力——全卷病根判在此处。'),
    ('无所得·魔愁毒', '“若菩萨行无所得',
     '行无所得般若，三千大千魔皆愁毒如箭入心，各于其坐不能自安；世间天人不复得便。'),
    ('回向萨婆若·具足六度', '须菩提白佛言：“世尊！菩萨摩诃萨',
     '问答合写：行般若时云何具足六度？——所有布施乃至智慧皆回向萨婆若，「念萨婆若」是信力，「如萨婆若回向」是智力。'),
    # —— 叁 论一 · 虚空不可尽，般若应生——
    ('三闻致问·菩提少说', '释曰：须菩提从佛闻般若波罗蜜',
     '佛说菩提少许分，但为破众生颠倒，不具足说——无能受者故；故须菩提但问「不尽」之义。'),
    ('色真相即般若相', '佛答：“色无尽故',
     '生不可得故色不可得，色如幻如梦但诳人眼；无生故无尽——色真相即是般若波罗蜜相。'),
    ('离二边·假名中道', '复次，“应生般若”者',
     '但观毕竟空多堕断灭边，观有多堕常边；离二边说十二因缘空——法无定性，假名中道。'),
    ('痴实相即是智慧', '触念不在眼中，不在色中',
     '触念定相不可得；痴实相即是智慧，取着智慧相即是痴——痴实相毕竟清净，如虚空无生无灭。'),
    # —— 肆 论二 · 三种观与退转病根——
    ('三种观十二因缘', '初“十二因缘”，但是凡夫人故',
     '凡夫肉眼所见、二乘与未得无生忍者所观、得无生忍乃至坐道场菩萨所观——三重深浅判然。'),
    ('深观过二乘·不退', '又复观如是因缘法，过于二乘',
     '深观因缘过于二乘得一切种智；佛道退者皆不得此观——深入毕竟空，不见二乘地，不见故不住。'),
    ('无所得般若·无所障碍', '复次，菩萨如是观一切法属因缘生',
     '安住毕竟空十二因缘中，不见般若、不见能行——无所得般若即无所障碍般若。'),
    ('魔网不及·捕鱼喻', '尔时，诸魔极大愁毒',
     '菩萨不入六十二邪见魔网；魔如捕鱼人望深水而愁——钩网所不及，如新丧父母。'),
    ('信力念之·智力如之', '须菩提问：“世尊！菩萨云何能行',
     '两种人不能具足檀度：软根取相回向、利根戏论空法；信慧等学，方能回向萨婆若。'),
    # —— 伍 经二 · 六度相摄品【经】——
    ('檀摄五度·经', '须菩提白佛言：“世尊！云何菩萨',
     '住檀取五：回向萨婆若住慈身口意即取尸罗；受者嗔骂能忍即取羼提；增益布施即取精进；不趣二乘一心念萨婆若即取禅；知施空如幻即取般若。'),
    ('尸罗摄五度·经', '须菩提白佛言：“世尊！云何菩萨摩诃萨住尸罗',
     '住尸罗取五：身口意布施福德回向菩提；节节支解不生一念瞋；身心精进拔众生着甘露地；四禅度生不取二乘；但见诸法如相。'),
    # —— 陆 论三 · 檀波罗蜜摄五——
    ('释相摄所以', '释曰：上品末说',
     '上品答「具足」，此品答「摄」——以方便力故；善法相续相成；一度为主，余度有分。'),
    ('檀摄五度·论', '有菩萨摩诃萨深行檀波罗蜜',
     '深行檀时施中得慈心，慈起身口业即取尸罗；受者嗔骂——意业为本，自责薄福；末以毕竟空不见有益无益总收。'),
    # —— 柒 论四 · 尸罗波罗蜜摄五——
    ('尸罗为主·二种持戒', '菩萨以尸罗波罗蜜为主',
     '欲界持戒为上（引《阿毗昙》出法）；菩萨二种破戒：十不善道与趣二乘地——与此相违即二种持戒。'),
    ('割截身体·内着最深', '“取羼提波罗蜜”者，菩萨住尸罗',
     '节节支解乃至一念不瞋——忍辱但说割截者，内着最深、举大摄小；不瞋者由无量劫修慈与常修毕竟空。'),
    ('宝洲喻·二精进', '菩萨作是念：“我今舍世乐入道',
     '持戒是余功德住处——如入宝洲但得水精珠则所得薄；身精进如法致财，心精进拒恶心不入。'),
    ('禅定折伏·咒术制蛇', '“取禅波罗蜜”者，菩萨住尸罗',
     '未得无生忍，烦恼风吹愿树——求禅定乐除五欲，如咒术制毒蛇毒不得螫；心澄静故生实智。'),
    ('真无为·不取二乘证', '见无生法故，能离有生法',
     '有为相尚不可得何况无为；无为二种：涅槃寂灭是真，庙堂上无马是相待无——以方便力本愿悲心不取二乘证。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 问卡：论主自问自答六处（不立回合组，build_71 / build_77 先例） ----------------
QCARD_ANCHORS = [
    '问曰：若无无明，亦无诸行等',
    '问曰：六波罗蜜各各异相',
    '问曰：忍辱名一切侵夺能忍',
    '问曰：“乃至不生一念瞋心”者',
    '问曰：有为法是有相',
    '问曰：汝先言“离有则无无”',
]
ROUND_GROUPS = []

# 问难（真疑难）：无明既空云何说因缘 / 不瞋者是化身还是肉身 / 前后自违之难
NANnan = {
    '问曰：若无无明，亦无诸行等',
    '问曰：“乃至不生一念瞋心”者',
    '问曰：汝先言“离有则无无”',
}

# 本卷无本生叙事（《城譬喻经》引文是论内引经，按论声部呈现）
STORIES = []
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 101, f'段落数异常: {len(BLOCKS)}'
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
assert DIVJ == [3, 52], f'经标记异常: {DIVJ}'
assert DIVL == [18, 63], f'论标记异常: {DIVL}'
QCARD = {idx(a) for a in QCARD_ANCHORS}
assert len(QCARD) == len(QCARD_ANCHORS), '问卡锚点重复'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块'
assert not (set(CHAIN_MAP) & set(DIVJ + DIVL)), '链锚不得落在分隔条块'

CAPTION = {0, 1, 2, 51, 100}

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

SEC_BOUNDS = [(0, 2), (3, 17), (18, 29), (30, 50), (51, 62), (63, 74), (75, 100)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 100
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert idx('尔时，须菩提作是念') == 4 and idx('释曰：上品末说') == 64

SECTIONS = [
    ('壹', '卷首 · 释无尽方便品第六十七', '题与译者',
     '本卷上承〈六度品〉之余，收两品：〈无尽方便品〉与〈六度相摄品〉。前半以「虚空不可尽」'
     '立般若「不可尽」之义，判退转的病根；后半明「一波罗蜜能摄五波罗蜜」，枢机全在回向萨婆若。'),
    ('贰', '经一 · 虚空不可尽，般若应生【经】', '经文 · 十五段',
     '须菩提三闻般若（初毕竟空、中嘱累、后还闻空），问「般若不可尽」——佛答：虚空不可尽故。'
     '云何应生？色、六度乃至一切种智不可尽故应生；十二因缘是独菩萨法，能除诸边颠倒；'
     '退转者皆离般若念、不得方便力。末说行无所得般若则魔愁毒如箭入心，一切功德回向萨婆若即具足六度。'),
    ('叁', '论一 · 色真相即般若相', zishu(*SEC_BOUNDS[2]) + ' · 四节点',
     '龙树先释三闻致问：佛说菩提但为破颠倒，不具足说。再答「应生」：生不可得故色不可得，'
     '色真相即般若相；但观毕竟空堕断灭边、观有堕常边——离二边说十二因缘空，假名中道；'
     '痴实相即是智慧，取着智慧相即是痴。'),
    ('肆', '论二 · 三种观与退转病根', zishu(*SEC_BOUNDS[3]) + ' · 五节点 · 一问难',
     '判三种观十二因缘：凡夫肉眼所见、二乘与未得无生忍者所观、得无生忍乃至坐道场菩萨所观。'
     '深观者过二乘、得一切种智；佛道退者皆不得此观。深入毕竟空则魔网不及——捕鱼人望深水而愁。'
     '末答云何具足六度：软根取相、利根戏论空皆不能具足，信慧等学方能回向萨婆若。'),
    ('伍', '经二 · 六度相摄品【经】', '经文 · 十段',
     '须菩提两轮十问：住檀波罗蜜如何取余五度？住尸罗波罗蜜如何取余五度？佛一一答：'
     '施时回向萨婆若住慈身口意即取尸罗；节节支解不生一念瞋即取羼提；身心精进即取毗梨耶；'
     '不趣二乘即取禅；知施空如幻、但见诸法如相即取般若。'),
    ('陆', '论三 · 檀波罗蜜摄五', zishu(*SEC_BOUNDS[5]) + ' · 二节点 · 一问卡',
     '释相摄所以：以方便力故，善法因缘相续相成，一度为主、余度有分。深行檀时施中得慈心，'
     '慈起身口业即取尸罗；受者嗔骂——瞋分上中下而意业为本，自责薄福不应瞋；'
     '布施物入毕竟空，不见有益无益，五度一时摄取。'),
    ('柒', '论四 · 尸罗波罗蜜摄五', zishu(*SEC_BOUNDS[6]) + ' · 五节点 · 五问卡',
     '欲界持戒为上；菩萨二种破戒：十不善道与趣二乘地。忍辱但说割截——内着最深、举大摄小；'
     '不瞋者是化身还是父母生身？由无量劫修慈与常修毕竟空。持戒是余功德住处——宝洲但取水精珠'
     '则所得薄；禅定折伏烦恼如咒术制毒蛇；末辨真无为与相待「无」，以方便力本愿悲心不取二乘证。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第八十 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">无尽方便品 — 虚空不可尽 — 三种观十二因缘 — 无所得般若 — 六度相摄品 — 一度摄五</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n'
                    '.sw-jing{background:var(--bronze)}\n</style>', 1)

HERE = 80
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十</b>（无尽方便 · 六度相摄）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>《大智度论》卷八十释〈无尽方便品〉与〈六度相摄品〉。核心两问：<b>般若何以「不可尽」</b>——虚空无所有故不可尽，色乃至一切种智的真相即般若相；<b>退转的病根在哪里</b>——皆因离般若念、不得方便力。后半转向<b>六度相摄</b>：行一波罗蜜何以能摄五度？枢机全在回向萨婆若。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>（佛与须菩提的对话现场）；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进——本卷六处设问皆为龙树自问自答，已升级为问卡。<span class="fu-demo">复次</span>表示再补充一条理由，左侧<b>节点轨</b>标出全卷二十四重推进。</p>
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
    <p>① 经一通读：虚空不可尽、退转病根（15 分钟）→ ② 论一：色真相即般若相、痴实相即是智慧（15 分钟）→ ③ 三种观十二因缘与退转（20 分钟）→ ④ 经二「住檀取五 / 住尸罗取五」（10 分钟）→ ⑤ 论二两段：割截身体之难、真无为与相待无（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">虚空不可尽，般若亦然</div><div class="sub">色真相即般若相</div><div class="tap">点击展开</div></div>
    <div class="back">虚空无所有、无边际，故不可穷尽；般若亦如是。色生不可得故色不可得，无生故无尽——色的真如实相就是般若波罗蜜相，故「色不可尽，般若亦不可尽」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">退转的病根</div><div class="sub">离般若念 · 不得方便力</div><div class="tap">点击展开</div></div>
    <div class="back">求菩萨道而转还者，皆离般若波罗蜜念、皆不得方便力；不转还者皆得方便力。深入毕竟空则不见声闻辟支佛地——不见故不住，魔的六十二邪见网也加不上身。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">一度摄五度</div><div class="sub">枢机在回向萨婆若</div><div class="tap">点击展开</div></div>
    <div class="back">以方便力故，善法相续相成，一度为主、余度有分：施中得慈心即取尸罗，受骂能忍即取羼提，不趣二乘即取禅，知施空如幻即取般若——「念萨婆若」是信力，「如萨婆若回向」是智力。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="虚空无所有、无边际故不可尽；色乃至一切种智的真相即般若相——生不可得故无生，无生故无尽。若法有生必有尽，色如幻如梦但诳人眼，真相即是毕竟空。"><b>问一</b>为什么以「虚空不可尽」喻般若不可尽？</div>
  <div class="qz" data-a="但观毕竟空多堕断灭边，观有多堕常边；法从因缘和合生故无定性，无定性即毕竟空寂灭相——离二边故，假名为中道。"><b>问二</b>论中如何以十二因缘离「断常二边」？</div>
  <div class="qz" data-a="菩萨有二种破戒：造十不善道；退心趣向声闻、辟支佛地。与此相违即是二种持戒——所以持戒回向萨婆若、不取二乘证，才是具足的尸罗波罗蜜。"><b>问三</b>「二种破戒」指什么？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十一</b>　〈六度品〉之余。经文续说住羼提、毗梨耶、禅、般若为主时如何取余五度；论释辨忍与戒之别、精进「多处受名」、八背舍九次第定入超越三昧，末归「一心中一时能具足六波罗蜜」。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd80-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/80.md 双语对勘版与 split/80.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十</div>',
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
SEC_SHORT = ['壹 卷首', '贰 经一·虚空不可尽', '叁 论一·色真相即般若相', '肆 论二·三种观与退转',
             '伍 经二·六度相摄', '陆 论三·檀摄五度', '柒 论四·尸罗摄五度']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(100)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(101)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(101)), '有段落未落盘'
assert covered == set(range(101)), f'段落覆盖异常: 缺 {sorted(set(range(101)) - covered)}'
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
