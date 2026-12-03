#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十一 · 大事起品等四品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
本卷为经论交替卷（四品：大事起50 / 譬喻51 / 善知识52 / 趣一切智53），
论中十一处设问皆为龙树自问自答，以问卡呈现（build_58 先例），不立回合组。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/71.md')
NOTES = os.path.join(ROOT, 'split/71.notes.md')
OUT = os.path.join(ROOT, 'study/71.html')

sys.argv = ['build_71.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十三重单元 ----------------
CHAIN = [
    ('大事起·般若含受万法', '尔时，须菩提白佛言：“世尊！',
     '般若为大事故起：五度、十八空、三十七品、佛十力皆在般若中——如灌顶王委政大臣。'),
    ('不取不着·能成办', '“复次，须菩提！是般若波罗蜜',
     '不取色不着色故能成办——佛反问须菩提：颇见色可取可着不？'),
    ('天子赞·智断即无生忍', '尔时，欲、色界诸天子白佛言',
     '三千世界众生皆成信行法行乃至辟支佛，不如菩萨一日行深般若——二乘智断即是菩萨无生法忍。'),
    ('闻即信解·四种来处', '世尊！若菩萨摩诃萨闻是深般若',
     '闻即信解不惊不悔者从何处来？——人道中来、他方佛所来、弥勒处来；新生犊子不离其母。'),
    ('不问中事·续生疑悔', '“须菩提！复有菩萨摩诃萨',
     '前世闻般若而不问中义者，今生续生疑悔难悟——六度与诸空皆如是。'),
    ('轻毛随风·新发意相', '“复次，须菩提！菩萨摩诃萨先世闻深',
     '闻而不行者，虽能坚固三五日，离所闻处便退——如轻毛随风东西。'),
    ('堕二地之警', '“须菩提！若求佛道善男子',
     '不书不受持、不如说行者，不为般若所护——当堕声闻、辟支佛二地之一。'),
    ('重说甚深·王嫡子喻', '譬如大国王未有嫡子',
     '何以重说甚深？——王盼嫡子，产报十反犹乐闻不已；有利益故非重语。'),
    ('灌顶王喻·般若大臣', '“灌顶王”如佛；“国事”',
     '王喻佛、国事喻度生、大臣喻般若——佛委仗般若成办众事，安处禅定。'),
    ('船破取浮囊', '佛告须菩提：“譬如大海中船破坏',
     '海船破时不取浮囊者没海中死——但有信乐而不依般若者，中道取证二乘。'),
    ('坏瓶熟瓶之喻', '“须菩提！譬如男子、女人持坏瓶',
     '坏瓶未熟还归于地；熟瓶持水安隐——经般若方便之「火」烧成与否为分界。'),
    ('老病人·般若方便扶腋', '“须菩提！譬如有人年百二十岁',
     '老病人不能远行；两健人扶腋终不相舍——般若灭邪见将至毕竟空，方便将出毕竟空。'),
    ('我我所心·失菩萨道', '尔时，佛语须菩提言：“善哉',
     '以我我所心行六度：「我是施主、我施是物」——分别自高，不为六度所护。'),
    ('有方便·无方便之辨', '“须菩提！云何求佛道人无方便',
     '无方便者不知此岸彼岸，堕二乘地；有方便者知此岸彼岸，六度守护疾得萨婆若。'),
    ('新学·先亲近善知识', '尔时须菩提白佛言：“世尊！新学',
     '新学菩萨欲学六度，先当亲近能说深般若的善知识——一切回向菩提，莫取一切法。'),
    ('金翅鸟子·新学能深', '譬如金翅鸟子',
     '金翅鸟子始生便能飞越两须弥；新学菩萨能生深智，何况久学——小火能烧，何况大者。'),
    ('能为难事·九事发心', '诸菩萨摩诃萨能为难事',
     '于一切性空法中求菩提是难事；佛广说九事发心，一一安置众生于涅槃岸。'),
    ('一切法趣空·是趣不过', '“一切法趣空，是趣不过',
     '趣空、趣无相、趣梦幻、趣常无常、趣六度四果乃至趣佛——趣与非趣俱不可得。'),
    ('谁能信解·离三毒为相', '世尊！是深般若波罗蜜谁能信解',
     '久行六度、供养诸佛、随善知识者能信解；其性相貌：欲瞋痴断离。'),
    ('当趣一切种智', '是诸菩萨摩诃萨解深般若波罗蜜',
     '解深般若者当趣一切种智，为一切众生所归趣——无所修、不受修、坏修是修。'),
    ('阿鞞跋致·验之以着', '阿鞞跋致菩萨摩诃萨应当验知',
     '验不退转相：于深般若中着即是未得，不着即是其相。'),
    ('不以他语为坚要', '“若阿鞞跋致菩萨摩诃萨行深般若',
     '不以他人语为坚要、不为三毒所牵、闻深般若不惊不怖——如孔雀闻雷欢喜舞戏。'),
    ('随顺一切种智心', '“世尊！云何名随顺一切种智心',
     '以空随顺即是行深般若——顺毕竟空则顺一切种智；观何等法？不观色乃至一切种智。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 问卡：论主自问自答十一处（不立回合组，build_58 先例） ----------------
QCARD_ANCHORS = [
    '问曰：上来数说是般若波罗蜜', '问曰：五波罗蜜等各异相',
    '问曰：若诸贤圣智断即是无生忍者', '问曰：声闻、辟支佛法是小乘',
    '问曰：须菩提问新学所行', '问曰：若无依止处，何以说',
    '问曰：上诸事中略说', '问曰：是人未得无生忍法',
    '问曰：般若波罗蜜非趣、非不趣', '问曰：何以故但菩萨解深般若',
    '问曰：是菩萨未得一切种智',
]
ROUND_GROUPS = []

# 问难（代他宗发难者）：二乘人、外道趣果说、真疑难
NANnan = {
    '问曰：声闻、辟支佛法是小乘',
    '问曰：般若波罗蜜非趣、非不趣',
    '问曰：是菩萨未得一切种智',
}

# 故事区间：王嫡子喻（论内譬喻叙事）
STORIES = [('譬如大国王未有嫡子', '譬如大国王未有嫡子')]
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 165, f'段落数异常: {len(BLOCKS)}'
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
assert DIVJ == [3, 41, 59, 72, 83, 107, 134, 147], f'经标记异常: {DIVJ}'
assert DIVL == [19, 52, 67, 77, 96, 123, 139, 152], f'论标记异常: {DIVL}'
QCARD = {idx(a) for a in QCARD_ANCHORS}
assert len(QCARD) == len(QCARD_ANCHORS), '问卡锚点重复'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块'
assert not (set(CHAIN_MAP) & set(DIVJ + DIVL)), '链锚不得落在分隔条块'

STORY_SET = set()
for sa, ea in STORIES:
    s, e = idx(sa), bt.find_sub(BLOCKS, ea)
    for x in range(s, e + 1):
        STORY_SET.add(x)

CAPTION = {0, 1, 2, 40, 71, 133, 164}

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
    k = 0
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
        if i in STORY_SET:
            H.append(seg_block(b, 'story', no, lab, note)); RENDER_LOG.append((i, 'story')); continue
        if jing_mode:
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

s0, s1 = 0, DIVL[0]
s2 = idx('大智度论释譬喻品第五十一')
s3, s4 = DIVL[1], DIVJ[2]
s5 = idx('大智度论释善知识品第五十二')
s6, s7, s8 = DIVJ[4], DIVL[4], DIVJ[5]
s9, s10 = DIVL[5], idx('大智度论释趣一切智品第五十三')
s11 = DIVJ[7]
assert s0 == 0 and s1 == 19 and s2 == 40 and s3 == 52 and s4 == 59
assert s5 == 71 and s6 == 83 and s7 == 96 and s8 == 107
assert s9 == 123 and s10 == 133 and s11 == 147

SEC_BOUNDS = [(0, 18), (19, 39), (40, 51), (52, 58), (59, 70), (71, 82),
              (83, 95), (96, 106), (107, 122), (123, 132), (133, 146), (147, 164)]
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert SEC_BOUNDS[-1][1] == 164

SECTIONS = [
    ('壹', '卷首 · 大事起品【经】', '经文 · 十五段',
     '须菩提问深般若为何事故而起，佛答：般若含受五度、十八空、三十七品乃至佛十力——'
     '如灌顶王委政大臣。天子上赞二乘智断即是菩萨无生法忍；佛更说来生人间闻即信解的'
     '四种来处，与「不问中事」者的疑悔之相。'),
    ('贰', '论释一 · 重说甚深与含受', zishu(*SEC_BOUNDS[1]) + ' · 论释',
     '龙树先答「何以重说」——王嫡子喻：喜乐之语百闻不厌；再释灌顶王喻与「含受」义'
     '（不取不着即是含受）；末辨二乘智断何以「不如」菩萨，判行般若人上、中、下三品。'),
    ('叁', '譬喻品 · 六喻护道【经】', '经文 · 十段',
     '佛连设六喻：海船取浮囊、坏瓶与熟瓶、不庄治船与庄治船、老病人与二人扶腋——'
     '不为般若方便所护则中道衰耗堕二乘，为所护者直达萨婆若。'),
    ('肆', '论释二 · 释五喻', zishu(*SEC_BOUNDS[3]) + ' · 论释',
     '先释「信、忍、净、深、欲、解、舍、精进」八法，再逐一对位五喻：船是行者身，'
     '浮囊是般若方便——般若灭邪见将至毕竟空，方便将出毕竟空。'),
    ('伍', '我我所与方便', '经+论 · 十二段',
     '经文对比两种行六度者：以我我所心行施戒忍进禅慧，分别自高，不为六度所护，堕二乘地；'
     '无我我所心、外观法空者，六度守护疾得萨婆若。龙树释「守护」：五度边得功德力，'
     '般若边得智慧力。'),
    ('陆', '善知识品 · 新学亲近', '经+论 · 十二段',
     '新学菩萨云何学六度？先当亲近能说深般若的善知识；佛答新学所行竟是久行的'
     '「不取一切法」——龙树释：性空有二种，小菩萨所学是柔顺忍；金翅鸟子始生便能飞越须弥。'),
    ('柒', '九事发心 · 菩萨能为难事', '经文 · 十三段',
     '须菩提叹菩萨能为难事：于一切性空法中求菩提。佛广说九事发心——安稳、安乐、救、'
     '归、依处、究竟道、洲、将导、趣，一一拔众生着无畏岸涅槃处。'),
    ('捌', '论释三 · 释九事', zishu(*SEC_BOUNDS[7]) + ' · 论释',
     '释安稳（究竟不变）、救（怨贼所逐）、归（暴风归舍）、依处（说无依止法）、'
     '究竟道（前中后际俱空）、世间洲（四边水断，八正道船引着涅槃洲上）。'),
    ('玖', '一切法趣空', '经文 · 十六段',
     '「一切法趣空，是趣不过」——趣空、趣无相、趣梦幻、趣常无常、趣六度、趣四果乃至趣佛，'
     '趣与非趣俱不可得。末答谁能信解：离三毒而不见其离者。'),
    ('拾', '论释四 · 释趣与信解相', zishu(*SEC_BOUNDS[9]) + ' · 论释',
     '「趣」是总上九事之会归故广说；十六知见名皆假有；断三毒有根本断与薄少断二种，'
     '此中说薄少断——烦恼相颠倒不定，烦恼即是断，故言「离」。'),
    ('拾壹', '趣一切智品', '经+论 · 十四段',
     '解深般若者当趣一切种智；修般若即修一切法，无所修、不受修、坏修是修。'
     '外道「从因趣果」的常颠倒被破：须菩提无著心问，佛无著心答——因果相似，趣一切种智。'),
    ('拾贰', '阿鞞跋致之行 · 随顺毕竟空', '经+论 · 十八段',
     '验阿鞞跋致相：不以他语为坚要、不为三毒所牵、闻深般若不惊不怖；行般若者'
     '「随顺一切种智心」——以空随顺即顺一切种智，随顺毕竟空而观无所观。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十一 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">大事起 — 般若含受万法 — 譬喻六喻护道 — 我我所与方便 — 善知识 — 一切法趣空 — 趣一切智 — 随顺毕竟空</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十一：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 71
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十一</b>（大事起 · 譬喻 · 善知识 · 趣一切智）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十一</b>，含四品：<b>大事起品</b>、<b>譬喻品</b>、<b>善知识品</b>、<b>趣一切智品</b>。一句话：般若为大事故起、含受一切法；无方便（我我所心）则中道堕二乘，有方便（般若守护）则直达萨婆若；一切法趣空而「是趣不过」，随顺毕竟空即随顺一切种智。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>（佛与须菩提的对话现场）；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进——本卷十一处设问皆为龙树自问自答，已升级为问卡。<span class="fu-demo">复次</span>表示再补充一条理由，左侧<b>节点轨</b>标出全卷二十三重推进。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>缘 · 譬喻叙事</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 大事起品经文与天子赞（15 分钟）→ ② 王嫡子喻与灌顶王喻（10 分钟）→ ③ <b>譬喻品六喻</b>：浮囊、坏瓶熟瓶、老病人扶腋（20 分钟）→ ④ 我我所与有方便无方便之辨（15 分钟）→ ⑤ 九事发心与「一切法趣空」（20 分钟）→ ⑥ 阿鞞跋致验相与随顺毕竟空（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">般若含受一切法</div><div class="sub">大事起 · 灌顶王委政大臣</div><div class="tap">点击展开</div></div>
    <div class="back">五波罗蜜、十八空、三十七品、佛十力乃至一切种智，一切皆在般若波罗蜜中——如灌顶王委政大臣而安乐无事。不取不着，方能成办一切法。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无方便则中道堕二乘</div><div class="sub">坏瓶还归于地 · 六喻护道</div><div class="tap">点击展开</div></div>
    <div class="back">以我我所心行六度、分别自高者，不为六度所护，如海船破不取浮囊、坏瓶取水——中道衰耗，堕声闻辟支佛地。般若灭邪见将至毕竟空，方便将出毕竟空，两健人扶腋终不相舍。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">一切法趣空，是趣不过</div><div class="sub">随顺毕竟空即随顺一切种智</div><div class="tap">点击展开</div></div>
    <div class="back">一切法趣空、趣无相、趣梦幻、趣佛——趣与非趣俱不可得，故「是趣不过」。行般若者随顺一切种智心：以空随顺即是行深般若，观色乃至一切种智而无所观，色如与萨婆若如无二无别。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="般若含受五度、十八空、三十七品乃至佛十力，一切声闻法、菩萨法、佛法皆在其中，般若能成办其事——故为大事乃至无等等事而起，如灌顶王委政大臣。"><b>问一</b>为什么说般若「为大事故起」？</div>
  <div class="qz" data-a="坏瓶喻有信等功德而不为般若方便所护的菩萨——不久烂坏，中道堕二乘地；熟瓶喻为般若方便所护者——持水安隐，直到萨婆若。分界在是否经般若方便之「火」烧成。"><b>问二</b>坏瓶与熟瓶各喻什么？</div>
  <div class="qz" data-a="空是诸法究竟相，一切法终归于空，无有能过出空者——如人欲出过虚空不可得。且空中「趣」与「非趣」俱不可得，故虽言趣空而不坏空义。"><b>问三</b>「一切法趣空，是趣不过」怎么理解？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十二</b>　〈大如品〉第五十四。「如」将正面登场：色如即是萨婆若如——菩萨于「如」中行，不见诸法而有差别，深般若的真如义在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd71-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/71.md 双语对勘版与 split/71.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十一</div>',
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
SEC_SHORT = ['壹 大事起品·经', '贰 论释·重说甚深', '叁 譬喻品·六喻', '肆 论释·释五喻',
             '伍 我我所与方便', '陆 善知识·新学亲近', '柒 九事发心', '捌 释九事',
             '玖 一切法趣空', '拾 释趣·信解相', '拾壹 趣一切智品', '拾贰 阿鞞跋致之行']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(164)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(165)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(165)), '有段落未落盘'
assert covered == set(range(165)), f'段落覆盖异常: 缺 {sorted(set(range(165)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds=0, qcards={len(QCARD)}, '
      f'chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
