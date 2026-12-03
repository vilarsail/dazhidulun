#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十四 · 叹净品第四十二之余（兼无作实相品第四十三起首） · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/64.md')
NOTES = os.path.join(ROOT, 'split/64.notes.md')
OUT = os.path.join(ROOT, 'study/64.html')

sys.argv = ['build_64.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷十七重推进 ----------------
CHAIN_TOTAL = 17
CHAIN = [
    ('碍法之问·取心相', '尔时，释提桓因问须菩提',
     '帝释问：何为求菩萨道的碍法？——取六度、诸佛乃至一切智相和合回向，是名碍法；色相乃至一切智相皆不可回向。'),
    ('佛自说微细碍相', '尔时，佛赞须菩提：“善哉',
     '佛赞须菩提善说碍法，更自说微细碍相：取相念佛、取相忆念善根回向——所可有相，皆是碍相。'),
    ('我当礼般若·无起无作', '是般若波罗蜜甚深',
     '须菩提叹甚深而欲作礼——佛答：般若无起无作，无有能得者；一切法一性非二性，无性即是性。'),
    ('碍法之辩·微妙难觉', '问曰：若与无碍相违',
     '碍与无碍相违即是碍，何以更问？——碍法微妙，入诸善法和合，利根能觉钝根不觉；如食香美，过啖则病。'),
    ('粗碍与微细碍之别', '问曰：佛以赞须菩提说',
     '粗碍说我与彼受；微细碍是念佛三昧中的微细相——微细心人中碍，故名微细碍。'),
    ('心与五众·因缘不生', '问曰：若说“不从心生”',
     '识众即是心，何以复说五众？——先略后广；五众可与般若作缘不能生般若：如猛风除云，能令日月出现，不能作日月。'),
    ('无作实相·不行是行', '是般若波罗蜜无所作',
     '换题〈无作实相〉：作者不可得故般若无所作——不行色常无常苦乐我净，是行般若波罗蜜。'),
    ('说不说·不增不减', '是甚深法，若说亦不增不减',
     '甚深法说亦不增不减、不说亦不增不减——佛以虚空与幻人为喻：赞毁虚空虚空不动，赞毁幻人幻人不忧。'),
    ('大庄严·为度虚空', '诸菩萨摩诃萨所为甚难',
     '菩萨修般若如修虚空——虚空中无六度无三乘；为度虚空等众生而大庄严，故一切天人皆应礼拜。'),
    ('善法何观不净苦', '问曰：色等罪法',
     '善法云何观不净苦？——名字不净苦：随意名净乐，不随意名不净苦；般若中求常无常相不可得定实。'),
    ('大庄严之辩·度虚空喻', '问曰：云何知是大庄严',
     '云何知大庄严？——为虚空勤精进大庄严，菩萨为众生亦如是；利益与欲度再辩：今世后世乐与漏尽涅槃。'),
    ('习般若为习空', '若菩萨摩诃萨习般若波罗蜜',
     '帝释问：习般若为何法？——习空。诸法久久皆归涅槃故当习空。'),
    ('我当作何护·守护即行', '善男子、善女人，受持般若波罗蜜',
     '帝释愿守护受持般若者——须菩提反问：汝颇见是法可守护者不？如所说行即是守护，人非人不得其便。'),
    ('守护之辩·不须守护', '释曰：即时帝释问',
     '般若中皆空如幻如梦，颇有一法可守护不？行者如所说住即是守护——伽罗夜叉打舍利弗，入灭尽定不觉痛。'),
    ('千佛现前·弥勒当说', '尔时，佛神力故',
     '佛神力故十方各千佛现：说法者皆字须菩提、问难者皆字释提桓因——佛引弥勒当于耆阇崛山说般若为证。'),
    ('虚空清净·般若清净', '是般若波罗蜜清净',
     '色净故般若净；虚空不生不灭、不可取、可说不可说、不可得——般若如虚空，毕竟清净。'),
    ('千佛同字·二声皆诳', '释曰：是般若波罗蜜虽皆甚深',
     '诸天更来与千佛现之释；虚空可说故清净——二声皆虚诳，小菩萨以凡夫法为虚、圣法为实；般若因正忆念故生。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('碍法之辩', [
        ('问曰：若与无碍相违',
         '碍与无碍相违即是碍，何以更问？',
         '答：碍法微妙入诸善法和合，利根者觉钝根者不觉——以难解故于佛前更问。'),
        ('问曰：佛以赞须菩提说',
         '佛赞毕，何以更自说微细碍相？',
         '答：微细碍相须菩提力所不及，故佛自说——一心好听：取相念诸佛等皆是碍。'),
        ('问曰：上说粗碍，言“取相”',
         '粗碍微细碍皆言取相，差别何在？',
         '答：粗碍说我与彼受；今但说取相——念佛三昧中微细相，故微细碍。'),
    ], '须菩提知佛所说深妙'),
    ('心与五众之辩', [
        ('问曰：若说“不从心生”',
         '识众即是心，何以复说五众？',
         '答：先略后广；五众乃至十八不共法可作因缘不能生般若——如猛风除云，能令日月出现，不能作日月。'),
    ], '大智度论释无作实相品第四十三'),
    ('不净苦之辩', [
        ('问曰：色等罪法',
         '善法云何观不净、苦？',
         '答：名字不净苦——随意安稳名净乐，不随意名不净苦；般若不受常无常等观，以能生着心故。'),
    ], '若离诸观法者'),
    ('大庄严之辩', [
        ('问曰：云何知是大庄严',
         '云何知是大庄严？',
         '答：为虚空勤精进大庄严，菩萨为利益众生亦如是——欲度虚空。'),
        ('问曰：一事何以再说？',
         '利益与欲度，一事何以再说？',
         '答：利益未得涅槃但令得今世后世乐；欲度令得漏尽成三乘道，入无余涅槃。'),
    ], '如虚空无生无灭'),
    ('守护之辩', [
        ('释曰：即时帝释问',
         '习般若当习何法？',
         '答：诸法久久皆归涅槃故，当习空；帝释愿作守护，须菩提反问：汝颇见是法可守护者不？'),
        ('尔时，帝释贪贵是如梦等智慧',
         '云何知诸法如梦等空法？',
         '答：梦等喻五众——人不着梦故以不着事为喻；着梦即四念：念梦、念是梦、念用梦、念我梦。'),
    ], '是人能不念梦、不念是梦等'),
    ('千佛之辩', [
        ('问曰：即是上诸天，今更来？',
         '前已来会诸天，何以更来？',
         '答：或事久去而更来，或新天来欲令信般若——十方各千佛现，同字者各有千人。'),
        ('问曰：是二皆虚诳',
         '凡圣皆诳，何以圣实凡虚？',
         '答：圣法因持戒禅定修集功德所成故实；凡夫法自然有如响自然出故虚。'),
    ], '复次，如虚空中'),
]

NANnan = {
    '问曰：若说“不从心生”',
    '问曰：是二皆虚诳',
}

STORIES = []
PREF_LEADS = {}
CUES = ()

QCARD_ANCHORS = [
    '问曰：若与无碍相违', '问曰：佛以赞须菩提说',
    '问曰：上说粗碍，言“取相”', '问曰：若说“不从心生”',
    '问曰：色等罪法', '问曰：云何知是大庄严',
    '问曰：一事何以再说？', '问曰：即是上诸天，今更来？',
    '问曰：是二皆虚诳',
]

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
for b in BLOCKS:                      # 去掉品题段首的「◎」与论末的段尾「◎」
    if b['orig'].startswith('◎') and '【' not in b['orig'][:6]:
        b['orig'] = b['orig'].lstrip('◎')
    if b['orig'].endswith('◎'):
        b['orig'] = b['orig'][:-1].rstrip()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 133, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL
assert sorted(CHAIN_MAP) == [4, 6, 8, 14, 19, 32, 36, 42, 43, 51, 62, 71, 72, 82, 100, 105, 115], \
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
assert sorted(QCARD) == [14, 19, 24, 32, 51, 62, 64, 116, 127], \
    f'问卡定位异常: {sorted(QCARD)}'

CAPTION = {0, 1, 2, 34, 132}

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
assert jing_mk == [3, 35, 70, 99], f'经标记异常: {jing_mk}'
assert lun_mk == [13, 47, 81, 114], f'论标记异常: {lun_mk}'
assert BLOCKS[34]['orig'] == '大智度论释无作实相品第四十三', BLOCKS[34]['orig']
assert BLOCKS[132]['orig'] == '大智度论卷第六十四', BLOCKS[132]['orig']

SEC_BOUNDS = [(0, 12), (13, 33), (34, 46), (47, 69), (70, 98), (99, 132)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 132
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'

SECTIONS = [
    ('壹', '卷首 · 叹净之余：碍法之问', '经一 · 九段',
     '卷六十四释〈叹净品〉之余。帝释问：何为求菩萨道的碍法？——取六度、诸佛乃至一切智相而回向，'
     '是名碍法；佛更自说微细碍相：取相念佛，所可有相皆是碍相。'),
    ('贰', '论释一：碍法微妙与微细碍相', zishu(*SEC_BOUNDS[1]) + ' · 三回合',
     '龙树释碍法：碍入诸善法和合之中，利根能觉钝根不觉——如食香美，过啖则病。粗碍言我与彼受，'
     '微细碍是念佛三昧中的微细相；末以猛风除云喻：五众可作般若之缘，不能生般若。'),
    ('叁', '经二：无作实相 · 不行是行', '经二 · 十一段',
     '换题〈无作实相〉。作者不可得故般若无所作；不行色常无常苦乐我净、不行色不具足、不行色不碍——'
     '三重「不行」，皆是行般若波罗蜜。'),
    ('肆', '论释二：具足之辩与度虚空喻', zishu(*SEC_BOUNDS[3]) + ' · 两回合',
     '龙树释三重不行：善法观不净苦是名字观；不行不具足则具足；说与不说、赞与毁，如虚空幻人不增不减。'
     '菩萨为度虚空等众生而大庄严——利益与欲度再辩，末归众生空。'),
    ('伍', '经三·论释三：习空与守护', zishu(*SEC_BOUNDS[4]) + ' · 两回合',
     '帝释问习般若为何法——习空。又愿守护受持者，须菩提反问：汝颇见是法可守护者不？守护梦焰影响幻化，'
     '徒自疲苦；如所说行即是守护，伽罗夜叉打舍利弗而入灭尽定不觉痛。'),
    ('陆', '经四·论释四：千佛现前 · 虚空清净', zishu(*SEC_BOUNDS[5]) + ' · 两回合',
     '佛神力故十方各千佛现：说法者皆字须菩提，问难者皆字释提桓因。佛引弥勒当于耆阇崛山说般若为证；'
     '虚空不生不灭、不可取、可说不可说、不可得——般若如虚空，毕竟清净。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十四 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">叹净之余 — 碍法与微细碍相 — 无作实相 — 习空与守护 — 千佛现前 · 虚空清净</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十四：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 64
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十四</b>（叹净品之余 · 无作实相品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>卷六十四释〈叹净品〉之余，卷中开〈无作实相品〉。关键词有两个：一是<b>碍</b>——取六度相、取佛相、取相念佛而回向，都是菩萨道上的障碍，「所可有相，皆是碍相」；二是<b>无作</b>——作者不可得故般若无所作，不行色常无常、不行色不具足、不行色不碍，三重「不行」正是行般若。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>页内以分隔条标出<b>经文</b>与<b>论释</b>：<span class="fu-demo">【经】</span>是《摩诃般若波罗蜜经》原经文，用青铜色「经」声部；<span class="fu-demo">【论】</span>是龙树的解释。论中<b>问曰</b>多是设问或代人发难，<b>答曰</b>是作答；左侧<b>因缘轨</b>标出全卷十七重推进。</p>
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
    <p>① 经一＋论释一：碍法与微细碍相（20 分钟）→ ② 经二：三重不行（15 分钟）→ ③ 论释二：度虚空喻（15 分钟）→ ④ 经三＋论释三：习空与守护（20 分钟）→ ⑤ 经四：千佛现前·虚空清净（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">取相即碍</div><div class="sub">如食香美 · 过啖则病</div><div class="tap">点击展开</div></div>
    <div class="back">碍法微妙，入诸善法和合：内着我、外着法即堕碍中。粗碍是我与彼受，微细碍是念佛三昧中的取相——所可有相，皆是碍相。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三重不行是行</div><div class="sub">不行常无常 · 不具足 · 不碍</div><div class="tap">点击展开</div></div>
    <div class="back">色无所有性，云何有常无常苦乐我净？般若示诸法毕竟实相故不受常无常等观；不行色不具足则具足，不行色不碍则无碍——不行即是行般若。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">如所说行即是守护</div><div class="sub">护虚空徒自疲苦</div><div class="tap">点击展开</div></div>
    <div class="back">般若中皆空如幻如梦，无一法可守护；行者常不离如所说般若行，人非人不得其便——伽罗夜叉打舍利弗，入灭尽定不觉痛。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="取相念佛、取相忆念善根而回向。粗碍说「我是与者、彼是受者」；微细碍是念佛三昧中的微细相——微细心人中碍，故名微细碍。"><b>问一</b>何谓「微细碍相」？</div>
  <div class="qz" data-a="色无所有性，云何有常无常苦乐我净？般若示诸法毕竟实相故不说常无常——常无常等观虽破常倒，般若中不受，以能生着心故。"><b>问二</b>为什么「不行色，是行般若波罗蜜」？</div>
  <div class="qz" data-a="般若中皆空如幻如梦，汝颇见是法可守护者不？如般若中所说行即是守护——常不离如所说般若行，人非人不得其便；护梦焰影响幻化，徒自疲苦。"><b>问三</b>帝释问「当作何等护」，须菩提如何答？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十五</b>　〈叹信行品〉：什么样的人能信受这般若？信行的功德、受记与不退之相，下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd64-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/64.md 双语对勘版与 split/64.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十四</div>',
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
covered.add(132)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(133)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(133)), '有段落未落盘'
assert covered == set(range(133)), f'段落覆盖异常: 缺 {sorted(set(range(133)) - covered)}'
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
