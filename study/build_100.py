#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第一百 · 昙无竭品(终)+嘱累品 · 对话流剧场生成脚本（百卷终章）
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / v-jing / jing_next（build_55/85/97 先例）；品题 caption（build_85 先例）。
本卷两品：昙无竭品之终（般若相·诸法平等·六百万三昧·果报）+ 嘱累品第九十
（佛三嘱般若于阿难·一灯然余灯·莫作断种人）；卷末有罗什译场记 caption，读毕区加
「百卷读毕」寄语，结构仍遵循统一模板。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/100.md')
NOTES = os.path.join(ROOT, 'split/100.notes.md')
OUT = os.path.join(ROOT, 'study/100.html')

sys.argv = ['build_100.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十二重推进 ----------------
CHAIN = [
    # —— 壹 经一 · 般若相与六百万三昧（4–9）——
    ('散华礼座·谛听谛受', '“尔时，萨陀波仑', 4,
     '萨陀波仑与长者女五百侍女到昙无竭所，散华礼毕退坐——求法七年，终于坐定听法。'),
    ('般若相·诸法平等离', '“昙无竭菩萨见其坐已', 5,
     '昙无竭宣说般若相：诸法等故般若等、离、不动、无念、无畏、一味、无边——逐门与诸法相即。'),
    ('座上得六百万三昧', '“是时，萨陀波仑菩萨摩诃萨即于座上', 6,
     '闻法之顷即于座上得诸法等、离、无边、如金钢等——六百万诸三昧门。'),
    ('佛现前说·如我今说般若', '尔时，佛告须菩提', 7,
     '佛告须菩提：萨陀波仑于三昧中，见十方恒河沙世界诸佛与此间佛同相同貌同名说般若。'),
    ('多闻智慧·常不离佛', '“萨陀波仑菩萨从是已后', 8,
     '从此多闻智慧如大海水，常不离佛、生于有佛土中——乃至梦中未曾不见佛。'),
    ('般若因缘·成就功德', '“须菩提！当知是般若波罗蜜因缘', 9,
     '般若是三世十方诸佛母；欲学六度、欲得一切种智，应受持诵读乃至华香伎乐供养。'),
    # —— 贰 论一 · 释般若波罗蜜相（10–57）——
    ('释曰·三礼之仪', '礼有三种：一者、口礼', 12,
     '口礼、屈膝礼、头至地上礼——以头礼足，恭敬之至；七岁渴仰不生异心，堪受教化。'),
    ('因果相似·平等义', '是故，昙无竭言', 15,
     '「诸法平等故般若平等」——初观诸法平等是因，决定心得般若是果；因果相似故。'),
    ('平等离·安住空中不动', '得此诸法平等', 23,
     '得平等又于平等离，安住空中则不动：戏论不能动、烦恼山不能动、无常亦不能动。'),
    ('无念·般若诸相灭', '若有念，即是有相着处', 24,
     '有念即有相着处；诸法无念故般若无念——无动相是般若，般若诸相灭故。'),
    ('一味·毕竟空味', '答曰：“空”，或时有味', 28,
     '空或时有味：如热渴得清冷水；真实毕竟空则无味不味——如大海百川归之皆一味。'),
    ('二种无边·渡海之喻', '答曰：无边有二种', 35,
     '无边有实无边、不能到二种；海有可渡不可渡二种——外道禅定船度欲色界，无色界不能渡。'),
    ('须弥庄严·四宝成山', '答曰：外书说须弥山一色', 37,
     '《六足阿毗昙》须弥四边各一宝成；般若未具足受诸天果报庄严，具足则道果庄严。'),
    ('如金钢等·断结使习', '“如金钢等”者', 43,
     '如天王所执金钢无憎无爱，随所用处无不摧碎；佛一切智前心三昧，断结使烦恼颠倒及习。'),
    ('性不可得·因缘生故', '“诸法性不可得”者', 45,
     '一切法从因缘和合生，无自性；性名不相待常独有——有为法中无如是性，般若性亦尔。'),
    ('不可思议·过语言道', '“诸法不可思议”者', 48,
     '常无常、苦乐、有无等种种门分别皆不可得；一切法实性过心心数法、出名字语言道。'),
    ('断般若着·摄心成三昧', '萨陀波仑得是教化', 52,
     '破其着心：法性自空非般若令空——如热金虽好不可手捉；散乱心中但有智慧不名三昧，摄心不散，如风灯入静室明乃遍照。'),
    ('今世果报·常不离佛', '“须菩提！萨陀波仑从是以后', 54,
     '今世果报：多集诸经广诵多闻如阿难，是世常不离佛；后报舍身常生有佛国中，梦中亦不离见佛。'),
    ('成就功德·除罪垢', '“是故当知般若波罗蜜因缘故', 56,
     '得般若者在家出家罪垢悉除、心清净故得一切功德；六度配位——初至七地无生忍，八九十地入佛智。'),
    # —— 叁 经二 · 佛嘱累阿难（59–62）——
    ('佛问阿难·师弟相成', '尔时，佛告阿难', 60,
     '佛问阿难：佛是汝大师不？——阿难答「佛是我大师，我是佛弟子」，师弟之名当众立定。'),
    # —— 肆 论二 · 释嘱累品（63–112）——
    ('大慈悲不舍·碎身如麻米', '答曰：诸佛大慈悲心', 65,
     '佛虽断法爱，然大慈悲从初发意至涅槃门不舍离；娑罗双树间碎身如麻米——何况经法饶益。'),
    ('阿难受嘱·第三转法轮师', '答曰：有人言：阿难常侍佛左右', 67,
     '阿难常侍佛边、闻持陀罗尼、多知多识四众所依；佛知舍利弗寿短，故嘱阿难。'),
    ('般若非密·毒可为药', '答曰：般若波罗蜜非秘密法', 72,
     '《法华》说阿罗汉受决作佛，大菩萨能受持用——譬如大药师能以毒为药；般若非秘密法故嘱阿难。'),
    ('般若与方便·体一用异', '般若波罗蜜中虽有方便', 76,
     '般若中有方便、方便中有般若，随多受名；如金师以金作种种异物——皆是金而各异名。'),
    ('三嘱·语不过三', '答曰：诸佛常法，语不过三', 92,
     '佛深爱般若故三嘱；诸佛常法语不过三——过三执金刚神则以杵拟之。'),
    ('一灯然余灯·莫作断种人', '所以嘱累者，为不令法灭故', 93,
     '嘱累为不令法灭：弟子复教余人展转相教，如一灯然余灯其明转多——莫于汝身上令般若断绝。'),
    ('文字般若·因中而果', '答曰：般若波罗蜜虽寂灭', 95,
     '般若虽寂灭如虚空不可灭；而文字语言书写经卷为他人说，是此中般若——因中而说其果。'),
    ('二种听人·信受奉行', '答曰：是事先品中已答', 99,
     '重罪之人云何不离佛？听有二种人：但听不奉行与信受奉行——信受则功德转厚，久后必当成佛。'),
    ('罗汉大欢喜·断疑', '答曰：诸大阿罗汉', 102,
     '罗汉已证实际无复忧喜，何以大欢喜？——未得一切智于甚深法犹疑；般若了解说断疑故欢喜。'),
    ('结集何以不说·摩诃衍难信', '答曰：摩诃衍甚深难信', 105,
     '结集三藏何以不说般若？摩诃衍难信难解难行——佛在世时已有比丘闻而不信从坐而去。'),
    ('三藏三十万偈·大不入小', '复次，三藏正有三十万偈', 106,
     '三藏三十万偈九百六十万言；般若二万二千偈、大般若十万偈——小物在大中，大物不入小。'),
    ('文殊弥勒·亦集摩诃衍', '复次，有人言：如摩诃迦叶', 108,
     '迦叶集三藏于耆阇崛山；文殊、弥勒亦将阿难集摩诃衍——阿难知筹量众生志业大小故不说。'),
    ('解脱味二种·大小乘分', '佛法皆是一种一味', 109,
     '佛法一种一味——苦尽解脱味；有但自为身与兼为众生二种，故以文字分为三藏与摩诃衍。'),
    ('修多罗毗尼·般若别说', '复次，佛在世时，无有三藏名', 110,
     '佛在世无三藏名，但有持修多罗、毗尼、摩多罗迦比丘；般若在修多罗中，经大事故别说。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('平等之辩', [
        ('问曰：观诸法平等即是般若',
         '平等即般若，何以分因果？',
         '答：初观是因，观竟名果；如须陀洹道得、向——色等法平等即般若平等。'),
        ('问曰：应说“般若波罗蜜相”',
         '应说般若相，何以说平等？',
         '答：不以方便说则无解者；住二等中怨亲憎爱皆平等——唯见诸法空，空即平等。'),
        ('问曰：“平等”者，于般若',
         '已说平等，何以更说离等？',
         '答：行者取平等相而生着；般若平等相自性离，色等诸法自相离故。'),
    ], 22),
    ('一味之辩', [
        ('问曰：上已说“诸法平等”',
         '已说平等，何以更说一味？',
         '答：空或时有味；如大海百川归之皆一味——所谓毕竟空味。'),
    ], 31),
    ('无边庄严之辩', [
        ('问曰：“诸法平等”、“诸法',
         '平等离皆无边，何以别说？',
         '答：为取相着一味者说无边；昙无竭非但为一人为众生种种心故略说。'),
        ('问曰：虚空，无为、常法故',
         '大海有由旬数，何以无边？',
         '答：无边有实边、不能到二种；海有可渡不可渡二种——无色界如大海，不破我心不能渡。'),
        ('问曰：须弥山一色',
         '须弥山一色，何以庄严？',
         '答：《六足阿毗昙》四边各一宝成；般若未具足受诸天果报庄严，具足则道果庄严。'),
    ], 43),
    ('功益之辩', [
        ('问曰：萨陀波仑先已知诸法空相',
         '七岁勤苦，得何等利益？',
         '答：破般若着心——法性自空非般若令空；般若毕竟清净，复不可取相生着。'),
    ], 53),
    ('嘱累之辩', [
        ('问曰：佛已断法爱',
         '佛已断法爱，何以嘱累？',
         '答：大慈悲不舍；娑罗双树间以金刚三昧碎身如麻米——何况经法多所饶益。'),
        ('问曰：阿难是声闻人',
         '何以嘱阿难不嘱弥勒等？',
         '答：阿难常侍佛边、闻持陀罗尼、四众所依；大菩萨各分散度生，深知己力不须苦嘱。'),
        ('问曰：若尔者，《法华经》',
         '《法华》何以嘱累菩萨？',
         '答：说甚深难信法时声闻不在；《不可思议解脱经》五百罗汉在而不闻，或闻而不用。'),
        ('问曰：更有何法甚深胜般若者',
         '何法胜般若而余经嘱菩萨？',
         '答：般若非秘密法；《法华》说受决作佛，大菩萨能受持用——如大药师以毒为药。'),
        ('问曰：先见〈阿閦佛品〉中',
         '〈阿閦佛品〉已嘱累，何异？',
         '答：前嘱般若体竟，今嘱方便竟；般若与方便体是一、以所用小异故别说。'),
    ], 79),
    ('三嘱之辩', [
        ('问曰：若嘱累，何以乃尔',
         '何以乃尔殷勤郑重？',
         '答：如商主嘱子，大价妙宝偏独殷勤；自于弟子中嘱累，则无自赞之嫌。'),
        ('问曰：佛知阿难是弟子',
         '明知弟子，何以反问？',
         '答：有恶弟子盗法反戒、须尸摩盗法作弟子；外道疑阿难不得已而在佛边——大众中问，令人信故。'),
        ('佛告阿难：“汝今现在恭敬于我',
         '何以不敬其师而敬佛？',
         '答：阿难漏未尽不深知法实；佛身相好愚智视之皆无厌足——以身喻般若，敬佛如敬般若。'),
        ('问曰：一嘱累则足',
         '一嘱累则足，何以至三？',
         '答：佛深爱般若波罗蜜故三嘱。'),
        ('问曰：若深爱者',
         '若深爱者，何限于三？',
         '答：诸佛常法语不过三；过三执金刚神则以杵拟之——又阿难心向声闻，故三告。'),
    ], 94),
    ('断灭之辩', [
        ('问曰：如先品中明',
         '般若如虚空，谁能灭之？',
         '答：文字语言书写经卷为他人说是此中般若——因中而说其果；着相斗诤方名灭般若。'),
        ('问曰：有人重罪',
         '重罪之人听受般若，云何不离佛？',
         '答：听有二种人——但听不奉行与信受奉行；信受则功德转厚，久后亦必当得佛。'),
        ('问曰：是诸大阿罗汉已证实际',
         '罗汉无忧喜，何以大欢喜？',
         '答：罗汉于甚深法犹疑不了；般若中了了解说断除其疑——是故大欢喜。'),
    ], 104),
    ('结集之辩', [
        ('问曰：若佛嘱累阿难',
         '般涅槃后结集三藏，何以不说？',
         '答：摩诃衍难信难解难行；佛在世时已有比丘闻而不信从坐而去——三藏三十万偈，大不入小。'),
    ], 113),
]

PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：更有何法甚深胜般若者'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 115, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [3, 59] and lun_mk == [10, 63], f'经论标记异常: {jing_mk}/{lun_mk}'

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

# 问卡：回合首块中以「问曰」起头者（本卷「何以不敬其师」一问嵌在佛告段尾，不成问卡）
QCARD = {s for s, e, *_ in ROUND_SPANS if BLOCKS[s]['orig'].startswith('问曰：')}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 1, 2, 58}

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
    inner = bt.mark_inline(bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card(b):
    inner = bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS)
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

a1 = lun_mk[0]
a2 = 58
a3 = lun_mk[1]
assert a1 == 10 and a3 == 63

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, a3 - 1), (a3, 112)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 112
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 般若相与六百万三昧', '经 · 昙无竭品(终) · ' + zishu(*SEC_BOUNDS[0]),
     '昙无竭见萨陀波仑坐定，宣说般若波罗蜜相：诸法等故般若等，离、不动、无念、无畏、一味、'
     '无边、无生无灭——逐门与诸法相即。萨陀波仑即于座上得六百万三昧门，于三昧中见十方诸佛'
     '同相同貌同名字说般若；佛告须菩提：般若是三世十方诸佛母，应受持诵读、供养赞叹。'),
    ('贰', '论一 · 释般若波罗蜜相：平等·离·无边·一味', '论释 · 四组八回合 · ' + zishu(*SEC_BOUNDS[1]),
     '龙树逐门释般若相：平等是因是果、离等离二边、无念诸相灭、一味毕竟空味；'
     '无边有二种、海有可渡不可渡——不破我心则不能渡；须弥四宝庄严配道果庄严。'
     '末答「七岁勤苦得何利益」：破般若着心，法性自空非般若令空——如热金虽好，不可手捉。'),
    ('叁', '品题 · 嘱累品第九十 与 佛嘱累阿难', '经二 · 三段',
     '卷内第二次换品：〈嘱累品〉第九十。经文极短——佛当众问阿难「佛是汝大师不？汝是佛弟子不？」'
     '立定师弟之名，随以三嘱：我灭度后，当爱敬供养般若波罗蜜，莫忘莫失，莫作最后断种人。'
     '佛说般若毕，弥勒等诸菩萨、须菩提等大声闻与一切世间天人大众，闻佛所说皆大欢喜。'),
    ('肆', '论二 · 释嘱累品：佛何以三嘱般若', '论释 · 四组十四回合 · ' + zishu(*SEC_BOUNDS[3]),
     '佛已断法爱，何以殷勤嘱累？大慈悲不舍、碎身如麻米何况经法。何以嘱阿难不嘱弥勒？'
     '般若非秘密法，大菩萨各分散度生。三嘱之义、一灯然余灯、莫作最后断种人；'
     '文字般若即此中般若——因中而说其果。末论结集三藏何以不说般若：小物在大中，大物不入小，'
     '并以译场记收束全论。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第一百 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第一百</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">昙无竭品(终) — 般若诸法平等 — 嘱累品第九十 — 佛三嘱阿难 — 一灯然余灯 — 百卷读毕</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷第一百：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 100
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷第一百</b>（昙无竭品终 · 嘱累品 · 终卷）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p><b>百卷终章</b>，两品并收。前半〈昙无竭品〉之终：昙无竭宣说般若相——诸法平等、离、无边、一味，般若亦尔；萨陀波仑即于座上<b>得六百万三昧</b>，并得「常不离佛」的果报。后半〈嘱累品〉第九十：佛当众三嘱般若于<b>阿难</b>——「莫忘莫失，<b>莫作最后断种人</b>」，末以罗什译场记收束全论。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>本卷两度经论交替：分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>逐事求解。左侧<b>节点轨</b>标出全卷三十二重推进，紫签<b>回合</b>标出论中攻防。</p>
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
    <p>① 经一：般若相与六百万三昧（10 分钟）→ ② 论一：平等·离·无边·一味四辩（25 分钟）→ ③ 经二：佛三嘱阿难（10 分钟）→ ④ 论二嘱累之辩：细读「一灯然余灯」「文字般若」（25 分钟）→ ⑤ 读毕寄语。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">般若与诸法一体</div><div class="sub">平等·离·无边·一味 · 热金不可手捉</div><div class="tap">点击展开</div></div>
    <div class="back">诸法等故般若等、离故亦离、无边亦无边——般若不离诸法别有一物。但「法性自空，非般若令其空」：般若毕竟清净、多所饶益，复不可取相生着——如热金虽好，不可手捉。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若与方便，体一用异</div><div class="sub">知空还起善法 · 不随空</div><div class="tap">点击展开</div></div>
    <div class="back">先嘱般若体，今嘱方便——般若中有方便、方便中有般若，如金作种种器皆是一金。菩萨知一切法毕竟空而能还起善法、行六度不随空：除邪疑、不入涅槃，是名方便——这是全论为菩萨留的活路。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若在世，如佛在世</div><div class="sub">文字般若 · 一灯然余灯</div><div class="tap">点击展开</div></div>
    <div class="back">般若虽寂灭如虚空不可灭，而书写经卷、为他人说，是此中般若——「有般若在世，则为佛在」。嘱累为不令法灭：展转相教如一灯然余灯，其明转多——莫作最后断种人。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="应说般若相而说平等，因般若甚深微妙，不以方便说则无解者；住众生等中怨亲平等开福德门，住法等中分别取相皆灭、唯见诸法空。离平等不平等二边，是般若相——空即平等。"><b>问一</b>应说「般若波罗蜜相」，昙无竭何以通篇说「平等」？</div>
  <div class="qz" data-a="般若非秘密法；《法华》等说阿罗汉受决作佛，大菩萨能受持用，如大药师以毒为药。阿难常侍佛边、得闻持陀罗尼、四众所依，是随佛转法轮第三师；大菩萨灭度后各各分散度生，深知己力不须苦嘱。"><b>问二</b>佛何以把般若嘱累声闻阿难，而不嘱累弥勒等大菩萨？</div>
  <div class="qz" data-a="般若虽寂灭无生灭相如虚空，而文字语言书般若经卷、为他人说，是此中般若——于此因中而说其果。凡夫着般若相、分别斗诤起诸罪业，才名「灭般若」；依般若相不着文字语言教化众生，即名不灭。"><b>问三</b>般若毕竟寂灭如虚空，佛何以又言「莫令断灭」？</div>
</div>
<div class="chain-note">—— 百卷读毕 ——</div>
<div class="nextv">
  <b>百卷读毕 · 读毕寄语</b>　从卷一「佛以何因缘说般若经」的二十二重因缘，到卷一百「一灯复然余灯」的付嘱——《大智度论》一百卷，至此读毕。罗什「三分除二」，犹得一百五十万言；而萨陀波仑的啼哭、帝释的试探、昙无竭的五喻、佛的三嘱，都在说同一件事：<b>般若在世，如佛在世</b>。愿你莫作最后断种人——一灯然百千灯，其明转多。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd100-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/100.md 双语对勘版与 split/100.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷第一百（百卷读毕）</div>',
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
    if k == len(SECTIONS) - 1:
        b113 = BLOCKS[113]
        t113 = html.escape(b113['trans']) if b113['trans'] else ''
        H.append(f'<div class="caption">{bt.termify(html.escape(b113["orig"]), TERMS)}'
                 + (f'<span class="ctrans">{t113}</span>' if t113 else '') + '</div>')
        RENDER_LOG.append((113, 'caption'))
        H.append('<div class="caption">大智度论卷第一百'
                 '<span class="ctrans">《大智度论》第一百卷</span></div>')
        RENDER_LOG.append((114, 'caption'))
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
covered.add(113)
covered.add(114)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(115)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(115)), '有段落未落盘'
assert covered == set(range(115)), f'段落覆盖异常: 缺 {sorted(set(range(115)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
