#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第六十九 · 两不和合品之余 · 佛母品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/69.md')
NOTES = os.path.join(ROOT, 'split/69.notes.md')
OUT = os.path.join(ROOT, 'study/69.html')

sys.argv = ['build_69.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十五站 ----------------
CHAIN_TOTAL = 35
CHAIN = [
    # —— 壹 经一 · 两不和合清单 ——
    ('有信无信·两不和合', '“复次，须菩提！说法者有信',
     '说法者有信有善而听者无信破戒（反之亦然）——信心是师徒和合的第一因缘。'),
    ('能施与吝施', '“复次，须菩提！说法者能一切施',
     '一方能一切施、一方吝惜不舍——法与财两施，任何一边悭吝即不和合。'),
    ('易悟与闇钝', '“复次，须菩提！说法者易悟',
     '一易悟一闇钝、一知十二部经次第义一不知——根机与闻慧不称亦成魔事。'),
    ('六度方便·陀罗尼', '“复次，须菩提！说法者成就六波罗蜜',
     '六度有无、方便力有无、陀罗尼有无——三组对称的不和合。'),
    ('欲令书持·听者不欲', '“复次，须菩提！说法者欲令书',
     '师欲授而弟子不欲受、弟子欲学而师不欲说——意愿相违即魔事。'),
    ('呵三恶道·赞诸天', '“复次，须菩提！书是深般若波罗蜜，乃至正忆念时',
     '书持时或有人来：劝「尽苦入涅槃」、赞诸天禅乐劝取证果——软语亦是留难。'),
    ('一身多众·随我意', '“复次，须菩提！说法者一身无累',
     '一身无累与多将人众、随师意与不听随、为财与法——人事细节皆能坏般若。'),
    ('行路不同·五处不合', '“复次，须菩提！说法者欲至他方危命之处',
     '危命处、饥谷处、丰乐处、旷野怖、檀越缘——五组行路不和，小事坏大道。'),
    # —— 贰 论释一 · 师徒不和合的细账 ——
    ('四事供养·师不受', '弟子欲以四事供养师',
     '师少欲知足不受，或羞愧似如卖法；弟子自念贪衣食、德薄不消——好心亦成魔事。'),
    ('六度师与钝弟子', '复次，“师有六波罗蜜”者',
     '师嫌弟子罪钝不肯教化，弟子嫌师口说不行——互不知对方转身当成大事。'),
    ('同则和合·异则相轻', '复次，一切众生所行法',
     '所行同则和合；一离五盖一不离，便相轻相轻故不合——一切上法皆尔。'),
    ('行路险难·惜身命', '复次，师欲至他方，路经险难',
     '弟子惜身命：「我有身，然后求法」；饥饿谷贵无水处亦如是。'),
    ('师好心止弟子', '如是等种种因缘，师语弟子',
     '师好心劝阻「勿以财物丰乐故去」——不知正是坏般若波罗蜜因缘。'),
    ('师多檀越·弟子求法', '师多有知识檀越',
     '师乐着俗缘随时问讯，弟子但欲求法——「师贵俗缘，不贵于法」。'),
    # —— 叁 经二 · 恶魔作比丘形像 ——
    ('恶魔作比丘形', '“复次，须菩提！恶魔作比丘形像来',
     '魔作比丘形，言「我经是般若，汝先所闻非佛说」——未受记菩萨堕疑不书。'),
    ('似般若诸魔事', '“复次，须菩提！菩萨说是深般若波罗蜜时',
     '「似」六波罗蜜魔事起、声闻经、内空诸经——恶魔作比丘形方便与菩萨。'),
    ('魔作佛身·耗减萨婆若', '“复次，须菩提！恶魔作佛身金色丈光',
     '魔作佛身金色丈光、作佛身比丘僧、化作无数菩萨行六度——贪着即耗减一切智。'),
    ('阎浮提珍宝喻', '“复次，须菩提！善男子、善女人书是深般若波罗蜜',
     '阎浮提金银琉璃多难多贼——般若是佛法藏中妙宝，故多贼多留难。'),
    ('佛力与十方佛护', '“须菩提！若善男子、善女人能书是深般若波罗蜜',
     '魔事不起能具足万法，当知是佛力、十方诸佛力、阿鞞跋致菩萨所拥护。'),
    # —— 肆 论释二 · 似般若与耗减 ——
    ('魔作大沙门形', '释曰：魔作大沙门形',
     '重威德、多经卷、众弟子俱——呵毁先经种种自赞；钝根生邪见，利根未受记者生疑。'),
    ('魔劝先修福后用空', '或时魔语菩萨',
     '魔言「空何用？先行布施持戒修三十二相，坐道场时乃用空」——菩萨或信或疑，离般若。'),
    ('声闻经破菩萨道', '声闻、辟支佛经，无有慈悲',
     '无慈悲、不求佛道、但欲自度——虽是好事，破菩萨道，故名魔事。'),
    ('众会生疑·宝多贼故', '复次，众会生疑',
     '般若无上云何有人憎嫉？——阎浮提金银多怨多贼，不为瓦石生贼。'),
    ('魔是欲界贼主', '佛可须菩提所说',
     '魔是欲界主、世间生死根本，破坏好事；色界心柔软、无色无形，皆不能坏。'),
    # —— 伍 经三 · 佛母品 ——
    ('母恩喻·佛眼视般若', '佛告须菩提：“譬如母人有子',
     '百子护病母——般若能生诸佛、能与一切智、能示世间相，故诸佛常以佛眼视之。'),
    ('四问：云何生诸佛', '须菩提白佛言：“如世尊所说',
     '须菩提四问：云何生诸佛？云何示世间相？云何从般若生？云何说世间相？'),
    ('不示破坏生灭', '“须菩提！般若波罗蜜不示五众破',
     '不示破坏生灭垢净增减出入三世——空相不破不坏，相如是示。'),
    ('以法相知摄心乱心', '“复次，须菩提！佛知众生摄心、乱心',
     '有色无色有想无想、此间遍十方——摄心乱心佛如实知，以法相故知。'),
    ('如实知染心·二心不俱', '“复次，须菩提！佛因般若波罗蜜知众生染心',
     '染心如实相则无染心相——如实中心心数法不可得；无染心相中二心不俱。'),
    ('广心大心无量心', '“复次，须菩提！佛因般若波罗蜜，是众生广心',
     '心相不广不狭不增减不来去——心性无故谁作广狭；无量心无依止故。'),
    ('不可见心·五眼不见', '“复次，须菩提！佛因般若波罗蜜，众生不可见心',
     '众生心无相、五眼不能见——佛如实知无相，自相空故。'),
    # —— 陆 论释三 · 佛母之义与不可见心 ——
    ('佛何故护行般若者', '释曰：上说十方诸佛及大菩萨',
     '会中疑：诸佛寂灭无憎爱，何以拥护书持者？——般若是诸佛母，知恩故守护。'),
    ('佛心一·众生心无量', '是世界六道中三世众生',
     '须菩提疑怪：佛心一、众生心无量种，云何一时遍知？——故问佛云何知。'),
    ('六相知心·尽离灭断寂', '须菩提事事问',
     '初以诸法实相知摄心乱心；次以尽、无染、灭、断、寂、离六相——无常慧离染。'),
    ('不可见心·禅者妄见', '复次，佛以五眼观此心不可得',
     '坐禅人见心如清净珠中缕——破此虚妄；五眼作法虚诳，佛不信不用。'),
]

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('师徒之辩', [
        ('问曰：有人书、持、读、诵般若波罗蜜',
         '不信般若，云何能从受法？',
         '答：但欲求名故读诵广说，如佛弟子讲外道书；「不信」非都不信，是不能深心信乐。'),
        ('问曰：弟子法应供养师',
         '弟子应供养师，何以言「师不能施」？',
         '答：弟子念「师少物不能舍，何况舍身！虽赞说布施，是为欺诳」。'),
    ], '弟子欲以四事供养师'),
    ('作师之辩', [
        ('问曰：若弟子得陀罗尼',
         '弟子有陀罗尼而师无，何以为师？',
         '答：陀罗尼有种种——弟子能持诵不解义，师能为解说；师得闻持未得大悲，则轻贱弟子。'),
        ('问曰：弟子欲受持般若波罗蜜',
         '师欲与法，弟子何以不欲受？',
         '答：如先答，弟子见师有过故不受；或师欲教化而人邪见恶缘故不肯受教。'),
    ], '复次，一切众生所行法'),
    ('远国之辩', [
        ('问曰：若远国多难，何以自去',
         '远国多难，师何以自己要去？',
         '答：彼国生故服习其土；或彼有好师经书不惜身命——「我身自死则可，云何枉他」。'),
    ], '师多有知识檀越'),
    ('似般若之辩', [
        ('问曰：云何“似六波罗蜜”名魔事',
         '凭什么说「似六波罗蜜」是魔事？',
         '答：如相似般若中所说；复次，以着心行六波罗蜜，是名为「似」。'),
    ], '声闻、辟支佛经，无有慈悲'),
    ('见佛之辩', [
        ('问曰：若菩萨见佛身',
         '见佛身则信心清净，云何名魔事？',
         '答：一切烦恼取相皆是魔事；如未离欲人见天女迷闷而死——舍大价宝而取贱物，名「耗减」。'),
    ], '复次，众会生疑'),
    ('四问之辩', [
        ('问曰：须菩提问四种',
         '四问何以止答三事，不说「诸佛从般若生」？',
         '答：般若生诸佛与诸佛从般若生义无异——如「堕枝杀人」与「堕树杀人」。'),
    ], '问曰：如余经说'),
    ('世间之辩', [
        ('问曰：如余经说',
         '余经说五众破坏名世间，何以言「不示破坏」？',
         '答：彼是小乘事，此是大乘事；小乘多说无常令怖畏，大乘初便说法空——空相不破不坏。'),
    ], '是世界六道中三世众生'),
    ('知心之辩', [
        ('问曰：诸法实相毕竟空中',
         '毕竟空无分别心心数法，佛云何知其心？',
         '答：实相性亦不可得；佛过一切忆想分别安住实相，如实知一切众生心。'),
    ], '须菩提事事问'),
    ('不可见之辩', [
        ('问曰：若知心不可见',
         '心不可见，何以说「如实知不可见心」？',
         '答：坐禅人忆想见心如清净珠中缕——破此虚妄故言众生心自相空。'),
    ], '复次，佛以五眼观此心不可得'),
]

PREF_LEADS = {}
STORIES = []
CUES = ()
# 真疑难：标「问难」
NANnan = {
    '问曰：有人书、持、读、诵般若波罗蜜', '问曰：弟子法应供养师',
    '问曰：若弟子得陀罗尼', '问曰：弟子欲受持般若波罗蜜',
    '问曰：若远国多难，何以自去', '问曰：若菩萨见佛身',
    '问曰：如余经说', '问曰：诸法实相毕竟空中', '问曰：若知心不可见',
}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 135, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

CHAIN_MAP = {}
_chain_prev = -1
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    assert i > _chain_prev, f'链锚点非单调: {anchor} @ {i}'
    _chain_prev = i
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    e = gend if isinstance(gend, int) else idx(gend)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else e
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {s for s, _, _, _, _, _ in ROUND_SPANS
         if BLOCKS[s]['orig'].startswith('问曰：')}
assert len(QCARD) == 11, f'问卡数异常: {len(QCARD)}'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块上'

CAPTION = {0, 1, 2, 80}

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
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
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
        if o0.strip() == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0.strip() == '【论】':
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if jing_first and no is None and len(o0) <= 60 and '造' not in o0[:6]:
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

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].strip() == '【论】']
assert jing_mk == [3, 50, 81], f'经标记异常: {jing_mk}'
assert lun_mk == [24, 64, 104], f'论标记异常: {lun_mk}'
assert BLOCKS[80]['orig'].startswith('大智度论释佛母品第四十八')
assert BLOCKS[134]['orig'].strip() == '大智度论卷第六十九'

SEC_BOUNDS = [(0, 23), (24, 49), (50, 63), (64, 79), (80, 103), (104, 133)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 133
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert all(a < b2 for a, b2 in SEC_BOUNDS), '章节起点须单调递增'

SECTIONS = [
    ('壹', '卷首 · 两不和合品第四十七之余', '经一 · 二十段',
     '上卷说了懈堕、贵利养、头陀不合，本卷接着铺开一整张「师徒不合」的清单：'
     '信心有无、能施吝施、易悟闇钝、六度方便陀罗尼、欲令书持、赞天劝果、'
     '一身多众、为财与法……直到五种行路不和——魔事往往藏在这些小事里。'),
    ('贰', '论释一 · 师徒不和合的细账', zishu(*SEC_BOUNDS[1]) + ' · 五次问答',
     '龙树逐条作答：求名读诵非都不信；师不受供是少欲知足，弟子反疑卖法；'
     '师嫌弟子罪钝、弟子嫌师口说不行——互不知转身当成大事。末说师好心止弟子，'
     '不知正是坏般若因缘。'),
    ('叁', '经二 · 恶魔作比丘形像', '经二 · 十三段',
     '魔不再只作外障——它化作比丘、化作佛身金色丈光、化作无数菩萨行六度，'
     '说「我经是般若」。菩萨贪着即耗减萨婆若。佛以阎浮提珍宝多贼为喻：'
     '般若是妙宝，故多留难；能书持者，是佛力与十方诸佛所护。'),
    ('肆', '论释二 · 似般若与耗减', zishu(*SEC_BOUNDS[3]) + ' · 两回合攻防',
     '魔作大沙门形呵毁先经；更劝「先行布施持戒，坐道场时乃用空」。'
     '「似六波罗蜜」即着心行六度；见佛身亦是魔事——如人舍大价宝取贱金，'
     '故名耗减。末判魔是欲界贼主，唯它能坏好事。'),
    ('伍', '经三 · 佛母品第四十八', '经三 · 二十二段',
     '换题〈佛母品〉：百子护病母喻——般若能生诸佛，诸佛常以佛眼视之。'
     '须菩提四问云何生佛、云何示世间相；答以「不示破坏生灭」「以法相知摄心乱心」'
     '「染心如实相则无染心相」「不可见心五眼不见」——一路向空。'),
    ('陆', '论释三 · 佛母之义与不可见心', zishu(*SEC_BOUNDS[5]) + ' · 四次问答',
     '会中疑：诸佛寂灭无憎爱，何以护书持者？——般若是诸佛母，知恩故守护。'
     '小乘说无常、大乘初便说法空；佛过一切忆想分别安住实相故能知心；'
     '末破禅者「见心如珠中缕」之妄——五眼作法虚诳，佛不信不用。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷六十九 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第六十九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">两不和合品之余 — 师徒细账 — 恶魔作比丘形 — 佛母品 — 母恩喻 — 不可见心</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷六十九：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 69
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十九</b>（两不和合品之余 · 佛母品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z2 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>两件事：<b>两不和合（余义）</b>——师徒二人的信心、布施、根机、意愿、行路处处可能不合，不合即书持般若不得成，即是魔事；<b>佛母品</b>——般若能生诸佛，故诸佛如百子护母般常以佛眼视般若、护行般若者。</p>
  </div>
  <div class="icard">
    <h3>魔的三副面孔</h3>
    <p>本卷经文最警醒处：魔<b>作比丘形像</b>说「我经是般若」，<b>作佛身金色丈光</b>令菩萨贪着，<b>化作无数菩萨行六度</b>示现修行——三者都令「耗减萨婆若」。魔事未必狰狞，越是庄严相越要觉知。</p>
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
    <h3>本卷建议路线（45–75 分钟）</h3>
    <p>① 经一两不和合清单选读（10 分钟）→ ② 论一：师徒细账与「好心坏事」（15 分钟）→ ③ 经二魔作比丘形与佛身（15 分钟）→ ④ 「见佛身何以是魔事」之辩（10 分钟）→ ⑤ 佛母品母恩喻与不可见心（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">魔事藏在细节里</div><div class="sub">好心止弟子亦是坏般若</div><div class="tap">点击展开</div></div>
    <div class="back">师好心劝阻「勿以利养故去」、不受供养怕似卖法——动机是善，结果却断了弟子求法因缘。师徒和合不在事相完美，在二心同向般若；一切恶事不应计念。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">庄严相亦是魔</div><div class="sub">耗减萨婆若</div><div class="tap">点击展开</div></div>
    <div class="back">魔作比丘、佛身、行六度的菩萨——菩萨贪着即耗减一切智，如舍大价宝而取贱金。一切烦恼取相皆是魔事；般若妙宝故多贼，非为瓦石生贼。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若是诸佛母</div><div class="sub">百子护母 · 佛眼常视</div><div class="tap">点击展开</div></div>
    <div class="back">般若能生诸佛、能与一切智、能示世间相，故诸佛虽行寂灭相，知恩故常以佛眼视之、护书持者——如盗贼绕城，大人守护，小儿不觉。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="魔作佛妙形，菩萨心着，为好身故行道——如未离欲人见天女形迷闷而死；虽得少净心，却失实相智慧，如舍大价宝而取贱物，故名「耗减」。一切烦恼取相皆是魔事。"><b>问一</b>见佛身信心清净，为什么也是魔事？</div>
  <div class="qz" data-a="「般若生诸佛」与「诸佛从般若生」义无异——如「堕枝杀人」与「堕树杀人」事同不别答；一说作者、一说法，说一即摄二。"><b>问二</b>须菩提四问，佛何以止答三事？</div>
  <div class="qz" data-a="佛过一切忆想分别虚妄法，安住实相，故如实知一切众生心；众生心住虚妄法中故不能知他。知非以分别知——以尽、无染、灭、断、寂、离六相，毕竟空性亦不可得。"><b>问三</b>毕竟空中无分别，佛云何知众生摄心乱心？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十</b>　〈佛母品〉之余与〈问相品〉第四十九。佛母之义更进：般若时说法、般若处生法；新学菩萨云何问般若相——将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd69-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/69.md 双语对勘版与 split/69.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十九</div>',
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
    if k == len(SECTIONS) - 1:
        H.append('<div class="caption">大智度论卷第六十九'
                 '<span class="ctrans">《大智度论》第六十九卷</span></div>')
        RENDER_LOG.append((134, 'caption'))
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split(' · ')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(134)
import collections as _c
_cnt = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(135)) - set(_cnt)) and not [i for i, n in _cnt.items() if n > 1], \
    f'段落未覆盖或重复: {sorted(set(range(135)) - set(_cnt))}'
assert sorted(i for i, _ in RENDER_LOG) == list(range(135)), '有段落未落盘'
assert covered == set(range(135)), f'段落覆盖异常: 缺 {sorted(set(range(135)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)

# div 配平自检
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
_dc = DivChecker(); _dc.feed(out_html)
assert _dc.depth == 0 and _dc.extra == 0, f'div 配平异常: 未闭合{_dc.depth} 多余{_dc.extra}'

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
