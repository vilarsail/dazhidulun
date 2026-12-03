#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十六 · 遍学品 + 次第学品(起) · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / lemma-card / v-jing，SEC_JING 跨节持久（build_85 先例）。
特例：block 104「大智度论释次第学品第七十五◎【经】」——换题与经标记粘连一段，
按 build_85 品题 caption 先例拆为 品题 caption + d-jing divider 渲染。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/86.md')
NOTES = os.path.join(ROOT, 'split/86.notes.md')
OUT = os.path.join(ROOT, 'study/86.html')

sys.argv = ['build_86.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷十八重推进 ----------------
# (标签, 锚点, 期望块号, 领读)
CHAIN = [
    ('大智成就·不受果报', '尔时，须菩提白佛言', 2,
     '须菩提叹：行深般若不受果报；佛印可——菩萨于诸法性中不动。'),
    ('于无所有性不动', '“世尊！何等诸法性中不动', 3,
     '色乃至大慈悲，一一性中不动；诸法性即无所有，无所有不能得所有。'),
    ('四句皆不得', '须菩提言：“世尊！所有法', 4,
     '所有得所有、所有得无所有、无所有得所有、无所有得无所有——四句皆「不」；远离戏论，是名得道。'),
    ('何等是菩萨戏论', '何等是菩萨摩诃萨戏论', 6,
     '观色常无常、苦乐、我无我、寂灭不寂灭皆是戏论；性不戏论性——应行无戏论般若。'),
    ('以何道入菩萨位', '若诸法无有性，菩萨行何等道', 10,
     '不以三乘道；遍学诸道得入菩萨位——如八人先学诸道，未得果而先生果道。'),
    ('遍学难问', '若菩萨摩诃萨遍学诸道入菩萨位者', 11,
     '须菩提难：生八道应作八人，作八人后再入菩萨位无有是处——云何知遍学？'),
    ('八地直过·智断皆忍', '如是！如是！若菩萨摩诃萨作八人', 13,
     '初发意行六度即以智观过八地；八人乃至辟支佛若智若断，皆是菩萨无生法忍。'),
    ('道种智·梵音说法', '何等是菩萨道种智', 14,
     '正知诸法相貌，为众生演说；解一切音声，遍满三千大千世界如响相。'),
    ('助道法空·无取无舍', '须菩提白佛言：“世尊！若四念处', 19,
     '助道法不合不散、一相无相，云何能取菩提？——为不知自相空者，以世俗法故说。'),
    ('何等是圣法', '何以故说名圣法', 24,
     '般若异名圣法：于欲瞋痴乃至一切种智不合不散——无色无形无对，一相无相。'),
    ('不学相·无相亦不学', '菩萨摩诃萨不学色相耶', 26,
     '不学色相乃至有为无为相；诸法实无相故不学相，取相故亦不学无相。'),
    ('修诸法坏', '云何修无相是修般若波罗蜜', 30,
     '云何修无相？——修诸法坏；诸法坏故，无相相亦坏。'),
    ('二相是有法', '何等是有法？何等是无法', 34,
     '二者是有法，不二者是无法；一切相皆是二，适有法便有生死。'),
    ('释曰·四句与无戏论', '释曰：佛说菩萨行六波罗蜜', 37,
     '释经文：诸法性即毕竟空、如法性实际；四句有失，离四句戏论即是道。'),
    ('无生法忍', '菩萨先住柔顺忍', 60,
     '先住柔顺忍，离有无诸见、灭诸戏论；无生忍三义——不生恶心、心心数不生、过二乘智。'),
    ('无法相·当得顺忍不', '若有法相者，尚不得顺忍', 105,
     '次第学品开卷之问：无法相当得顺忍不？——无有法相、非法相，即是菩萨顺忍。'),
    ('有法是道·无法是果', '无有法相、非法相，即是菩萨顺忍', 108,
     '有法是菩萨道，无法是菩萨果——行有为八圣道，断烦恼得无为果。'),
    ('佛自证·无所有性', '佛云何知一切法无所有性故得成佛', 109,
     '佛引本行菩萨道为证：四禅、五神通皆无所有性——若实有性，不能离欲入禅。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
# 本卷七处均为龙树自设问答（自问自答），不属他宗问难，NANnan 为空。
ROUND_GROUPS = [
    ('无生忍之辩', [
        ('问曰：若入不生不灭',
         '不生不灭岂非又堕「常」颠倒？',
         '答：无常二种——破常而不著无常；真无生者灭诸观、语言道断，从本以来常自无生。'),
    ], 65),
    ('知见之辩', [
        ('问曰：“知”、“见”有何差别',
         '「知」与「见」到底差在哪？',
         '答：知非见者尽智无生智；见非知者五见与八忍；定心名见，定未定通名知。'),
    ], 79),
    ('无道之辩', [
        ('问曰：何以故“无道”',
         '著有法的人，何以连「道」都没有？',
         '答：着法生邪见，不能观身不净、不修四念处，乃至不修一切种智。'),
    ], 92),
    ('顺忍之辩', [
        ('问曰：“顺忍”是何等顺忍',
         '「乃至无有顺忍」是哪种顺忍？',
         '答：是小乘顺忍——小乘顺忍尚无，何况大乘。'),
    ], 99),
    ('顶堕之辩', [
        ('问曰：顶法已能不退',
         '顶法已能不退，何以说「乃至忍法」？',
         '答：声闻与摩诃衍皆说顶堕；忍是久住已入正定，与无漏同。'),
    ], 102),
    ('重问之辩', [
        ('问曰：诸法空一义，何以故',
         '诸法空义本一，何故种种重问？',
         '答：毕竟空甚深难解，般若垂讫恐人多疑——异门故义得差别，般若无一定相。'),
    ], 117),
    ('离生之辩', [
        ('问曰：亦离初禅烦恼得二禅',
         '二禅也是离初禅烦恼而得，何以不说「离生」？',
         '答：欲界散乱无「定」称，离欲名「离生」；二禅因初禅定生，故名「定生」。'),
    ], 129),
]

PREF_LEADS = {}
STORIES = []
NANnan = set()
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 139, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() in ('【经】', '大智度论释次第学品第七十五◎【经】')]
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [1, 104] and lun_mk == [36, 113], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {idx(a) for a, _, _ in sum([r for _, r, _ in ROUND_GROUPS], [])}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 138}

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
    return ('<div class="qcard has-trans"><span class="qk">问</span>'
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
        # 换题与【经】标记粘连：品题 caption + 经文分隔条（build_85 品题 caption 先例）
        if o0 == '大智度论释次第学品第七十五◎【经】':
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append('<div class="caption">大智度论释次第学品第七十五'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; covered.add(i); RENDER_LOG.append((i, 'caption')); continue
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

a1 = idx('若诸法无有性，菩萨行何等道')
a2 = idx('须菩提白佛言：“世尊！若四念处')
a3 = idx('释曰：佛说菩萨行六波罗蜜')
a4 = idx('何等是菩萨道种智？”佛答')
a5 = idx('菩萨摩诃萨不学色相耶')
a6 = idx('大智度论释次第学品第七十五')
a7 = idx('问曰：诸法空一义，何以故')
assert a1 == 10 and a2 == 19 and a3 == 37 and a4 == 66 and a5 == 26
assert a6 == 104 and a7 == 114

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, lun_mk[0]),
              (lun_mk[0] + 1, a4 - 1), (a4, 81), (82, a6 - 1),
              (a6, lun_mk[1]), (lun_mk[1] + 1, 138)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 138
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, True, True, False, False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 遍学品：大智成就，不受果报', '经 · 遍学品 · ' + zishu(*SEC_BOUNDS[0]),
     '换题〈遍学品〉第七十四。须菩提叹：菩萨大智慧成就，行深般若而不受果报；佛印可——菩萨'
     '于诸法性中不动。四句求「得」皆不可得，非所有非无所有、无诸戏论，是名得道；'
     '末归于「应行无戏论般若波罗蜜」。'),
    ('贰', '经二 · 遍学诸道，入菩萨位', '经 · 遍学品 · ' + zishu(*SEC_BOUNDS[1]),
     '菩萨不以声闻、辟支佛、佛道入菩萨位，而遍学诸道——如八人先学诸道后入正位。'
     '佛答以干慧地至辟支佛地八地直过，以道种智入菩萨位；道智具足，分别知众生深心，'
     '以一切音声说法，如响相。'),
    ('叁', '经三 · 助道法空与圣法', '经 · 遍学品 · ' + zishu(*SEC_BOUNDS[2]),
     '须菩提难：助道法皆不合不散、无相，云何能取菩提？佛答：为不知自相空的众生，'
     '以世俗法故说，非第一义。又释「圣法」：于欲瞋痴乃至一切种智不合不散；'
     '不学相、亦不学无相，修诸法坏即是修般若；取相皆二，适有便有生死。'),
    ('肆', '论一 · 四句不得与无戏论般若', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[3]),
     '龙树逐段释经：四句皆有过故不得；戏论者、戏论法、戏论处皆不可得。菩萨遍学诸道'
     '如探狱人不与同杻械——观已直过；二乘智断皆是菩萨忍，四谛即一谛；'
     '柔顺忍中灭诸戏论，得无生法忍。附「无生忍岂非又堕常」一问。'),
    ('伍', '论二 · 道种智与遮恶开善', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[4]),
     '释「何等是道种智」：住无生忍得实相，从实相起名相语言，解一切众生音声，'
     '遮恶道、开善道；地狱道因果了知应遮，十善道上中下差别。末释「知见」四句差别，'
     '与「不合故不轻凡人，不散故不自高」。'),
    ('陆', '论三 · 不学相·修坏·二相之辨', '论释 · 三回合 · ' + zishu(*SEC_BOUNDS[5]),
     '般若异名「圣法」之后三场细辨：不学相亦不学无相；修诸法坏——如车分坏故车相灭；'
     '有法念者不修般若，「二」是有、「不二」是无；末辨顶堕与忍、见色二种义。'),
    ('柒', '经四 · 次第学品：无法相即是顺忍', '经 · 次第学品 · ' + zishu(*SEC_BOUNDS[6]),
     '换题〈次第学品〉第七十五。须菩提问：无法相，当得顺忍不？佛答：无有法相、非法相，'
     '即是菩萨顺忍，亦是修道道果——有法是菩萨道，无法是菩萨果。'
     '佛自引证：本行菩萨道时，四禅五神通皆无所有性。'),
    ('捌', '论四 · 种种重问与无所有之证', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[7]),
     '般若垂讫，须菩提种种因缘重问——义一而问异，异门故义得差别。释「有法是道、无法是果」'
     '诸家异说；释初禅「离生」与二禅「定生」；末归：禅定空，菩提亦空，今皆空故，不应有难。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷八十六 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">遍学品 — 无戏论般若 — 遍学诸道 — 无生法忍 — 道种智 — 次第学品 — 无法相顺忍</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十六：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 86
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十六</b>（遍学品 · 次第学品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷含两品之始：〈遍学品〉——菩萨不以三乘道入菩萨位，而<b>遍学诸道、观已直过</b>，八地不取证；〈次第学品〉开卷——<b>无有法相、非法相，即是菩萨顺忍</b>。全卷眼目一句：<b>于诸法无所有性中不动</b>，四句求「得」皆不得，无诸戏论是名得道。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>本卷两度换题，经论交替四段：分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>推进。左侧<b>节点轨</b>标出全卷十八重推进，紫签<b>回合</b>标出论中攻防。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／反诘</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一「四句皆不得」与论一「无生法忍」（25 分钟）→ ② 经二「遍学八地直过」（10 分钟）→ ③ 经三与论二「道种智·遮恶开善」（20 分钟）→ ④ 论三「修诸法坏·二相之辨」（15 分钟）→ ⑤ 经四与论四「无法相顺忍」（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">遍学诸道，观已直过</div><div class="sub">如探狱人 · 不与同杻械</div><div class="tap">点击展开</div></div>
    <div class="back">菩萨从初发意行六度，即以智观过干慧地至辟支佛地八地而直入菩萨位——如亲人系狱，入而看之，不与同着杻械。二乘若智若断，皆是菩萨无生法忍；四谛即一谛，故遍学而不作八人。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无所有性中不动</div><div class="sub">四句皆不得 · 无诸戏论</div><div class="tap">点击展开</div></div>
    <div class="back">无所有不能得所有，所有不能得无所有，乃至无所有得无所有亦不——四句皆有失。非所有、非无所有，无诸戏论，是名得道；戏论者、戏论法、戏论处皆不可得。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">修诸法坏，即是修般若</div><div class="sub">有法是道 · 无法是果</div><div class="tap">点击展开</div></div>
    <div class="back">不学相，亦不学无相——取相故；修诸法坏则无相相亦坏。一切相皆是二，适有法便有生死。有法是菩萨道，无法是菩萨果：行有为八圣道，断烦恼得无为果。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="不会。菩萨以智观过八地而直过，如探狱人入而不与同杻械；八人乃至辟支佛若智若断皆是菩萨无生法忍——遍学为具足道种智、度众生，不于中取证。"><b>问一</b>菩萨遍学诸道，会不会「生八道即作八人」？佛怎么答？</div>
  <div class="qz" data-a="无常二种：破常颠倒而不着无常，或着无常生戏论。无生忍亦尔：真无生灭诸观、语言道断，观诸法如涅槃相——从本以来常自无生，非以智慧观故令无生，故不堕常颠倒。"><b>问二</b>「不生不灭」岂非又是一种「常」？如何不堕常颠倒？</div>
  <div class="qz" data-a="正因诸欲恶不善法无所有性，佛才能离之入初禅；神通无所有性，故知无所有而得菩提。若实有性则不能离、不能知空——禅定有相有量故可舍，今皆空故，不应有难。"><b>问三</b>一切法无所有性，佛云何于诸法中得自在力？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十七</b>　〈次第学品〉之余与〈六喻品〉。次第学行之余义与六个譬喻——将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd86-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/86.md 双语对勘版与 split/86.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十六</div>',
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
assert not (set(range(139)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(139)), '有段落未落盘'
assert covered == set(range(139)), f'段落覆盖异常: 缺 {sorted(set(range(139)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
