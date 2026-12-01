#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十九 · 称扬品之余+嘱累品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
本卷为经论交替卷（称扬65之余 / 嘱累66），论中十五处设问皆为龙树自问自答，
以问卡呈现（build_58/71 先例），不立回合组；佛现神足见阿閦佛世界为经中故事区。
"""
import os, sys, re, html, importlib.util
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/79.md')
NOTES = os.path.join(ROOT, 'split/79.notes.md')
OUT = os.path.join(ROOT, 'study/79.html')

sys.argv = ['build_79.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

MARKS = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕㉖㉗㉘㉙㉚㉛㉜㉝㉞㉟㊱㊲㊳㊴㊵㊶㊷㊸㊹㊿'

# ---------------- 语义层：本卷五十五重推进 ----------------
CHAIN = [
    # —— 壹 经一：称扬品之余 ——
    ('二法魔不能坏', '“须菩提！菩萨摩诃萨',
     '菩萨成就二法魔不能坏：观一切法空、不舍一切众生；复有二法：所作如所言、为诸佛所念。'),
    ('诸天来护·为作归依', '“何以故？是菩萨摩诃萨行般若波',
     '如是行者诸天来亲近安慰：无护众生为作护、无归众生为作归、盲者为作眼。'),
    ('十方诸佛现前称扬', '“须菩提！亦如东方现在诸佛说法',
     '十方诸佛说法时亲自称扬其名——四方四维上下皆然；不断佛种行，是其所为难。'),
    ('何等菩萨佛自赞', '须菩提白佛言：“世尊！何等菩萨',
     '须菩提问：何等菩萨摩诃萨，诸佛说法时自赞叹称扬？'),
    ('阿鞞跋致·佛称扬', '佛告须菩提：“阿鞞跋致',
     '佛答：阿鞞跋致菩萨——如阿閦佛为菩萨时所行所学，诸菩萨亦如是学。'),
    ('未得忍·信解三门', '“复次，须菩提！有菩萨行般若波',
     '有菩萨信解一切法无生、空、虚诳不坚固——未得无生忍法，佛说法时亦欢喜称扬名姓。'),
    ('灭二乘地·当得受记', '“须菩提！若诸菩萨摩诃萨，诸佛',
     '诸佛说法时欢喜自赞叹者——灭声闻辟支佛地，当得受记、住阿鞞跋致。'),
    ('心明利·不疑不悔', '“复次，须菩提！若菩萨摩诃萨闻',
     '闻深般若其心明利不疑不悔，复于阿閦佛所广闻信解——但闻已得大利益，何况信解如说行。'),
    ('住如问答之难', '须菩提白佛言：“世尊！若佛说菩',
     '无所得法云何住萨婆若？佛答：住诸法如中；须菩提追难：除如更无法，谁住如中？谁说法？'),
    ('帝释叹·仰射空中', '释提桓因',
     '帝释叹：无住者、无得者、无说法者而心不惊没，是所为难；须菩提答：诸法空中谁惊谁没？——说法如仰射空中，箭去无碍。'),
    # —— 贰 论释一：释称扬品之余 ——
    ('日月二法兼用', '释曰：众会疑：“菩萨何因缘故得',
     '释二法缘起：但月湿坏、但日焦烂，日月和合物熟——悲与空二道兼用，空亦空故不妨怜愍。'),
    ('执金刚神守护', '诸神天轻贱妄语人，若菩萨不如所',
     '不如所说行则五种执金刚神舍离，恶鬼得便；不为诸佛所念则善根朽坏——如鱼子不为母念。'),
    ('见因知果·诸天授记', '答曰：诸天长寿，从过去诸佛闻',
     '诸天未得一切智，云何能与授记？——长寿从佛闻此行得记，今见菩萨如是行，见因知果故。'),
    ('如王称誉大将', '若菩萨能如是行甚深般若波罗蜜，',
     '十方诸佛说法时以此菩萨为喻；如国王称誉能破怨敌的大将——观毕竟空、破烦恼贼、不作证。'),
    ('恶王灭法·遗法赞叹', '答曰：佛经无量，佛涅槃后，诸恶',
     '何经中说二菩萨佛所赞？——佛涅槃后恶王焚经、深经持去，故于遗法中特为称扬。'),
    ('似无生忍行·故称希有', '答曰：是二菩萨未得无生忍法，而',
     '未得无生忍而能似无生忍法行，魔民不能坏故称希有；遍吉观音人皆知，此二人未知故称扬。'),
    ('阿閦佛世界清净行', '阿閦佛世界菩萨皆效阿閦佛，初发',
     '阿閦佛世界菩萨皆效阿閦佛，初发心来行清净不杂行——生彼者皆效其行。'),
    ('重问为一切菩萨', '答曰：佛初说大菩萨；后称说一切',
     '佛已先说何以更问？——初说大菩萨，后称一切菩萨从初发意乃至十地。'),
    ('不休不息为佛所赞', '如阿閦佛初发心时，行清净行，不',
     '如阿閦佛初发心行清净行不休不息乃至菩提——如是等菩萨佛所赞叹。'),
    ('未得忍·信解三解脱门', '复次，有菩萨未得无生法忍',
     '未得忍未入位而常思惟求实相——虚诳是无作门、空是空门、无生是无相门，佛称名赞叹。'),
    ('信根力胜·称名赞叹', '今以信根力胜故，佛亦称名赞叹，',
     '闻阿閦佛所行欲效之——此处得信力、彼得智慧力；但闻般若已得大利，何况如说行。'),
    ('如中住', '须菩提问佛：“一切法空相无所得',
     '一切法空相无所得，云何住萨婆若？——佛答如中住；如生灭住异不可得，谁住如中？'),
    ('帝释叹·般若甚深', '释提桓因欲取般若一定相，闻佛共',
     '帝释欲取般若定相，闻无相亦不可得——虽信毕竟空而欲求菩提精进不息，是为难。'),
    ('疑从何生·箭空无碍', '须菩提语帝释：“若诸法毕竟空、',
     '须菩提语帝释：诸法毕竟空，疑从何生？——空亦复空，仰射空中箭去无碍，势尽自堕非空尽。'),
    # —— 叁 经二：嘱累品 · 佛嘱累阿难 ——
    ('帝释自疑·佛印可', '尔时，释提桓因白佛言：“世尊！',
     '帝释问自答是否随顺法，佛印可；帝释叹须菩提所乐说皆空无相无作——行空时诸法不可得。'),
    ('天华散佛·八百比丘', '是会中诸三十三天',
     '三十三天以陀罗花散佛及僧；八百比丘起身以华散佛发愿：我等当行是无上行——二乘所不能行。'),
    ('佛微笑·放光遍照', '尔时，佛知诸比丘心行，便微笑',
     '佛知比丘心行而微笑放光——此八百比丘星宿劫中一时作佛，皆名散华。'),
    ('人中死·兜率天来', '佛告阿难：“若有善男子、善女人',
     '行深般若者人中死此间生、兜率天上来生此间；受持般若教菩萨道者——面从佛闻、从佛种善根。'),
    ('嘱累阿难·余经可忘', '“是故，阿难！我以般若波罗蜜嘱',
     '受持一切法除般若忘失，其过小小；失般若一句其过甚大——供养般若即供养三世诸佛。'),
    ('为他人说·自利利他', '“阿难！若善男子、善女人受持深',
     '受持读诵正忆念，复为他人广说令易解——疾得菩提；三世诸佛菩提皆从般若中生。'),
    ('三千罗汉·不如一句', '“阿难！汝为诸声闻人说法，令三',
     '令三千世界众生皆得阿罗汉犹未为我弟子事；以般若一句教菩萨则是我弟子事——半日乃至须臾亦胜。'),
    # —— 肆 经二：神足现世界与般若无量 ——
    ('现神足见阿閦世界', '说是般若波罗蜜品时，佛在四众',
     '佛现神足变化：大众皆见阿閦佛世界庄严；佛摄神足忽然不见——一切法不与眼作对，法法不相知。'),
    ('第一学·最上学', '“欲得诸波罗蜜，当学般若波罗蜜',
     '如是学名为第一学最上学微妙学——诸佛住是学中能以右手举三千世界，众生无觉知。'),
    ('般若无有量', '“阿难！若有人欲得般若波罗蜜边',
     '欲得般若边际如欲得虚空边际——名句字众有量，般若无有量：无尽故、离故。'),
    ('一切字门·陀罗尼门', '“阿难！是深般若波罗蜜则是一切',
     '深般若是一切字门，能入陀罗尼门得乐说辩才；般若是行者足——持陀罗尼则能持一切诸法。'),
    # —— 伍 论释二：释帝释问与二乘空行 ——
    ('帝释自筹量·求佛印可', '答曰：释提桓因非一切智人，虽得',
     '帝释非一切智人，虽得初道三毒未尽——自筹量所说或有错谬；且众中大德在坐，故求佛印可。'),
    ('三种慧·闻思修', '答曰：释提桓因虽非一切智人，常',
     '佛何以印可？——帝释常从佛闻、诵读力强；三种慧中闻思慧明了，能与修慧人问难。'),
    ('好乐说空·最为第一', '释提桓因白佛言：“世尊！须菩',
     '帝释赞须菩提好乐说空、善巧说空，于诸弟子中第一——所言皆趣空、无相、无作。'),
    ('空行百分不及一', '须菩提所行空行，欲比菩萨空行',
     '须菩提空行比菩萨空行百分不及一——除佛外菩萨空行胜于二乘：实相种种名，利钝深浅有别。'),
    ('器有量·非水有量', '答曰：佛此中自说：“除佛，诸声',
     '涅槃无量，何以言二乘有量？——智慧有分有量，非法性有量；如大水喻，器有量非水有量。'),
    ('空行为本·超二地', '佛分别是空行已，告释提桓因：“',
     '学般若空行不取空相故过于二地、得无生忍入菩萨位——具足佛法得一切种智，空行为根本。'),
    # —— 陆 论释三：释嘱累品 ——
    ('八百比丘同愿作佛', '“尔时，会中诸天，以天曼陀罗华',
     '八百比丘独取供佛——天华堕衣见色香甚妙，发心供养；世世同行同心，故一时作佛同一字。'),
    ('人道中来·苦能制乐', '“阿难！若有善男子能行是深般若',
     '行深般若者从人道、兜率天来——人道苦乐相制能行；三恶道罪苦、诸天着乐皆不能行。'),
    ('佛福田不虚·须了了行度', '答曰：以是事故，佛自答阿难：“',
     '从佛种善根必以三乘入涅槃不虚——但要了了行六度乃至一切种智，疾得佛道不久受生死苦。'),
    ('佛殷勤嘱累·为众生故', '答曰：诸佛为利益众生故出世，现',
     '佛无所贪何以殷勤嘱累？——第一利益众生无过般若；如大富长者偏以如意宝珠嘱累其子。'),
    ('失般若一句过太多', '除般若，虽有十二部经',
     '除般若外十二部经尽皆忘失其过尚少；失般若一句其过太多——深般若法藏是三世诸佛母。'),
    ('阿罗汉自度·般若教人作佛', '答曰：是事先虽答，今当更略说',
     '三千世界众生皆得阿罗汉自度其身不中作佛；说般若一句闻者得作佛——如种众果树不如种一如意树。'),
    ('金刚虽小胜众宝', '譬如金刚虽小，能胜一切宝，不得',
     '金刚虽小能胜一切宝——大乘一句虽少有大慈悲，广为众生、欲尽诸功德无有遗余。'),
    ('如幻如梦观阿閦会', '尔时，佛欲明了是事故引证；亦欲',
     '引证一切法空不着空法——肉眼天眼所见皆作法虚诳；慧眼法眼佛眼无相无为故不可见。'),
    ('般若相自离·从本不生', '阿难问：“般若波罗蜜云何无量',
     '般若云何无量？——相自离故从本不生不集，故不尽不灭；如香油瓶嘱累，为受持香油非惜瓶。'),
    ('出舌相证可信', '尔时，佛为人信受般若故，出舌相',
     '覆面舌相是不妄语相——从父母生身有此相，令众生信解般若，非以神通力所现。'),
    ('文字陀罗尼·一字入空', '复次，“阿难！是行深般若波罗蜜',
     '行深般若能入一切文字陀罗尼——因一字即入毕竟空；得诸陀罗尼已，一句义说之不尽。'),
    ('一门城喻', '又复，“阿难！般若是十方三世诸',
     '般若是十方三世诸佛妙法——如一门城，四方来者无异门入；般若波罗蜜是行者足。'),
    ('闻持有量·般若无量', '答曰：闻持陀罗尼，能持有数有量',
     '闻持陀罗尼能持有量法，外道亦有，久则忘失；从般若得陀罗尼广受持诸法终不忘失。'),
    ('实相种种名·如意珠喻', '答曰：诸法实相是般若，能种种利',
     '般若便是波罗蜜何以名陀罗尼？——实相种种利益众生，随义立名：如如意珠随前物色变名。'),
]
CHAIN_TOTAL = len(CHAIN)

# 本卷十五处设问皆为龙树自问自答，不立回合组——以问卡呈现
QCARD_ANCHORS = [
    '问曰：诸天未得一切智，云何能与',
    '问曰：何经中说二菩萨佛所赞叹',
    '问曰：如遍吉菩萨',
    '问曰：佛已先说，须菩提何以更问',
    '问曰：是菩萨已信解般若波罗蜜，',
    '问曰：释提桓因何以自疑所说，言',
    '问曰：佛何以可释提桓因说',
    '问曰：法空、众生空，复有何不尽',
    '问曰：涅槃是无量，何以言“二乘',
    '问曰：华供养佛及僧，是八百比丘',
    '问曰：佛亦名为宝，亦名为无上福',
    '问曰：佛无所贪，乃至一切种智、',
    '问曰：说法令三千大千世界众生尽',
    '问曰：以闻持陀罗尼',
    '问曰：般若便是波罗蜜，何以名为',
]
ROUND_GROUPS = []

# 问难（代他宗发难者）：授记之疑、大士不赞、空行较劣、嘱累贪惜之疑等
NANnan = {
    '问曰：诸天未得一切智，云何能与',
    '问曰：如遍吉菩萨',
    '问曰：法空、众生空，复有何不尽',
    '问曰：涅槃是无量，何以言“二乘',
    '问曰：佛亦名为宝，亦名为无上福',
    '问曰：佛无所贪，乃至一切种智、',
    '问曰：说法令三千大千世界众生尽',
    '问曰：以闻持陀罗尼',
}

# 故事区间：佛现神足、大众见阿閦佛世界（经中场景叙事）
STORIES = [('说是般若波罗蜜品时', '尔时，佛摄神足')]
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 136, f'段落数异常: {len(BLOCKS)}'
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
assert DIVJ == [3, 53], f'经标记异常: {DIVJ}'
assert DIVL == [18, 80], f'论标记异常: {DIVL}'
QCARD = {idx(a) for a in QCARD_ANCHORS}
assert len(QCARD) == len(QCARD_ANCHORS), '问卡锚点重复'
assert all(BLOCKS[i]['orig'].startswith('问曰：') for i in QCARD), '问卡块不以问曰起头'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块'
assert not (set(CHAIN_MAP) & set(DIVJ + DIVL)), '链锚不得落在分隔条块'

STORY_SET = set()
for sa, ea in STORIES:
    s, e = idx(sa), bt.find_sub(BLOCKS, ea)
    for x in range(s, e + 1):
        STORY_SET.add(x)

CAPTION = {0, 1, 2, 52, 135}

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
    is_nan = voice == 'q' and b['orig'].startswith(tuple(NANnan))
    kind = ' nan' if is_nan else ''
    vtag = '问难' if is_nan else VOICE[voice]
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b):
    o, t = clean(b)
    inner = bt.mark_inline(bt.termify(html.escape(o), TERMS))
    t = html.escape(t)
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
            o, t = clean(b)
            H.append(f'<div class="caption">{bt.termify(html.escape(o), TERMS)}'
                     + (f'<span class="ctrans">{html.escape(t)}</span>' if t else '') + '</div>')
            RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if i in STORY_SET:
            H.append(seg_block(b, 'story', no, lab, note)); RENDER_LOG.append((i, 'story')); continue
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

s0, s1, s2, s3, s4, s5 = 0, 18, 52, 73, 80, 100
assert s0 == 0 and s1 == DIVL[0] and s2 == 52 and s3 == 73
assert s4 == DIVL[1] and s5 == 100

SEC_BOUNDS = [(0, 17), (18, 51), (52, 72), (73, 79), (80, 99), (100, 135)]
SEC_STARTS = [a for a, _ in SEC_BOUNDS]
assert SEC_STARTS == sorted(SEC_STARTS), 'SEC_STARTS 非单调递增'
assert SEC_BOUNDS[-1][1] == 135
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'

SECTIONS = [
    ('壹', '卷首 · 经一：称扬品之余 · 二法魔不能坏', '经文 · 十四段',
     '佛答：菩萨成就二法魔不能坏——观一切法空、不舍一切众生；复有二法：所作如所言、为诸佛所念。'
     '如是行者诸天来护，十方诸佛说法时亲自称扬其名，如释迦牟尼称扬宝相、尸弃二菩萨。'
     '何等菩萨为佛所赞？——阿鞞跋致如阿閦佛所学者；乃至未得无生忍而信解无生、空、虚诳三门者，佛亦称名。'),
    ('贰', '论释一 · 日月兼用与阿閦佛行', zishu(*SEC_BOUNDS[1]) + ' · 问卡六',
     '龙树以日月喻二法：但月则湿坏，但日则焦烂，日月和合物熟——悲与空兼用，空亦空故不妨怜愍，'
     '不取众生相故不妨空。释诸天授记：见因知果；释佛称扬二菩萨：未得无生忍而能似无生忍行，故称希有。'
     '末释「住如」问答——帝释叹甚难：须菩提说法如仰射空中，箭去无碍。'),
    ('叁', '经二 · 嘱累品：佛嘱累阿难', '经文 · 十九段',
     '换题〈嘱累品〉。帝释问自答是否随顺法，佛印可；帝释叹须菩提所说皆空无相无作。'
     '佛告阿难：行般若者人中死此间生、兜率天上来生此间——面从佛闻。随之而来的是全经最重的一段：'
     '我以般若嘱累汝——除般若外诸法忘失其过小小，失般若一句其过甚大；供养般若即供养三世诸佛。'),
    ('肆', '经二 · 神足现世界与般若无量', '经文 · 七段',
     '佛现神足变化：大众皆见阿閦佛世界庄严，比丘僧围绕说法——佛摄神足，忽然不与眼作对；'
     '一切法不与眼作对，法法不相知不相见，如幻如梦。末说般若第一学最上学、般若无有量——'
     '无尽故无有量；佛出覆面舌相证「不虚诳」，般若是一切字门。'),
    ('伍', '论释二 · 释帝释问与二乘空行', zishu(*SEC_BOUNDS[4]) + ' · 问卡四',
     '龙树释帝释三重疑心：非一切智人犹有错谬、众中大德不敢问难、求佛印可令众信受。'
     '又释「须菩提空行百分不及一」：实相种种名，二乘得空有分有量、诸佛菩萨无分无量——'
     '器有量非水有量；声闻无慈悲度生心，故不得与菩萨等。'),
    ('陆', '论释三 · 释嘱累品', zishu(*SEC_BOUNDS[5]) + ' · 问卡八',
     '释八百比丘同愿作佛：世世共修集功德故一时作佛皆同一字；般若行人从人道、兜率天来。'
     '答三疑难：佛福田不虚何以还要常行般若？佛无所贪何以殷勤嘱累？三千罗汉何以不如一句教菩萨？'
     '——金刚虽小能胜众宝；末释般若一名辗转得名，如意珠随物变色。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十九 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">二法魔不能坏 — 日月兼用 — 佛称扬菩萨 — 嘱累阿难 — 三千罗汉不如一句 — 般若无量 — 一切字门</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十九：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 79
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十九</b>（称扬品之余 · 嘱累品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十九</b>，含两品余义：<b>称扬品之余</b>——菩萨成就「观一切法空、不舍一切众生」二法魔不能坏，十方诸佛说法时亲自称扬；<b>嘱累品</b>——佛现神足令大众见阿閦佛世界，随即将般若郑重嘱累阿难：除般若外诸法忘失其过小小，失般若一句其过甚大；三千大千世界众生尽得阿罗汉，不如以般若一句教菩萨。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>（佛、须菩提、帝释、阿难的现场）；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进——本卷十五处设问皆为龙树自问自答，已升级为问卡。<span class="fu-demo">复次</span>表示再补充一条理由，左侧<b>节点轨</b>标出全卷五十五重推进。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>缘 · 故事叙事</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 二法魔不能坏与日月喻（15 分钟）→ ② 佛称扬菩萨与阿閦佛行（15 分钟）→ ③ <b>嘱累阿难</b>：失一句其过甚大（20 分钟）→ ④ 神足现世界与「不与眼作对」（15 分钟）→ ⑤ 二乘空行有分有量（15 分钟）→ ⑥ 三千罗汉不如一句与如意珠喻（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">二法魔不能坏</div><div class="sub">观一切法空 · 不舍一切众生</div><div class="tap">点击展开</div></div>
    <div class="back">如日月相须：但月湿坏，但日焦烂。但有怜愍无智慧，没在「无众生而有众生」的颠倒中；但有空慧舍众生，则堕断灭。二事兼用——观空不着空故不妨悲，怜愍不取相故不妨空；再得「所作如所言、为诸佛所念」，魔便不能坏。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">佛以般若嘱累阿难</div><div class="sub">失一句其过甚大</div><div class="tap">点击展开</div></div>
    <div class="back">受持一切法除般若，忘失其过小小；失般若一句其过太多——深般若法藏是三世诸佛母。佛非贪惜：诸佛为利益众生出世，第一利益无过般若；如大富长者偏以如意宝珠殷勤嘱累——微妙难识，故最须守护。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三千罗汉不如一句</div><div class="sub">金刚虽小 · 能胜众宝</div><div class="tap">点击展开</div></div>
    <div class="back">三千大千世界众生一时皆得阿罗汉，自度其身不中作佛；以般若一句教菩萨，闻者得作佛——半日、一食顷乃至须臾，其福皆多。如种众果树不如种一如意树；金刚虽小，胜一切宝。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="但月则万物湿坏，但日则焦烂——但有悲无空，没在众生颠倒中；但有空舍悲，则堕断灭。空亦复空故不着空，不妨怜愍；怜愍不取众生相故，不妨空——二事兼用，如日月相须。"><b>问一</b>观一切法空与不舍一切众生，为何必须兼用？</div>
  <div class="qz" data-a="诸佛为利益众生故出世，第一利益众生无过般若，能尽诸苦；般若因语言文字章句可得其义，故以经卷殷勤嘱累——非贪惜，如富长者嘱如意宝珠：此宝无定色、微妙难识，最须守护。"><b>问二</b>佛无所贪，何以殷勤嘱累般若？</div>
  <div class="qz" data-a="闻持陀罗尼能持有数有量法，外道亦有，久则忘失；从般若得陀罗尼，广受持诸法终不忘失。般若是行者足——因一字即入毕竟空，得乐说辩才，一句义说之不尽。"><b>问三</b>「得般若故能持一切诸佛法」与闻持陀罗尼差别何在？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十</b>　〈无尽方便品〉。般若的无尽与方便力将正面展开——回向与受记的余义、六度如何在方便中转成无尽，深行区的下一站。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd79-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/79.md 双语对勘版与 split/79.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十九</div>',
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
SEC_SHORT = ['壹 二法魔不能坏·经', '贰 日月兼用与阿閦佛行', '叁 嘱累阿难·经',
             '肆 神足现世界与般若无量', '伍 释帝释问与二乘空行', '陆 释嘱累品']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(135)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(136)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(136)), '有段落未落盘'
assert covered == set(range(136)), f'段落覆盖异常: 缺 {sorted(set(range(136)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
out_html = ''.join(H)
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
