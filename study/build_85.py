#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十五 · 道树品 + 菩萨行品 + 种善根品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / lemma-card / v-jing / jing_next 持久到下一个【论】（build_55 先例）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/85.md')
NOTES = os.path.join(ROOT, 'split/85.notes.md')
OUT = os.path.join(ROOT, 'study/85.html')

sys.argv = ['build_85.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十五重推进 ----------------
CHAIN = [
    ('不得众生而求菩提', '须菩提白佛言：“世尊！', 2,
     '不得众生，而为众生求阿耨多罗三藐三菩提——般若甚深，如于虚空种树。'),
    ('种树喻·叶华果三益', '“须菩提！譬如人种树', 3,
     '不识树相而溉灌成树——菩萨亦尔：叶益离三恶道、华益生人天、果益三乘圣果。'),
    ('无所得而度众生', '“是菩萨摩诃萨不得众生', 5,
     '不得众生实法而度众生离我颠倒——我所为众生，其心如虚空。'),
    ('菩萨如佛', '“世尊！当知是菩萨为如', 6,
     '因菩萨故断地狱畜生种——须菩提叹：是菩萨为如佛；佛印可：实如佛。'),
    ('学如·递进链', '“菩萨学如般若波罗蜜', 8,
     '学如般若则学一切法如，得一切种智，能转法轮——学一切法如的递进链。'),
    ('初发意·福校量', '“世尊！是初发意菩萨', 10,
     '初发意菩萨为众生求菩提得几所福？——胜三千世界声闻辟支佛，向佛道又百千万倍胜之。'),
    ('初发心应念一切种智', '“世尊！初发心菩萨摩诃', 14,
     '初发心当念何法？——念一切种智；一切种智无法，色等亦无法。'),
    ('诸法无自性', '“世尊！何因缘故一切种', 17,
     '何以一切法无自性？——诸法和合生故无自性；无自性是名无法。'),
    ('无性·方便力能行', '“世尊！若一切法无性', 19,
     '既一切法无性，凭什么行六度净佛国？——知无性而能行，正是方便力。'),
    ('二谛·世谛说有无', '“世尊！诸法、诸法性离', 22,
     '诸法性离，云何离法中说离？——以世谛说若有若无，非第一义；世谛如即第一义谛如。'),
    ('释叹深·树喻从薄转厚', '释曰：须菩提从佛闻', 26,
     '闻无所得即是得，叹未曾有；树喻释：叶华果从薄转厚，荫众生离热苦。'),
    ('如·一体异名', '复次，得诸法“如”故', 29,
     '得诸法如故名如来乃至须陀洹；如在佛亦在菩萨，一相故——离如更无法不入如。'),
    ('学如具足·诸根宿命', '如是，须菩提！菩萨应学', 33,
     '学如般若具足一切法如；分别诸根、宿命知业、愿智具足、三世慧净。'),
    ('宿命通·知业说法', '欲知无数劫业因缘', 36,
     '欲知无数劫业因缘要得宿命通；知过去罪业故众生不畏，能受菩萨道。'),
    ('如说行·应当作礼', '须菩提闻是菩萨功德甚多', 38,
     '菩萨能如说行般若，一切世间天人阿修罗应当作礼——引出初发意福校量。'),
    ('甚深非初学所得', '尔时，须菩提知是甚深般', 39,
     '甚深般若无忆想非初学所得——故问初发心菩萨应念何等法。'),
    ('一切种智·无法何所缘', '“世尊！是一切种智，为', 42,
     '一切种智为有法无法？何缘何行何相？——无法缘，念为增上、寂灭为行、无相为相。'),
    ('无所有般若·方便集福', '须菩提问：“初发心菩萨', 47,
     '知诸法无性而能净佛世界成就众生——有无二法一时行，毕竟空集诸福德。'),
    ('谁知无所有·二谛答', '须菩提意：“若诸法都是', 51,
     '若诸法都无所有，谁知无所有？——世俗故为众生说若有若无；五受众著有故令知清净。'),
    ('何等是菩萨行', '“世尊！世尊说菩萨行', 57,
     '为阿耨多罗三藐三菩提行；于色乃至有为无为性，行空而不作二。'),
    ('何义名佛·四义递进', '“世尊！世尊说言佛', 60,
     '知实义、得实相、通达实义、如实知一切法——四义递进故名佛；菩提义即空如法性实际。'),
    ('无得无失·无增无减', '“世尊！若菩萨摩诃萨为', 63,
     '行六度于诸法何得何失？——无得无失、无增无减、无净无垢。'),
    ('行不二法·善根增益', '不以二法故，行檀波罗蜜', 65,
     '不以二法行六度；行不二法故善根增益——凡夫依二法故不得。'),
    ('不为善根故行般若', '“世尊！菩萨摩诃萨为善', 67,
     '为善根故行般若？——不也；不为善不为不善，为办事故行。'),
    ('三事得一切种智', '须菩提言：“世尊！云何菩萨', 68,
     '云何供养诸佛种善根得真知识能得一切种智？——从闻经到陀罗尼。'),
    ('般若与菩萨行·共相摄', '释曰：上品中须菩提问佛', 71,
     '般若摄一切法，般若即是菩萨行——遍知实相名般若，一切菩萨道名菩萨行，名字异而实同。'),
    ('佛义四释·菩提诸师说', '须菩提闻是菩萨行已，欢喜问', 75,
     '知诸法实义故名佛——阿罗汉辟支佛何以不名佛？烦恼习覆故；菩提诸师异说尽智无生智。'),
    ('增益善根·不二法', '此中，须菩提问佛菩提相', 89,
     '菩提毕竟空不坏相，菩萨行六度增益何等善根？——行不二法，从初发意乃至后心无有错谬。'),
    ('读经得陀罗尼·深心清净', '须菩提言：“云何菩萨虽', 95,
     '从闻持十二部经得陀罗尼；深心清净故能教化众生，为善根所护不离善知识。'),
    ('病人求医·三事喻', '如是菩萨应供养诸佛、种', 104,
     '如病人应求良医药草——佛为良医，善根为药草，善知识为看病人。'),
    ('粗问·三事不具', '“世尊！菩萨摩诃萨若不', 107,
     '不供养诸佛不种善根不得真知识，当得萨婆若不？——佛答：三事具足尚难得，何况不具。'),
    ('六度·应萨婆若念', '“世尊！何等是方便力', 109,
     '从初发意行六度应萨婆若念：观一切法自相空、无生、无定相、无所转，不受果报。'),
    ('毕竟空·世谛有福', '须菩提问：“以毕竟空中', 117,
     '毕竟空中无福非福，何以但以福德得？——世谛中有福故得；如乞食道人诃饿狗：家家求食尚不能得，何况卧而望得。'),
    ('离方便故·无作实相', '“方便”者，所谓般若波', 120,
     '虽见佛色身不以慧眼见法身、虽种善根而不具足——离方便故；观施受心无所有即入实相。'),
    ('深实行檀·余度亦尔', '菩萨布施众生有量有限', 123,
     '我先世不行深福德今不能广施——当深实多行檀波罗蜜；无方便者虽供养尚不得，何况不供养。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('如佛之辩', [
        ('问曰：若以同“如”故名',
         '畜生中亦有「如」，何以不名如佛？',
         '答：畜生虽亦有如，因缘未发故——不能利益众生、不能行如至萨婆若。'),
    ], 33),
    ('初发心念之辩', [
        ('问曰：佛何以答言“念一',
         '何以独教初发心念一切种智？',
         '答：初发意未得深慧，舍五欲杂乐——系心一缘胜妙，如乘马者始学当系一缘。'),
        ('问曰：皆是毕竟空',
         '毕竟空法平等，念何以独言「增上」？',
         '答：诸法各各有力——佛得一切种智不复更求，念为增上、寂灭为行。'),
    ], 45),
    ('佛与菩提之辩', [
        ('问曰：若般若波罗蜜中摄',
         '般若摄一切法又即是菩萨行，何以更问？',
         '答：一切菩萨道名菩萨行，遍知实相智慧名般若——名字异而实同。'),
        ('问曰：若尔者，阿罗汉',
         '阿罗汉辟支佛亦知实义，何故不名佛？',
         '答：以烦恼习所覆，于凡夫为实、于佛不为实；不能得一切种智故。'),
        ('问曰：“知诸法实义”、',
         '佛义四句有何差别？',
         '答：有人言义无异名字异；有人言有差别——如实知一切法总摄三事。'),
    ], 80),
    ('不为善根之辩', [
        ('问曰：“不为不善根故行',
         '不为不善根可尔，云何「不为善根」故行？',
         '答：佛意贵阿耨多罗三藐三菩提故——虽行善根为办事故行，不以为贵。'),
        ('问曰：若菩萨有无碍智',
         '菩萨有无碍智，与佛何异？',
         '答：无碍有二种——真无碍与名字无碍；此中除佛，余者随所得。'),
    ], 100),
    ('粗问之辩', [
        ('问曰：须菩提何以故作是',
         '须菩提何以作是「粗问」？',
         '答：毕竟空中种善根不种善根等无异——故疑可不供养诸佛而得萨婆若。'),
    ], 117),
]

PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：若以同“如”故名', '问曰：皆是毕竟空',
          '问曰：若尔者，阿罗汉', '问曰：“不为不善根故行',
          '问曰：若菩萨有无碍智'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 126, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [1, 56, 106] and lun_mk == [25, 70, 113], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {31, 40, 43, 72, 76, 78, 92, 98, 114}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 55, 105, 125}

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

a1 = idx('“世尊！初发心菩萨摩诃')
a2 = lun_mk[0]
a3 = idx('尔时，须菩提知是甚深般')
a4 = idx('大智度论释菩萨行品')
a5 = lun_mk[1]
a6 = idx('◎大智度论释种善根品')
a7 = lun_mk[2]
assert a1 == 14 and a2 == 25 and a3 == 39 and a4 == 55 and a5 == 70 and a6 == 105 and a7 == 113

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, a3 - 1), (a3, a4 - 1),
              (a4, a5 - 1), (a5, a6 - 1), (a6, a7 - 1), (a7, 125)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 125
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, True, False, False, False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 道树品：虚空种树', '经 · 道树品 · ' + zishu(*SEC_BOUNDS[0]),
     '须菩提叹甚难：不得众生而为众生求阿耨多罗三藐三菩提，如于虚空种树。佛以种树为喻作答：'
     '叶益离三恶道、华益生人天、果益三乘圣果；因菩萨与佛同以「如」为体，故说菩萨如佛。'),
    ('贰', '经二 · 一切法无性：方便力与二谛', '经 · 道树品 · ' + zishu(*SEC_BOUNDS[1]),
     '初发心应念一切种智；一切种智无法，色等亦无法——诸法和合生故无自性。既一切法无性，'
     '凭什么行六度净佛国？——知无性而能行，正是方便力；末以世谛说若有若无。'),
    ('叁', '论一 · 学如与福校量', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[2]),
     '龙树释树喻从薄转厚；「如」一体异名，在佛亦在菩萨——畜生中亦有如，何以不名如佛？'
     '学如具足则分别诸根、宿命知业、愿智具足、三世慧净。'),
    ('肆', '论二 · 一切种智与无所有般若', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[3]),
     '甚深般若无忆想非初学所得——教初发心念一切种智；无法缘，念为增上、寂灭为行。'
     '知诸法无性而能净佛世界，即是无所有般若：有无二法一时行，毕竟空集诸福德。'),
    ('伍', '经三 · 菩萨行品：佛与菩提名义', '经 · 菩萨行品 · ' + zishu(*SEC_BOUNDS[4]),
     '换题〈菩萨行品〉：何等是菩萨行？——为阿耨多罗三藐三菩提行，行空而不作二。'
     '何义名佛？知实义、得实相、通达实义、如实知一切法；菩提义即空、如、法性、实际。'),
    ('陆', '论二 · 菩萨行与佛义之释', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[5]),
     '般若与菩萨行共相摄无异；阿罗汉辟支佛亦知实义，何故不名佛？——烦恼习覆故。'
     '行不二法故善根增益；不为善根故行般若，收束于供养诸佛、种善根、得真知识三事。'),
    ('柒', '经四 · 种善根品：三事与方便', '经 · 种善根品 · ' + zishu(*SEC_BOUNDS[6]),
     '换题〈种善根品〉：不供养诸佛、不种善根、不得真知识，当得萨婆若不？——三事具足'
     '尚难得，何况不具。依六度分述，皆「应萨婆若念」「观一切法自相空」，不受世间果报。'),
    ('捌', '论三 · 三事何以难得', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[7]),
     '须菩提何以作是「粗问」？——毕竟空中种善根不种善根等无异。三事难得，难在离方便力：'
     '虽见佛色身不以慧眼见法身；观施受心无所有，即入诸法实相无作无起。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷八十五 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">虚空种树 — 菩萨如佛 — 一切法无性 — 无所有般若 — 行不二法 — 三事难得 — 离方便故</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十五：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 85
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十五</b>（道树品 · 菩萨行品 · 种善根品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷含三品：〈道树品〉——不得众生而为众生求菩提，如于虚空种树；〈菩萨行品〉——行空而不作二，佛与菩提名义；〈种善根品〉——供养诸佛、种善根、亲近善知识三事。全卷眼目一句：<b>正因一切法无所有，才能不受果报、纯为众生而修</b>。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>本卷三度换题，经论交替六段：分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>推进。左侧<b>节点轨</b>标出全卷三十五重推进，紫签<b>回合</b>标出论中攻防。</p>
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
    <p>① 经一「种树喻」与论一「如佛之辩」（20 分钟）→ ② 经二「无性方便」与论二「无所有般若」（20 分钟）→ ③ 菩萨行品：佛义四释与「行不二法」（20 分钟）→ ④ 种善根品：「三事难得、离方便故」（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">虚空种树，无所得而度生</div><div class="sub">叶华果三益 · 菩萨如佛</div><div class="tap">点击展开</div></div>
    <div class="back">不得众生实法而度众生——如于虚空种树。叶益离三恶道，华益生人天，果益三乘圣果；菩萨与佛同以「如」为体，学如般若即学一切法如，故说菩萨「如佛」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">知无所有而能行</div><div class="sub">正是方便力</div><div class="tap">点击展开</div></div>
    <div class="back">诸法和合生故无自性，即是无法、无所有；知无所有而能集功德、度众生、净佛世界——正是方便力。世谛如即第一义谛如，故可借世谛为众生说若有若无。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三事难得，难在离方便</div><div class="sub">供养诸佛 · 种善根 · 真知识</div><div class="tap">点击展开</div></div>
    <div class="back">虽见佛色身，不以慧眼见法身；虽种善根而不具足——离方便故。「观一切法自相空，无生，无定相，无所转」贯穿六度；无方便者虽供养尚不得，何况不供养。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="畜生中虽亦有「如」，但因缘未发故——不能利益众生、不能行如至萨婆若；菩萨学是如般若，得一切种智，故说如佛。"><b>问一</b>畜生中亦有「如」，何以不名「如佛」？</div>
  <div class="qz" data-a="知诸法无性而能行六度、度众生、净佛世界——正因无所有，才能不受果报、纯为众生而修；有无二法一时行，毕竟空集诸福德，即是方便力。"><b>问二</b>一切法无性，菩萨凭什么行六波罗蜜？</div>
  <div class="qz" data-a="毕竟空中种善根不种善根等无异，故须菩提作是「粗问」；佛答以世谛中有福故得——精进修福尚不可得，何况不修福！"><b>问三</b>须菩提「不供养诸佛当得萨婆若不」何以是粗问？佛怎么答？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十六</b>　〈遍学品〉第七十四。菩萨遍学诸道而不取证——从八人地向见地薄地，遍学之行将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd85-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/85.md 双语对勘版与 split/85.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十五</div>',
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
assert not (set(range(126)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(126)), '有段落未落盘'
assert covered == set(range(126)), f'段落覆盖异常: 缺 {sorted(set(range(126)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
