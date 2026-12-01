#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十七 · 梦中不证品之余+同学品+等学品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
本卷为经论交替卷（梦中不证61之余 / 同学62 / 等学63），论中十一处设问皆为
龙树自问自答，以问卡呈现（build_58/71 先例），不立回合组。
"""
import os, sys, re, html, importlib.util
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/77.md')
NOTES = os.path.join(ROOT, 'split/77.notes.md')
OUT = os.path.join(ROOT, 'study/77.html')

sys.argv = ['build_77.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

MARKS = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕㉖㉗㉘㉙㉚㉛㉜㉝㉞㉟㊱㊲㊳㊴㊵㊶㊷㊸㊹㊿'

# ---------------- 语义层：本卷五十九重推进 ----------------
CHAIN = [
    # —— 壹 经一：般若相与垢净之难 ——
    ('般若相·如虚空', '尔时，须菩提白佛言：“世尊！',
     '问般若何相——佛答：如虚空相、无所有相；诸法相亦如是，离相空相故。'),
    ('垢净之难', '须菩提白佛言：“世尊！若一切法',
     '须菩提难：一切法离相空相，云何知众生垢净？离相空相中谁得菩提？'),
    ('垢恼本末·我所心', '佛告须菩提：“于汝意云何？是众',
     '佛答：众生长夜行我我所心故往来生死，是名为垢；无我所心则不复往来，是名为净。'),
    ('不行一切法·菩萨位', '须菩提白佛言：“世尊！若菩萨摩',
     '菩萨如是行即不行色受想行识、不行三乘法——无能降伏，所住处即菩萨位。'),
    # —— 贰 经一：福田校量与无生法忍 ——
    ('福田校量两番', '“须菩提！于汝意云何？若阎浮提',
     '阎浮提众生尽得人身成佛、教众生行三乘道，两番校量皆不如为众生说般若——般若不可尽故。'),
    ('到福田边·大智光明', '是菩萨摩诃萨不远离应萨婆若心',
     '不远离萨婆若心则到一切福田边；行般若时慈悲喜舍四无量心，大悲是大乘之本。'),
    ('不虚食国中施', '“以是故，须菩提！若菩萨摩诃萨',
     '欲不虚食国中施、示三乘道、拔三界狱，应常行般若；摩尼珠喻——失宝常忆，菩萨常念般若。'),
    ('一切念自空·云何不离念', '须菩提白佛言：“世尊！一切念性',
     '须菩提难：念性自离自空，云何说不离萨婆若念？佛答：诸法相常住，法住法位如实际。'),
    ('不增不减·与般若等', '须菩提白佛言：“世尊！若般若波',
     '云何与般若等得菩提？——如法性实际不增不减，般若非一非异故亦不增不减。'),
    ('不惊不没·阿鞞跋致', '“若菩萨闻如是般若波罗蜜相，不',
     '闻般若相不惊不没不畏不疑——当知是菩萨住阿鞞跋致地。'),
    ('十重问行·皆不也', '须菩提白佛言：“世尊！般若波罗',
     '空不行、离空不行、般若不行般若、离般若不行、五众不行、六度不行——佛十重皆答不也。'),
    ('无生法忍·受记', '“须菩提！是名菩萨摩诃萨无生法',
     '不见有法行般若、不见可行处、法不可得故不生——是名无生法忍，成就是忍即受菩提记。'),
    ('受记三问·皆不也', '须菩提白佛言：“世尊！诸法无生',
     '无生相中得记不？生相中得记不？非生非不生中得记不？——佛三答不也。'),
    ('慧眼见法得记不', '“世尊！诸菩萨摩诃萨云何知诸法',
     '云何知诸法得受记？佛反问：汝见有法得记不？——不见法、不得者、不得处。'),
    # —— 叁 论释一：释梦中不证品 ——
    ('闻者无厌足故更问', '复次，上闻种种赞般若是父是母',
     '般若第一微妙，闻者无厌足无满时，故更问；十住大菩萨犹未满足，何况小乘。'),
    ('垢净义·我我所本末空', '须菩提难：“若一切法离相、空相',
     '我毕竟无故我所虚诳，我所虚诳故因果展转皆虚诳——垢恼本末俱空。'),
    ('日出众冥·是名为净', '若因般若波罗蜜实智慧，观',
     '般若慧观五众无常苦空无我，我我所心灭则余烦恼灭、业因缘灭——如日出众冥皆除，是名为净。'),
    ('世间无能降伏', '“世尊！若菩萨能如是行，一切人',
     '世人着假名，菩萨行实法、于毕竟空尚不着——故人天阿修罗、声闻辟支佛皆不能及。'),
    ('福田校量·自行教化', '佛可其言而赞。佛欲以如是智慧',
     '自行般若亦能教化，是人于一切福田能到其边——从须陀洹乃至佛，唯般若不可尽。'),
    ('大悲是大乘之本', '言“无有余福德如菩萨摩诃萨力势',
     '行般若得诸法平等忍，虽行空亦能生四无量心；见众生趣死地如囚受戮，故能生大悲。'),
    ('贤圣默然即般若心', '若行般若波罗蜜心，若有所说，但',
     '佛敕弟子共住常行二事：贤圣默然即是般若心，说法即是说般若——从般若出还入般若。'),
    ('空中云何不离念', '尔时，须菩提闻是事，白佛言：“',
     '须菩提再难：空中菩萨萨婆若皆不可得，云何不离念？佛答：知法离自性、非佛所作。'),
    ('非一非异·无量无边', '此中佛自说因缘：“如：如等三法',
     '如、法性、实际即般若波罗蜜；非一非异故无量无边，空无相无作故不增不减。'),
    ('五众不能行', '先来略问行般若者，今问名字因缘',
     '五众从虚诳和合因缘生、不自在无住相，云何能行？六度诸助道法亦如是。'),
    ('谁当行·佛反问慧眼', '须菩提问佛：“世尊！假名字故，',
     '人不行、法亦不行，谁当行般若？佛反问：汝以慧眼见定有一法行般若不？——不见。'),
    ('无生忍义·世俗说', '佛语须菩提：“若菩萨于是法中通',
     '通达无疑住是法中名无生忍——五众假名菩萨得此法名行般若，世俗故说，非第一义。'),
    ('陆行乘船喻', '菩萨未得无生法忍，深着世间法',
     '未得忍用力艰难如陆行，得忍后甚易如乘船——故无生法忍为诸菩萨所贵。'),
    ('婆蹉梵志喻', '如一切法实无我，婆蹉梵志',
     '婆蹉问有我无我，佛默然不答——实无我而着心问、欲戏弄无我，故不答；受记之问亦尔。'),
    ('受记者空·疑难自息', '须菩提住三解脱门中，观法性，不',
     '观法性不见定有受记者——疑难自息；佛印可：般若相无所分别。'),
    # —— 肆 经二：同学品 ——
    ('不从小功德来', '尔时，释提桓因',
     '帝释白佛：闻深般若受持如说行、不杂余心心数法者，不从小功德来——佛印可。'),
    ('一发心便胜我', '尔时，有一比丘语释提桓因',
     '比丘激帝释：行般若者功德胜仁者！帝释答：一发心便胜我，何况书持读诵如说行。'),
    ('恶魔生狐疑', '“阿难！是菩萨摩诃萨习学是深般',
     '菩萨学深般若时三千世界恶魔生疑：当得菩提？当中道作证堕二乘？'),
    ('四类魔得其便', '佛言：“有菩萨摩诃萨先世闻是深',
     '先世闻不信心、闻时意疑、远离善知识、离般若受恶法——四类菩萨魔得其便。'),
    ('补尔所劫大庄严', '“复次，阿难！若未受记菩萨向得',
     '未受记菩萨向得记菩萨生恶心诤斗骂詈——起念几劫即补几劫大庄严，方能重续道业。'),
    ('相视如世尊·同学', '阿难白佛言：“世尊！菩萨、菩萨',
     '菩萨共住云何？佛答：相视当如世尊——是我真伴，共乘一船，彼学我学。'),
    # —— 伍 论释二：释同学品 ——
    ('帝释得道不生高心', '复次，是比丘闻帝释得声闻道',
     '帝释虽得声闻道，深念佛法不生高心——菩萨为一切众生回向佛道，故一发心便胜。'),
    ('魔作方便坏道心', '佛告阿难，可帝释所语；更叹行深',
     '魔是菩萨怨贼常求其便；菩萨懈怠则魔大欢喜——深行般若者魔大作方便。'),
    ('结恨不悔罪不可出', '佛答：“我法虽有出罪，若菩萨共',
     '斗诤结恨不即舍则罪不可出——怀恨故余福德不清净，不清净故无力灭罪。'),
    ('共乘一船·同学义', '“船”者，六波罗蜜；三界、三漏',
     '六度为船、三界三漏为水、彼岸佛道；同戒同见同道，是名菩萨同学。'),
    # —— 陆 经三：等学品 ——
    ('等法·内空乃至自相空', '须菩提白佛言：“世尊！何等是菩',
     '何等是菩萨等法？——内空乃至自相空；住是等法得阿耨多罗三藐三菩提。'),
    ('为色尽故学', '须菩提白佛言：“世尊！若菩萨摩诃萨为色尽',
     '为色尽离灭不生故学为学萨婆若——佛印可；色如乃至佛如不尽灭断，学如即学萨婆若。'),
    ('色如不尽灭断', '佛告须菩提：“于汝意云何？色如',
     '色如受想行识如乃至佛如——是如不作证、不灭不断，如是学如为学萨婆若。'),
    ('下劣不能作是学', '“须菩提！下劣之人不能作是学；',
     '如是学魔不能坏、直到不退转、得诸佛拥护——终不堕三恶道、不生边地栴陀罗家。'),
    ('一切法中得清净', '“须菩提！菩萨如是学，一切法中',
     '须菩提难：一切法本性清净，云何言得清净？佛答：于是法中心通达不没，即是般若。'),
    ('大地出宝喻', '“譬如大地，少所处出金银珍宝；',
     '大地少处出金银——众生少能学般若，多堕二乘；少人受行转轮王业，多受小王业。'),
    ('总摄诸波罗蜜', '“须菩提！菩萨摩诃萨如是学深般',
     '深般若总摄诸波罗蜜——如我见摄六十二见，如命根灭余根悉灭，诸度悉随从。'),
    ('校量供佛·般若有势力', '佛告须菩提：“若三千大千世界中',
     '三千世界众生一时成佛、尽形寿供养——不如学般若如说行，般若有势力故。'),
    ('直过二乘·不于中住', '“须菩提！菩萨摩诃萨若学深般若',
     '声闻辟支佛功德皆能得，但不于中住——以智观已直过，入菩萨位。'),
    # —— 柒 论释三：释等学品 ——
    ('二种等忍', '有二种等忍：上品末说众生等忍',
     '上品众生等忍、此品法等忍——如秤两头停等；内空等诸空于诸法中平等。'),
    ('如不尽灭断', '须菩提问：“如是学为学萨婆若',
     '如从本已来不集不和合，云何有尽？本来不生云何有灭？——尽离断但除颠倒，非究竟。'),
    ('尽诸学边', '若尽诸学边，是人无量福德、智慧',
     '尽诸学边则福德智慧具足，魔不能降伏、直到不退转、为诸佛守护。'),
    ('下劣三种念', '“下劣”者，名懈怠、放逸，不乐',
     '下劣人念：护我亲属何豫他事？众生无量度不可尽？一切法空复何所度？——邪见所摄。'),
    ('大人希有·直入法性', '或时有大人出世，筹量思惟诸法实',
     '大人筹量实相、破颠倒见、直入法性——为众生不知故生大悲，修集六度，是为希有。'),
    ('大人施心·不求利', '大人无欲，思惟筹量，离如是过罪',
     '大人但以施心施与他财不取价；小人市易求利乃与——菩萨头目髓脑施而无所依。'),
    ('随禅不随禅生', '以欲界多恶，生怜愍心故，生欲界',
     '欲界多恶生怜愍故生欲界中；虽行禅，以方便力命终不随禅生——免堕长寿天。'),
    ('不没名不疑', '佛可须菩提言，为说因缘：“若菩',
     '知法从本已来空清净，心不没不却——不没名不疑，通达不与空诤，是名般若。'),
    ('抑制诸烦恼故不生', '复次，“菩萨学是般若时，不生悭',
     '不生悭等心者——学般若抑制诸烦恼，虽未尽而无所能作，故言不生。'),
    ('无所得故不取相', '此中佛自说因缘：“菩萨行般若，',
     '行般若于一切法无所得——无所得故无有法可取相，直行中道集菩萨行。'),
    ('我见摄六十二见', '人以无明因缘故，空五众中生我见',
     '无明故空五众中生我见——如去不如去起断常二见，展转生六十二见；般若总摄诸度亦尔。'),
    ('三种说法·第三正行', '复次，佛告须菩提：“若菩萨作是',
     '初着心取相是邪行；次遮邪行未说正行；第三破邪着亦说实相——常住如法性实际中不诤。'),
]
CHAIN_TOTAL = len(CHAIN)

# 本卷十一处设问皆为龙树自问自答，不立回合组——以问卡呈现
QCARD_ANCHORS = [
    '问曰：上已种种说般若相，今何以',
    '问曰：须菩提上问“菩萨得无生忍',
    '问曰：是比丘何以语帝释：“善男',
    '问曰：阿难何以作是念言：“帝释',
    '问曰：帝释自有智，能问能答，何',
    '问曰：如佛所说“一切有为法，皆',
    '问曰：心中怀恨，云何可灭',
    '问曰：如先说“众生无量无边”',
    '问曰：菩萨为度恶人故，出现于世',
    '问曰：我见、诸见各有别相，云何',
    '问曰：作是念、不作是念，事已尽',
]
ROUND_GROUPS = []

# 问难：本卷设问皆论主自设，无代外宗发难
NANnan = set()

# 本卷无本生叙事
STORIES = []
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 188, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

def first_mark(o):
    for j, ch in enumerate(o):
        if ch in MARKS:
            return j
    return -1

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    fm = first_mark(BLOCKS[i]['orig'])
    assert not any(ch in MARKS for ch in anchor), f'锚点跨过角标: {anchor}'
    assert fm == -1 or fm >= len(anchor), f'锚点未停在首个角标前: {anchor} (角标位 {fm})'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL
DIVJ = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
DIVL = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert DIVJ == [3, 77, 124], f'经标记异常: {DIVJ}'
assert DIVL == [30, 95, 146], f'论标记异常: {DIVL}'
QCARD = {idx(a) for a in QCARD_ANCHORS}
assert len(QCARD) == len(QCARD_ANCHORS), '问卡锚点重复'
assert all(BLOCKS[i]['orig'].startswith('问曰：') for i in QCARD), '问卡块不以问曰起头'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块'
assert not (set(CHAIN_MAP) & set(DIVJ + DIVL)), '链锚不得落在分隔条块'

CAPTION = {0, 1, 2, 76, 123, 187}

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
    o, t = clean(b)
    inner = bt.mark_inline(bt.termify(html.escape(o), TERMS))
    t = html.escape(t)
    return ('<div class="qcard has-trans"><span class="qk">问</span>'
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
            o, t = clean(b)
            H.append(f'<div class="caption">{bt.termify(html.escape(o), TERMS)}'
                     + (f'<span class="ctrans">{html.escape(t)}</span>' if t else '') + '</div>')
            RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if jing_first and len(o0) <= 60 and no is None:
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

s0, s1, s2, s3, s4, s5, s6 = 0, 12, DIVL[0], 76, DIVL[1], 123, DIVL[2]
assert s0 == 0 and s1 == 12 and s2 == 30 and s3 == 76
assert s4 == 95 and s5 == 123 and s6 == 146

SEC_BOUNDS = [(0, 11), (12, 29), (30, 75), (76, 94), (95, 122), (123, 145), (146, 187)]
SEC_STARTS = [a for a, _ in SEC_BOUNDS]
assert SEC_STARTS == sorted(SEC_STARTS), 'SEC_STARTS 非单调递增'
assert SEC_BOUNDS[-1][1] == 187
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'

SECTIONS = [
    ('壹', '卷首 · 经一：般若相与垢净之难', '经文 · 十二段',
     '须菩提问般若何相，佛答如虚空相、无所有相；诸法相亦如是，一切法离相空相。'
     '须菩提即难：离相空相中，云何知垢净、云何得菩提？佛以众生长夜行我我所心答——'
     '往来生死故名垢，不往来即名净。'),
    ('贰', '经一 · 福田校量与无生法忍', '经文 · 十八段',
     '佛两番校量：阎浮提众生尽得人身成佛、教一切众生行三乘道，皆不如为众生说般若——'
     '般若不可尽故。继而须菩提十重问「是行般若不」，佛皆答不也；连问谁当行般若，'
     '佛反问慧眼见有法行般若不——不见不得，是名无生法忍，即此得受记。'),
    ('叁', '论释一 · 释梦中不证品', zishu(*SEC_BOUNDS[2]) + ' · 问卡二',
     '龙树先答「何以更问」：般若微妙，闻者无厌足；再释垢净本末——我我所虚诳故'
     '因果展转皆虚诳，般若慧观则日出众冥。又逐句释十重不也：五众和合不自在故不能行，'
     '无为法常住故不行；受记三问皆不也——婆蹉梵志问有我无我，佛默然不答，着心问故。'),
    ('肆', '经二 · 同学品：帝释赞与魔事', '经文 · 十七段',
     '换题〈同学品〉。帝释赞学般若者一发心便胜己，乃至胜无方便力的菩萨；'
     '阿难疑其自力，帝释言皆佛威神。佛敕阿难：学般若时恶魔生疑、放大火风；'
     '四类菩萨魔得其便——未受记向得记菩萨生恶心诤斗，须补尔所劫大庄严。'
     '菩萨共住，相视当如世尊。'),
    ('伍', '论释二 · 释同学品', zishu(*SEC_BOUNDS[4]) + ' · 问卡四',
     '龙树释帝释何以能说：帝释虽是声闻，所说甚深，皆是佛威神力。'
     '再释魔事：自恃名姓轻贱余人者增益魔宫；斗诤结恨不悔，罪不可出——'
     '虽作余福德皆不清净。末释「同学」：共乘一船，六度为船，三界三漏为水。'),
    ('陆', '经三 · 等学品：平等之法', '经文 · 二十一段',
     '换题〈等学品〉。须菩提问何等是菩萨等法，佛答内空乃至自相空——诸空于诸法中平等。'
     '学如为学萨婆若，如不尽灭断；如是学者魔不能坏、直到不退转。'
     '下劣之人不能作是学；般若总摄诸波罗蜜，如我见摄六十二见。'),
    ('柒', '论释三 · 释等学品', zishu(*SEC_BOUNDS[6]) + ' · 问卡四',
     '龙树释二种等忍——上品众生等忍、此品法等忍；释下劣人三种邪念与大人之行：'
     '大人无欲，直入法性，施不取报。又释不摄恶人：救溺自不能浮，二俱不免。'
     '末释三种说法：初着心取相是邪行，次遮邪行，第三破邪着亦说实相。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十七 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">般若相如虚空 — 垢净之本 — 无生法忍 — 婆蹉梵志 — 帝释赞同学 — 魔事诤斗 — 等法内空 — 尽诸学边</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十七：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 77
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十七</b>（梦中不证品之余 · 同学品 · 等学品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十七</b>，含三品余义：<b>梦中不证品之余</b>——般若相如虚空、垢净因我我所、无生法忍与受记；<b>同学品</b>——帝释赞学般若者、菩萨斗诤的魔事、菩萨共住相视如世尊；<b>等学品</b>——内空乃至自相空是菩萨「等法」，学如为学萨婆若，尽诸学边。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>（佛与须菩提、帝释、阿难的对话现场）；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进——本卷十一处设问皆为龙树自问自答，已升级为问卡。<span class="fu-demo">复次</span>表示再补充一条理由，左侧<b>节点轨</b>标出全卷五十九重推进。</p>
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
    <p>① 般若相与垢净之难（15 分钟）→ ② 十重问「是行般若不」与无生法忍（20 分钟）→ ③ 婆蹉梵志喻（5 分钟）→ ④ 同学品：魔事四类与补劫庄严（15 分钟）→ ⑤ 等学品：等法与尽诸学边（20 分钟）→ ⑥ 下劣三种念与大人之行（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">般若无相，诸法亦然</div><div class="sub">虚空相 · 无所有相</div><div class="tap">点击展开</div></div>
    <div class="back">般若相如虚空——无色相亦无非色相，以无所有为相；诸法究竟空、究竟离，故诸法相亦如般若相。十重问「是行般若不」佛皆答不也：空不行、离空不行、般若不行般若、五众六度皆不行——不见行者、行处、行法，是名无生法忍。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">垢净在一念我所</div><div class="sub">我我所虚诳 · 日出众冥</div><div class="tap">点击展开</div></div>
    <div class="back">众生长夜行我我所心，往来生死故名为垢；我毕竟无，我所即虚诳，我所虚诳故因果展转皆虚诳。般若慧观五众无常苦空，我我所心灭则烦恼灭、业灭、生死断——如日出众冥皆除，是名为净。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">菩萨同学·相视如世尊</div><div class="sub">共乘一船 · 同戒同见同道</div><div class="tap">点击展开</div></div>
    <div class="back">菩萨共住当相视如世尊——是我真伴，共乘一船，六度为船，三界三漏为水，同戒同见同道。若菩萨共斗结恨不悔，罪不可出，须补尔所劫大庄严；下劣与大人之别，就在能否如是学。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="众生长夜行我我所心故往来生死，是名为垢；般若慧观五众无常苦空无我，我我所心灭则余烦恼灭、业因缘灭、生死往来断——如日出众冥皆除，是名为净。"><b>问一</b>离相空相中，云何知众生垢净？</div>
  <div class="qz" data-a="空无有法故空不行般若；一切法空无相无作故离空更无法；法不自行故般若不行般若；一切法摄在般若中故离般若亦无行者；五众和合不自在、无为法常住不动——故皆答不也。不见有法行般若，是名无生法忍。"><b>问二</b>十重问「是行般若不」，佛为何皆答「不也」？</div>
  <div class="qz" data-a="随起恶心多少劫，若不舍一切种智，须补尔所劫大庄严。佛虽说出罪法，但斗诤结恨不即舍则不可出——怀恨故虽作余福德皆不清净，不清净故无力灭罪。"><b>问三</b>未受记菩萨向得记菩萨生恶心，为何须「补尔所劫大庄严」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十八</b>　〈愿乐品〉第六十四。帝释散华发愿、三问随喜福德——「不随喜者皆是魔眷属」；须菩提再问「是心如幻，云何能得菩提」，毕竟离与无分别之辩将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd77-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/77.md 双语对勘版与 split/77.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十七</div>',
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
SEC_SHORT = ['壹 般若相与垢净之难·经', '贰 福田校量与无生法忍·经', '叁 释梦中不证品',
             '肆 同学品·帝释赞与魔事', '伍 释同学品', '陆 等学品·平等之法', '柒 释等学品']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(187)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(188)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(188)), '有段落未落盘'
assert covered == set(range(188)), f'段落覆盖异常: 缺 {sorted(set(range(188)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
out_html = ''.join(H)
# div 配平检查（权威检查，未闭合/多余均须为 0）
class DivChecker(HTMLParser):
    def __init__(self):
        super().__init__(); self.depth = 0; self.extra = 0
    def handle_starttag(self, tag, attrs):
        if tag == 'div': self.depth += 1
    def handle_endtag(self, tag):
        if tag == 'div':
            if self.depth: self.depth -= 1
            else: self.extra += 1
_dc = DivChecker(); _dc.feed(out_html)
assert _dc.depth == 0 and _dc.extra == 0, f'div 配平异常: 未闭合 {_dc.depth} / 多余 {_dc.extra}'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print('渲染分类:', dict(KIND))
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds=0, qcards={len(QCARD)}, '
      f'chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
