#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十二 · 大方便品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/82.md')
NOTES = os.path.join(ROOT, 'split/82.notes.md')
OUT = os.path.join(ROOT, 'study/82.html')

sys.argv = ['build_82.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十四重推进 ----------------
# 结构特例：经文一大段问答递进（一波三折），论释逐段拆解；经文「须菩提言」
# 合写问答段段首同构，多处链锚用段中语与加长锚点区分（前缀冲突先例：
# 4 字锚「时舍利弗」）；论中七处设问皆龙树自问自答的决疑 → 全部升级问卡、
# 不立回合组（build_71 / build_77 先例）。
CHAIN = [
    # —— 贰 经一 · 三问与九喻【经】——
    ('三问定基·无量劫种善根', '尔时，须菩提白佛言',
     '发心几时——无量亿阿僧祇劫；供养几佛——恒河沙诸佛；种何善根——六度无不具足。'),
    ('九喻·般若导五度', '“须菩提！譬如日月周行',
     '日月照四天下、转轮圣王待轮宝成名、无夫妇人易侵凌、军将铠仗难坏——般若护五度魔不能坏。'),
    ('轮宝导兵·自性空收束', '“譬如转轮圣王四种兵，轮宝在前导',
     '般若导五度到萨婆若中住而无所分别——诸波罗蜜性无所能作，自性空，虚诳如野马。'),
    # —— 叁 经二 · 空与行之辨——
    ('空与行之辨·本卷大问', '若一切法自性空，云何菩萨摩诃萨',
     '自性空云何行六度得菩提？佛答：世间心皆颠倒，我若不行方便力不能度众生——为众生故行六度。'),
    # —— 肆 经三 · 无差别与最上——
    ('无差别与最上·初轮', '若诸波罗蜜无差别相',
     '无差别相云何般若第一最上微妙？——无般若不得波罗蜜名字；种种色身到须弥山边皆同一色。'),
    ('实义无分别·再问', '若随实义无分别',
     '随实义无分别，云何最上？——但以世俗法故说六度；玉女宝于众女中第一最上最妙。'),
    # —— 伍 经四 · 不取不舍与三失——
    ('取一切善法住而不住', '佛以何意故说般若波罗蜜最上',
     '佛意：般若取一切善法到萨婆若中住——不住故。'),
    ('不取不舍·不念', '般若波罗蜜有法可取、可舍不',
     '不念色乃至不念菩提是名不取——以念故着三界，不念故无所著；不着故不住。'),
    ('三种取相之失', '“须菩提！若菩萨摩诃萨作是念',
     '着空失、住般若生五度之念失、演说「诸佛知诸法无受相」失——取相则退，退则不得受记。'),
    ('云何无失', '菩萨行般若波罗蜜，云何无是过失',
     '知诸法无所有不可取则无失；着「无所有」亦失——须菩提再问：般若远离般若耶？'),
    # —— 陆 经五 · 道与非道、习行——
    ('道与非道', '何等是菩萨摩诃萨道',
     '声闻辟支佛道非菩萨道，一切种智道是菩萨道；般若为大事故起，示是道非道。'),
    ('无生灭不妨行六度', '若般若波罗蜜无所生、无所灭',
     '般若无所生灭，云何行布施持戒？——念萨婆若而行，持是功德与众生共之回向菩提。'),
    ('习行·不合不散', '云何菩萨摩诃萨应习行六波罗蜜',
     '习行：观色不合不散乃至一切种智不合不散；色无所住乃至萨婆若无所住——以无所住法习行。'),
    ('庵罗果喻·经', '“须菩提！譬如士夫欲食庵罗果',
     '种其子随时溉灌，时节和合便有果实——欲得菩提当学六度，以六度摄取众生。'),
    # —— 柒 经六 · 诸佛所念与略广相——
    ('十方诸佛所念', '“是行般若波罗蜜菩萨',
     '行六度而诸法不可得故诸佛所念；诸佛不以色受想行识故念。'),
    ('多有所学·实无所学', '菩萨摩诃萨多有所学，实无所学',
     '所学诸法皆不可得——如是！如是！佛印可须菩提。'),
    ('略广相四门起', '佛所说法，若略、若广',
     '略广学六波罗蜜当知一切法略广相——知色如相乃至一切种智如相。'),
    ('略摄般若·收束', '是名菩萨摩诃萨略摄般若波罗蜜',
     '四门摄尽：初发意菩萨乃至十地皆应学是略摄般若。'),
    # —— 捌 论一 · 释三问与九喻——
    ('释三问', '释曰：须菩提闻菩萨摩诃萨',
     '无量劫或大罪覆心不见佛；供养诸佛未必种善根——深心为菩提行六度方名种善根。'),
    ('日月喻释', '佛可须菩提所说',
     '月阴日阳二气和合万物生长；众生虽有利智，不得般若照明尚不得二乘何况菩提。'),
    ('轮宝喻·健将器仗', '菩萨虽行种种诸余深法',
     '千子六宝不名转轮圣王，天遣金轮乃得名；增上慢人乃至菩萨旃陀罗所不能坏。'),
    ('川流之难·萨婆若即般若', '有人疑：诸波罗蜜各各有力',
     '川流应入海，何以言般若守护故得入萨婆若？——萨婆若即般若异名；右手便、左手不便。'),
    # —— 玖 论二 · 空与方便、无差别与最上——
    ('广明方便', '若一切法性空无所有',
     '方便者：金色身、三十二相、十力、大慈大悲具足，然后能教化众生必能信受。'),
    ('无差别而最尊', '若诸波罗蜜毕竟空故无差别',
     '无般若谁能知毕竟空？五度未入般若有差别，既入般若无差别——不得言何以独称般若为大。'),
    ('第一实义', '须菩提虽蒙开释',
     '先说未得圣道空，今说得圣道空——第一实义圣道最可信；佛以世俗语言说分别教化众生。'),
    ('善法至萨婆若', '须菩提问佛：“般若毕竟空',
     '般若功力最大如大军摧敌主将得功；不取萨婆若——以不取法故取。'),
    ('不念故不着不住', '须菩提从佛闻是已',
     '不念而善根增益——取相着心颠倒故不增长，如种谷秽草多；不取故不着，不着故不住。'),
    # —— 拾 论三 · 三失机理与清净行——
    ('三失机理', '答曰：上二失以着空',
     '着空失、着无性失、以悕望心行功德亦失——「能不着而能行」自以为真道仍是失。'),
    ('不说是色谁色', '此中更问：“如是，是清净般若',
     '不说是色、谁色——是色破色、谁色破人；性不能生性；般若力故诸法实性同至佛道。'),
    # —— 拾壹 论四 · 道与非道、习行——
    ('二乘非菩萨道', '须菩提闻佛种种因缘说般若最大',
     '同行空、同求涅槃而唯求自了故非道；萨婆若是菩萨道，因中说果。'),
    ('习行观合散', '菩萨云何应习六波罗蜜',
     '颠倒烦恼和合故合，正智慧观故散——本不合故亦无散；地住水水住风风住空，空无所住。'),
    ('庵罗果喻配平', '此中说譬喻：“树”是般若波罗蜜',
     '树是般若、果是菩提、水是五度——当学般若：不随他语、净佛国土、坐道场、转法轮。'),
    ('勇士入阵·诸佛所念', '“是菩萨为十方诸佛所念',
     '破贼而不被疮则为主所念；菩萨破烦恼贼具足六度而不着六度，为诸佛所念。'),
    # —— 拾贰 论五 · 略广相四门与略摄般若——
    ('知如如相', '云何菩萨知一切法略、广相',
     '如名诸法实相常住不坏——得如故总相别相了了知；凡夫时智慧眼病不能实知。'),
    ('如法性实际', '复次，知如、法性、实际故',
     '实际非际无相可取；法性无分无非分——入三解脱门住如等三实法，能知总相别相。'),
    ('略摄般若·结', '须菩提闻佛说如、法性、实际',
     '二指合散之难入破一异门——肉眼所见与牛羊无异；四门知略广相，是名略摄般若，一切菩萨所应学。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 问卡：论主自问自答七处（不立回合组，build_71 / build_77 先例） ----------------
QCARD_ANCHORS = [
    '问曰：五波罗蜜如诸川流',
    '问曰：若行诸善法亦能至萨婆若',
    '问曰：上二失因缘可尔',
    '问曰：若“如”，一相，无生相',
    '问曰：实法相者',
    '问曰：眼见二指有合散',
    '问曰：以少合故，名为合',
]
ROUND_GROUPS = []

# 问难（真疑难）：川流守护之难 / 但说般若故得至之难 / 空无相与总别相之难 / 二指合散之难
NANnan = {
    '问曰：五波罗蜜如诸川流',
    '问曰：若行诸善法亦能至萨婆若',
    '问曰：实法相者',
    '问曰：眼见二指有合散',
}

# 本卷无本生叙事（九喻、庵罗果喻皆经文譬喻，按经/论声部呈现）
STORIES = []
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 131, f'段落数异常: {len(BLOCKS)}'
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
assert DIVL == [49], f'论标记异常: {DIVL}'
QCARD = {idx(a) for a in QCARD_ANCHORS}
assert len(QCARD) == len(QCARD_ANCHORS), '问卡锚点重复'
assert not (QCARD & set(CHAIN_MAP)), '链锚不得落在问卡块'
assert not (set(CHAIN_MAP) & set(DIVJ + DIVL)), '链锚不得落在分隔条块'

CAPTION = {0, 130}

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

SEC_BOUNDS = [(0, 0), (1, 8), (9, 10), (11, 14), (15, 27),
              (28, 35), (36, 48), (49, 63), (64, 83), (84, 95), (96, 109), (110, 130)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 130
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert idx('若一切法自性空，云何菩萨摩诃萨') == 9
assert idx('释曰：须菩提闻菩萨摩诃萨') == 50
assert idx('问曰：眼见二指有合散') == 124

SECTIONS = [
    ('壹', '卷首 · 释大方便品第六十九', '题与译者',
     '本卷释〈大方便品〉。一线贯穿的论题是般若与方便力如何统摄五度：先以九喻明「般若导五度」，'
     '再辨「诸法自性空」与「行六度得佛果」如何相容，继而反复敲打「最上最妙」与「无差别」的'
     '表面矛盾，末收于「不取不舍、不念不住」与「略、广相」四门。'),
    ('贰', '经一 · 三问与九喻【经】', '经文 · 八段',
     '三问定基：发心几时（无量亿阿僧祇劫）、供养几佛（恒河沙诸佛）、种何善根（六度无不具足）。'
     '佛以九喻层层显「般若导五度」：日月照四天下、轮宝成转轮圣王之名、无夫妇人易侵凌、'
     '军将铠仗难坏、小王朝侍、众川入海、右手便左手不便、众流入海一味、轮宝导四种兵——'
     '末收：诸波罗蜜性无所能作，自性空，虚诳如野马。'),
    ('叁', '经二 · 空与行之辨', '经文 · 二段',
     '全卷大问：若一切法自性空，云何行六波罗蜜得菩提？佛答：世间心皆颠倒，「我若不行方便力，'
     '不能度脱众生生死」——为众生故舍内外物、不破戒、不瞋、不懈怠、不散乱、不离智慧。'
     '为众生而行，正是〈大方便品〉正意。'),
    ('肆', '经三 · 无差别与最上', '经文 · 四段',
     '两轮追问：诸波罗蜜无差别相，云何般若第一最上？——无般若不得波罗蜜名字；种种色身到'
     '须弥山边皆同一色。若随实义无分别，云何最上？——但以世俗法故说六度；玉女宝喻。'
     '佛意何在：般若取一切善法到萨婆若中住——不住故。'),
    ('伍', '经四 · 不取不舍与三种取相之失', '经文 · 十三段',
     '不取不舍之门：不念色乃至不念菩提是名不取——以念故着三界，不念故无所著；不着故不住。'
     '三种取相之失：着空失、住般若生五度之念失、演说「诸佛知无受相」失；云何无失——'
     '知诸法无所有不可取。须菩提追问「般若远离般若耶」，佛答不生色、不观常无常。'),
    ('陆', '经五 · 道与非道、习行', '经文 · 八段',
     '声闻辟支佛道非菩萨道，一切种智道是菩萨道；般若为大事故起，示是道非道。般若无所生灭'
     '不妨行六度——念萨婆若而行，回向菩提。习行：观色不合不散，以无所住法习行；'
     '庵罗果喻——种般若子，时节和合便得果实。'),
    ('柒', '经六 · 诸佛所念与略广相', '经文 · 十三段',
     '行六度而诸法不可得故为十方诸佛所念；诸佛不以色故念。菩萨多有所学实无所学。'
     '末门收束：略广学六波罗蜜当知一切法略广相——知如相、实际（无际）、法性（无分无非分）、'
     '不合不散四门；初发意乃至十地菩萨皆应学是略摄般若。'),
    ('捌', '论一 · 释三问与九喻', zishu(*SEC_BOUNDS[7]) + ' · 四节点 · 一问难',
     '释三问：无量劫或大罪覆心、供养诸佛未必种善根——深心为菩提行六度方名种善根；'
     '未断烦恼而胜断烦恼者，希有。释日月、轮宝、军将喻；川流之难——萨婆若即般若异名，'
     '入萨婆若即是入般若；右手便左手不便，导师在前余伴随逐。'),
    ('玖', '论二 · 空与方便、无差别与最上', zishu(*SEC_BOUNDS[8]) + ' · 五节点 · 一问难',
     '广明方便：金色身、三十二相、十力、大慈大悲具足方能教化。无差别而最尊：无般若谁能知'
     '毕竟空？未入般若有差别、既入般若无差别。第一实义圣道最可信；善法至萨婆若——般若功力'
     '最大如大军摧敌主将得功；不念而善根增益，如种谷秽草多则不长。'),
    ('拾', '论三 · 三失机理与清净行', zishu(*SEC_BOUNDS[9]) + ' · 二节点 · 一问卡',
     '三种取相之失的机理：着空、着无性、以悕望心行功德皆失——「能不着而能行」自以为真道'
     '仍是失。云何无失而行：不说是色、谁色——是色破色、谁色破人；性不能生性；'
     '般若力故诸法实性同至佛道。'),
    ('拾壹', '论四 · 道与非道、习行', zishu(*SEC_BOUNDS[10]) + ' · 四节点',
     '二乘非菩萨道：同行空、同求涅槃而唯求自了；萨婆若是菩萨道，因中说果。习行：颠倒烦恼'
     '和合故合、正智慧观故散——本不合故亦无散。庵罗果喻配平：树是般若、果是菩提、水是五度；'
     '勇士入阵破贼不被疮则为主所念。'),
    ('拾贰', '论五 · 略广相四门与略摄般若', zishu(*SEC_BOUNDS[11]) + ' · 三节点 · 四问卡',
     '知如如相——不生不灭不住异，得如故总相别相了了知；「如」毕竟无相，不妨知总别。'
     '实际非际、法性无分无非分；二指合散之难入破一异门——肉眼所见与牛羊无异。'
     '四门知略广相，是名略摄般若，一切菩萨所应学。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第八十二 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">大方便品 — 九喻导五度 — 空与行之辨 — 无差别与最上 — 不取不舍 — 略广相四门</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十二：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n'
                    '.sw-jing{background:var(--bronze)}\n</style>', 1)

HERE = 82
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十二</b>（大方便品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>《大智度论》卷八十二释〈大方便品〉。核心论题：<b>般若与方便力如何统摄五度</b>。先以九喻明「般若导五度」（离般若不得波罗蜜名字）；再辨「诸法自性空」与「行六度得佛果」如何相容（为众生故行方便）；继而反复敲打「最上最妙」与「无差别」的表面矛盾（世俗谛说、实义无别）；末收于「<b>不取不舍、不念不住</b>」的般若行相与「略、广相」四门。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>（须菩提与佛一波三折的问答现场）；朱色「论释」后是<b>龙树的义疏</b>，逐段拆解经文——本卷七处设问皆为龙树自问自答，已升级为问卡。<span class="fu-demo">复次</span>表示再补充一条理由，左侧<b>节点轨</b>标出全卷三十四重推进。</p>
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
    <p>① 经文三问与九喻连读（15 分钟）→ ② 空与行之辨：「我若不行方便力，不能度脱众生」（15 分钟）→ ③ 无差别与最上两轮追问（15 分钟）→ ④ 三种取相之失与「不取不舍」（20 分钟）→ ⑤ 论释川流之难、二指合散之难（15 分钟）→ ⑥ 略广相四门收束（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">离般若不得波罗蜜名</div><div class="sub">九喻导五度 · 轮宝成王名</div><div class="tap">点击展开</div></div>
    <div class="back">五度如日月所照、轮王所统、众川入海——离般若则但名善法，有量有尽；为般若所护，随到萨婆若。轮宝在前导而无所分别，诸波罗蜜自性空，如野马阳焰。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">自性空不妨行六度</div><div class="sub">我若不行方便力，不能度众生</div><div class="tap">点击展开</div></div>
    <div class="back">世间心皆颠倒，众生狂乱执着不解——菩萨知诸法毕竟空，为众生故舍内外物、不破戒、不瞋、不懈怠、不散乱、不离智慧。为众生而行，正是大方便。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不取不舍，不念不住</div><div class="sub">以念故着三界，不念故无所著</div><div class="tap">点击展开</div></div>
    <div class="back">着空、着无性、着「能不着」三者皆失般若；知诸法无所有不可取则无失。知如相、实际、法性、不合不散四门，即知一切法略广相——是名略摄般若。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="五度如众川入海、四种兵随轮宝——般若守护五度随到萨婆若。疑云：般若应如大海，何以反说五度入般若？答：萨婆若即般若异名，五度福德入般若即得清净，般若清净故得佛道，变名萨婆若。"><b>问一</b>「川流之难」怎么答的？</div>
  <div class="qz" data-a="实义中诸度无差别，「但以世俗法故」说有六度；无般若不得波罗蜜名字，因般若而得。最上最妙就世俗说，其实质是「取一切善法到萨婆若中住，不住故」——如须弥山边众色同一色。"><b>问二</b>「无差别」与「最上最妙」如何相容？</div>
  <div class="qz" data-a="肉眼所见与牛羊无异，不可信；三节皮肉具足为指，指无定法；一分合多分不合，不得言指合；指与分不异不一故即是无指——入破一异门，都无合散。自性无故即是无法，无法云何有合散。"><b>问三</b>「二指合散」之难如何破？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十三</b>　〈大方便品〉之余。方便力与般若的辨析继续推进：从「略摄般若」四门再广开，般若与方便、萨婆若与诸法的名相进一步细辨。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd82-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/82.md 双语对勘版与 split/82.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十二</div>',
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
SEC_SHORT = ['壹 卷首', '贰 经一·三问九喻', '叁 经二·空与行之辨', '肆 经三·无差别与最上',
             '伍 经四·不取不舍三失', '陆 经五·道与非道习行', '柒 经六·诸佛所念略广',
             '捌 论一·释三问九喻', '玖 论二·空与方便', '拾 论三·三失机理',
             '拾壹 论四·道非道习行', '拾贰 论五·略广四门']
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
assert not (set(range(131)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(131)), '有段落未落盘'
assert covered == set(range(131)), f'段落覆盖异常: 缺 {sorted(set(range(131)) - covered)}'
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
