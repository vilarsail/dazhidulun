#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十三 · 阿毗跋致品第五十五 / 转不转品第五十六(首) · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
本卷为经论交替卷；魔试菩萨诸回合（八大地狱／令悔舍／似道法／化多比丘／萨婆若空／
转不转）为嵌套攻防，立三组回合卡；论中十二处设问皆为龙树自问自答，以问卡呈现。
特例：链锚「执金刚神」仅 4 字——被上标 ㉞ 紧贴阻断，依先例（build_58「时舍利弗」）取短锚。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/73.md')
NOTES = os.path.join(ROOT, 'split/73.notes.md')
OUT = os.path.join(ROOT, 'study/73.html')

sys.argv = ['build_73.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十三重单元 ----------------
CHAIN = [
    ('行类相貌·如中无二', '须菩提白佛言：“世尊！以何等行',
     '以何行、类、相貌知不退转？——知凡夫地乃至佛地如相中无二无别，直过无疑；观一切法无行无类无相貌。'),
    ('于何法转·名不转', '菩萨于何等法转，名不转',
     '色乃至菩提性无，菩萨何所住？——转诸着心故名不转，非住一处名不转。'),
    ('不观外道·不生八难', '不观外道、沙门、婆罗门面类',
     '不观外道面类言语、不生疑、不著戒取、不求吉事不供余天；不生下贱家八难处、不受女身。'),
    ('常行十善·梦中亦然', '“复次，须菩提！菩萨摩诃萨常行',
     '具足行十善道四种，乃至梦中不行十恶——为利众生行六度，法施功德与众生共回向菩提。'),
    ('甚深法不疑·三业柔软', '于甚深法中，不疑、不悔',
     '不见有法可生疑处故不疑不悔；身口意业柔软，以慈三业成就，不与五盖俱。'),
    ('一心视地行·八万户虫', '出入去来、坐卧行住，常念一心',
     '举足下足视地而行，护众生避乱心；身无八万户虫，功德增益身心清净。'),
    ('身心清净·过二乘地', '云何菩萨摩诃萨得身清净',
     '增益善根灭心曲心邪，身心清净过声闻辟支佛地入菩萨位——不贵利养、不生悭贪等恶心。'),
    ('但观如·如平等故', '佛说义趣：若菩萨能具足五波罗蜜',
     '具足五度深入般若，不以下贱视凡夫二乘、不以高贵视佛地——以如入如，如平等故。'),
    ('毕竟空·舍而不住', '复次，略说是义：菩萨因诸法如',
     '因诸法如（毕竟空）舍一切世间事，亦不住毕竟空——闻无依止法心无疑悔。'),
    ('般若一味·壮夫喻', '譬如壮夫无病，所食之物',
     '般若力盛故，种种诸法皆与般若合为一味——如佛最上味相，苦食在口皆是上味。'),
    ('魔化八大地狱', '“复次，须菩提！若恶魔于',
     '授记者皆堕狱——菩萨念：阿鞞跋致不着一切法乃至不生小罪，如火中生水无有是处。'),
    ('令悔舍·不随他语', '“复次，须菩提！恶魔化作比丘被服',
     '汝先所闻皆非佛法、皆是文饰——菩萨不随他语，如阿罗汉现见实相魔不能转。'),
    ('似道法·知邪知正', '“复次，须菩提！恶魔作比丘身',
     '骨相等似道三界所系——菩萨欢喜：行似道不得果，何况菩提；如行路人知邪迳则知正道。'),
    ('化多比丘·心不没', '“是时恶魔知是菩萨心不没',
     '化多比丘住阿罗汉地以沮之——菩萨念：行六度不得菩提，无有是处。'),
    ('转不转·自相空入位', '于何法转名为不转',
     '于色相等相转故名不退转——自相空法入菩萨位得无生忍：不可得故不作，不作故不生。'),
    ('伪金·狗着师子皮', '若是菩萨闻是心动、瞋、疑',
     '伪金火烧磨打乃知非真；魔作佛身来说异法相亦不信——如狗着师子皮，闻声则知是狗。'),
    ('萨婆若空之试', '“复次，须菩提！恶魔到菩萨所',
     '魔言萨婆若与虚空等、汝唐受勤苦——菩萨以自相空庄严，与空庄严相称故答之。'),
    ('转故亦名不转·二谛', '不转故名阿鞞跋致，转故亦名',
     '佛二种答依二谛：转声闻辟支佛心直入菩萨位名转；入第一义诸法一相，无所转故亦名。'),
    ('不受禅果·为生受身', '若欲入初禅，第二、第三',
     '欲入四禅乃至灭定即得入，而不受诸禅果、不证二乘——为众生受身，随其所应利益之。'),
    ('居家受五欲·钳取火', '若在居家，以方便力',
     '以方便力受五欲布施众生——如以钳取火虽捉不烧；生富贵家财施劝行，如大地普润。'),
    ('执金刚神守护', '执金刚神',  # 4字短锚：被上标㉞紧贴阻断（先例 build_58「时舍利弗」）
     '受记已即有执金刚神王常随守护——若杀若缚若变作佛身说邪道，皆不能折伏。'),
    ('菩萨五根·上人', '常具足菩萨五根：信根',
     '信精进念定慧五根为圣者之眼——无五根即凡夫；一心不散乱行无上道，是名上人。'),
    ('不作咒术·行净命', '一心常念佛道；不作咒术',
     '不作咒术合药、不咒鬼神问吉凶——知诸法自相空故行净命。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 问卡：论主自问自答十二处 ----------------
QCARD_ANCHORS = [
    '问曰：上来处处说阿鞞跋致相', '问曰：是三事有何等异',
    '问曰：声闻人直趣涅槃，可不观他人', '问曰：须菩提初问行、相、类',
    '问曰：今说“不生疑”', '问曰：慈悲心外道亦有',
    '问曰：是菩萨未得佛道，未断诸烦恼', '问曰：恶魔何因缘故言',
    '问曰：经中说阿鞞跋致菩萨方便力', '问曰：若为金刚神王所守护者',
    '问曰：如《阿毗昙经》说', '问曰：余经中说：“善人身',
]
# 嵌套攻防：魔事之试（三组，回合自动接续）
ROUND_GROUPS = [
    ('魔事之试', [
        ('“复次，须菩提！若恶魔于',
         '化八大地狱：授记者堕狱？',
         '魔化地狱烧煮「授记菩萨」——菩萨念：阿鞞跋致不堕三恶道，终无是处。'),
        ('“复次，须菩提！恶魔化作比丘被服',
         '汝所闻皆是文饰，疾悔舍！',
         '魔令舍六度回向、许说「真佛法」——菩萨不随他语，如阿罗汉不信他语。'),
        ('“复次，须菩提！恶魔作比丘身',
         '六度是生死道，今身取苦证？',
         '魔说骨相等似道、呵生死苦——菩萨欢喜：知似道即知真道，知邪迳则知正道。'),
        ('“是时恶魔知菩萨欢喜',
         '恒河沙诸佛所行者亦不成佛？',
         '魔引无量菩萨面受佛教尚作阿罗汉——菩萨默然，心不没不惊。'),
        ('“是时恶魔知是菩萨心不没',
         '化多比丘住阿罗汉地以沮之',
         '魔化「久行今皆取阿罗汉」者——菩萨念：常不离六度诸功德不得菩提，无有是处。'),
    ], 85),
    ('萨婆若空之试', [
        ('“复次，须菩提！恶魔到菩萨所',
         '萨婆若与虚空等，汝唐受勤苦？',
         '魔言萨婆若空无所有、汝师诳汝——应念：正以自相空庄严，与空相称而答。'),
    ], 108),
    ('转不转之辩', [
        ('不转故名阿鞞跋致，转故亦名',
         '不转故名阿鞞跋致，转故亦名？',
         '佛二种答依二谛：转声闻辟支佛心直入菩萨位名转；入第一义一相，无所转故亦名。'),
    ], 110),
]

# 问难（代他宗发难者）：代魔、真疑难、毗昙之难
NANnan = {
    '问曰：恶魔何因缘故言',
    '问曰：是菩萨未得佛道，未断诸烦恼',
    '问曰：如《阿毗昙经》说',
}

STORIES = []
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 151, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 39, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

DIVJ = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
DIVL = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert DIVJ == [3, 73, 104], f'经标记异常: {DIVJ}'
assert DIVL == [25, 85, 117], f'论标记异常: {DIVL}'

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
assert not (QCARD & {r[0] for r in ROUND_SPANS}), '问卡不得落在回合首块'

CAPTION = {0, 1, 2, 103, 150}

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
    jing_first = False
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
            if jing_first and len(b['orig'].rstrip('◎')) <= 60 and no is None:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            jing_first = False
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

s0, s1, s2, s3 = 0, DIVL[0], DIVJ[1], DIVL[1]
s4, s5 = 103, DIVL[2]
assert s0 == 0 and s1 == 25 and s2 == 73 and s3 == 85 and s4 == 103 and s5 == 117

SEC_BOUNDS = [(0, 24), (25, 72), (73, 84), (85, 102), (103, 116), (117, 150)]
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert SEC_BOUNDS[-1][1] == 150

SECTIONS = [
    ('壹', '卷首 · 阿毗跋致品【经】', '经文 · 二十一段',
     '须菩提问以何行、类、相貌知不退转——佛历举二十余相：知诸地如中无二、不观外道、'
     '梦中不行十恶、身心清净、不与五盖俱、视地而行、身无八万户虫。'),
    ('贰', '论释一 · 释不退转相', zishu(*SEC_BOUNDS[1]) + ' · 论释',
     '受记如得印信心无复疑；行类相貌三事之别；佛义趣在「以如入如，如平等故」——'
     '毕竟空舍世间而不住空；二种不疑之别；末以壮夫无病、煮石蜜喻般若一味。'),
    ('叁', '经二 · 魔事试心', '经文 · 十二段',
     '魔化作八大地狱、比丘、似道法，处处沮坏：授记者堕狱、汝所闻皆文饰、六度是生死道、'
     '化多比丘住阿罗汉地——菩萨心不动不疑，反生欢喜：知似道即知真道。'),
    ('肆', '论释二 · 释魔事', zishu(*SEC_BOUNDS[3]) + ' · 论释',
     '魔未了了知故种种验试；伪金火烧磨打乃知非真；自现前知实相故魔作佛身亦不信——'
     '如狗着师子皮，闻声则知是狗；大人不与魔诤，默然而魔自败。'),
    ('伍', '转不转品 · 经三', '经文 · 十三段',
     '魔言萨婆若与虚空等，汝唐受勤苦——应念：正以空故起大誓庄严。不转故名阿鞞跋致，'
     '转故亦名；不受诸禅果、居家方便受五欲、执金刚神守护、具足五根、不作咒术行净命。'),
    ('陆', '论释三 · 释转不转', zishu(*SEC_BOUNDS[5]) + ' · 论释',
     '二种答依二谛：转声闻心入菩萨位名转，入第一义一相无所转。方便受五欲如钳取火；'
     '生富贵家如大地普润；菩萨五根二种别——舍利弗在佛侧犹不见大菩萨会。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十三 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">阿鞞跋致行类相貌 — 以如入如 — 魔事试心 — 知邪迳知正道 — 转不转 — 二谛 — 净命</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十三：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 73
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十三</b>（阿毗跋致品 · 转不转品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十三</b>，释〈阿毗跋致品〉第五十五并〈转不转品〉开头。核心问题：<b>不退转菩萨长什么样？</b>佛历举二十余相——身心清净、不与五盖俱、梦不行恶、不随他语；而魔以地狱、似道、虚空调言处处试之。<b>魔事正是试金石</b>：知似道即知真道。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进——本卷十二处设问皆为龙树自问自答，已升级为问卡。<b>魔试菩萨</b>的五个回合与「萨婆若空」「转不转」之辩，以紫边回合卡呈现。</p>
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
    <p>① 行类相貌诸相通读（15 分钟）→ ② 精读「以如入如」与「毕竟空舍而不住」（15 分钟）→ ③ <b>魔事之试五回合</b>（20 分钟）→ ④ 伪金与狗着师子皮二喻（10 分钟）→ ⑤ 转不转之辩与居家受五欲（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">如中无二，直过无疑</div><div class="sub">凡夫地乃至佛地一如</div><div class="tap">点击展开</div></div>
    <div class="back">知凡夫地乃至佛地如相中无二无别，直过无疑——不以凡夫二乘为下贱、不以佛地为高贵，以如入如，如平等故。诸历举相，皆是毕竟空的行果。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">魔事是试金石</div><div class="sub">知似道即知真道</div><div class="tap">点击展开</div></div>
    <div class="back">伪金经火烧磨打乃知非真；菩萨自现前知实相，魔作佛身说异法相亦不信——如狗着师子皮，闻声则知是狗。闻似道法反生欢喜：知邪迳则知正道。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">转与不转俱名不退</div><div class="sub">二谛分别 · 一相无转</div><div class="tap">点击展开</div></div>
    <div class="back">世谛中转声闻辟支佛心直入菩萨位，故名转；第一义中诸法一相，尚无一乘定相何况三乘，无所转故亦名不转。不贵一切法，得失之心清净不动。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="不矛盾：初问众生未着相故或说有相；后众生着阿鞞跋致相欲从凡夫入此位，佛说一切无行无类无相貌以破着——历举诸相是毕竟空行果，非于空外别有一相可得。"><b>问一</b>「无行、无类、无相貌」与历举诸相矛盾吗？</div>
  <div class="qz" data-a="魔化八大地狱，言「授记菩萨皆堕狱、汝若受记即受地狱记」——菩萨念：阿鞞跋致得诸法实相不着一切法，乃至不生小罪何况三恶道罪；如火中有水、水中生火，无有是处。"><b>问二</b>魔化作八大地狱说什么？菩萨何以不动？</div>
  <div class="qz" data-a="佛依二谛二种答：菩萨转声闻、辟支佛心直入菩萨位，是名「转」；入第一义诸法一相无相，尚无一乘定相何况三乘，则无所转——无所转故，转故亦名不转。"><b>问三</b>为什么「转故亦名阿鞞跋致」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十四</b>　〈转不转品〉之余。阿鞞跋致的验相与灯喻将继续：菩萨欲得阿鞞跋致当学般若波罗蜜——如灯虽假膏火而照用不灭，法身之义渐渐光明。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd73-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/73.md 双语对勘版与 split/73.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十三</div>',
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
SEC_SHORT = ['壹 阿毗跋致品·经', '贰 论释·释不退转相', '叁 经·魔事试心', '肆 论释·释魔事',
             '伍 转不转品·经', '陆 论释·释转不转']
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
assert not (set(range(151)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(151)), '有段落未落盘'
assert covered == set(range(151)), f'段落覆盖异常: 缺 {sorted(set(range(151)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}({len(ROUND_GROUPS)}组), '
      f'qcards={len(QCARD)}, chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
