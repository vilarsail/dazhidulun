#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十九 · 昙无竭品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / v-jing / jing_next（build_55/85/97 先例）；品题 caption（build_85 先例）。
本卷经文两大场：诸佛无来无去五喻（焰·幻·梦·海宝·箜篌）与以身属师·七岁立定·刺血洒地；
论释以逐事问答为主（二谛会通、五求佛不可得、上受之义、七岁立定诸难）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/99.md')
NOTES = os.path.join(ROOT, 'split/99.notes.md')
OUT = os.path.join(ROOT, 'study/99.html')

sys.argv = ['build_99.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十一重推进 ----------------
CHAIN = [
    # —— 壹 经一 · 诸佛无来无去·以身属师（4–22）——
    ('昙无竭宣说·诸法如即佛', '“尔时，昙无竭菩萨', 4,
     '正答萨陀波仑之问：诸佛无所从来、去亦无所至——诸法如不动相，诸法如即是佛；一如无分别。'),
    ('焰喻·逐焰求水', '“‘譬如春末月，日中热时', 5,
     '愚夫为热渴所逼，见焰动无水生水想——分别诸佛有来有去者亦如是。'),
    ('幻梦喻·虚妄无来去', '“‘善男子！譬如幻师幻作', 6,
     '幻事无实、梦境虚妄，何有来去？执色身名字着佛者，同此一失。'),
    ('着名字色身·愚夫之数', '“‘善男子！佛说诸法如梦', 8,
     '以名字色身着佛、分别来去，不知实际相——数数往来五道，远离般若；如实知者名真佛弟子。'),
    ('海宝喻·善根生宝', '“‘善男子！譬如大海水中诸宝', 9,
     '宝不从十方来、灭不去至十方，众生善根因缘和合故生；佛身从本业因缘果报生亦如是。'),
    ('箜篌喻·众缘生声', '“‘善男子！譬如箜篌声', 10,
     '声不从槽颈皮弦柱棍出，众缘和合尔乃有声；佛身从无量功德因缘生，非一因一缘一功德。'),
    ('知无来去·必得菩提', '“‘善男子！应当如是知', 11,
     '应如是知诸佛来相去相，亦知一切法无来去相——必得阿耨菩提，能行般若及方便力。'),
    ('帝释献华·以身属师', '“尔时，释提桓因', 12,
     '帝释以天曼陀罗华与萨陀波仑令供昙无竭，且许守护——萨陀波仑三白「以身属师」。'),
    ('五百车奉上·受已还与', '“是时，萨陀波仑菩萨及五百女人', 15,
     '长者女及侍女亦以身属师；尽以五百乘车奉上昙无竭——昙无竭欲令善根具足，受已还与。'),
    ('七岁入定·经行住立', '“尔时，昙无竭菩萨七岁一心', 17,
     '昙无竭七岁一心入无量阿僧祇菩萨三昧；萨陀波仑七岁经行住立不坐不卧，但念师何时出定。'),
    ('敷法座·魔蔽其水', '“萨陀波仑菩萨敷座已', 19,
     '过七岁敷七宝床洒地，魔隐蔽令水不现——萨陀波仑即自刺其身，出血洒地，都无异心。'),
    ('求名华·出定趣法座', '“萨陀波仑菩萨作是念', 21,
     '求名华庄严法处，帝释即与三千石天曼陀罗华，半散地半留供养；昙无竭满七岁从三昧起，趣法座。'),
    # —— 贰 论一 · 二谛会通：无来无去之辩（23–52）——
    ('释曰·如水波到山则退', '释曰：萨陀波仑菩萨虽知诸法空', 24,
     '虽知空未深入，于佛身恭敬深重故不能观空——如大海水波力大，到须弥山边则退而无用。'),
    ('诸法如·即诸法实相', '答曰：诸法实相', 26,
     '何等是「诸法如」？——诸法实相：性空、无所得、空等诸法门。'),
    ('二谛会通·世谛说佛', '答曰：不然！佛法中有二谛', 28,
     '世谛故言「佛说般若」，第一义故说「诸佛空无来无去」；清净五众和合故名为佛——和合故有，是即为无。'),
    ('种智寂灭·无所得名佛', '答曰：“一切种智”', 32,
     '种智般若中说是寂灭相、无戏论；得是法则无所得，无所得故名为佛，佛即是空。'),
    ('拳喻·离五众无佛', '答曰：是拳法若定有', 34,
     '拳法若定有，除五指应更有拳可见——离五指更无拳；佛亦如是，离五众则无有佛。'),
    ('五求佛不可得', '佛不在五众中，五众不在佛中', 35,
     '五众即佛、离五众有佛、五众在佛中、佛在五众中、佛有五众——异不可得故，皆不成立。'),
    ('无佛非邪见·破着佛想', '答曰：此中言“无佛”', 37,
     '破着佛想，不取无佛想；佛常寂灭、无戏论相——若人分别戏论，则堕邪见。'),
    ('法身真佛·色身世谛', '复次，佛有二种身', 41,
     '法身是真佛，色身为世谛故有；般若波罗蜜名诸法实相——得诸法实相名为真佛弟子。'),
    ('海宝重释·懈怠不得', '“大海水”喻十方六道国土', 50,
     '珍宝为一切众生故生，而懈怠懒惰者所不能得；诸佛亦如是——虽为众生出世，懒惰者不得见。'),
    # —— 叁 论二 · 属师·上受·七岁立定（53–106）——
    ('以身属师·断疑供养', '萨陀波仑取华，如其意供养昙无竭', 56,
     '初闻师名、后眼见闻法断疑，故以身供养；长者女等亦效萨陀波仑，以身施之。'),
    ('女属本师·不废所从', '答曰：女人智短着多故', 58,
     '不用舍本师而供养他；又女身罪秽，心虽清白，为外有讥谤故。'),
    ('上受之义·受已还与', '答曰：昙无竭大智方便', 65,
     '至诚心施、断诸贪着、不望还得——大得福德而无所失，是谓上受；又欲遂诸女本意故还与。'),
    ('不应坐卧·大欲精进', '答曰：无是定法', 71,
     '无是定法；此人大欲大精进恭敬法故自誓——初求法时身尚不惜，何况疲惓。'),
    ('人寿长故·七岁不难', '答曰：是时人寿命长', 75,
     '是时人寿命长，虽七岁如今七日；如胁比丘年六十出家，自誓胁不至席，终证六通。'),
    ('刺血洒地·不惜身命', '尔时，萨陀波仑自刺其身', 85,
     '意不分别香臭好恶，为欲淹尘不惜身命；无始生死数数丧身，未曾为法。'),
    ('新发意·未能却魔', '答曰：是菩萨新发意', 88,
     '能成小愿，未能却魔——魔欲令其生一念劣心，于一切智而有稽留。'),
    ('无异心·魔不得便', '如人初习慈心', 93,
     '人得利刀割身，以痛自逼心生悔恨是名「异」；信力大故都无异心——有贪忧疮魔则得其便。'),
    ('自期入定·时至自起', '答曰：行者初入时', 101,
     '入定自作限齐，时至自在而起；如比丘入灭受定，自期闻犍捶声当起。'),
    ('三禅乐·乐之极', '答曰：以欲界众生', 106,
     '欲界众生于三受中多贪乐受；涅槃乐无所有心不喜，上四禅断苦乐亦不乐——第三禅乐，乐之极。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('如之辩', [
        ('问曰：何等是“诸法如”',
         '何等是「诸法如」？',
         '答：诸法实相——性空、无所得、空等诸法门。'),
        ('问曰：摩诃般若波罗蜜，于佛法',
         '若无佛，谁说般若？',
         '难：般若第一法，若无佛则无说者；五众和合名佛，如五指合为拳——故知有佛。'),
        ('问曰：以是难故',
         '先说相好名佛，岂错？',
         '答：三十二相等菩萨时亦有，何以不名为佛？'),
        ('问曰：尔时虽有相好庄严身',
         '有种智即名佛？',
         '答：种智寂灭无戏论；无所得故名佛，佛即是空。'),
        ('问曰：何以故无拳法',
         '拳法生灭不住，不得言无？',
         '答：拳法若定有，除五指应有拳可见——离五指无拳，离五众无佛。'),
        ('问曰：若无佛，即是邪见',
         '无佛即邪见，云何求作佛？',
         '答：破着佛想，不取无佛想；佛常寂灭无戏论相——分别戏论则堕邪见。'),
        ('问曰：若是法无所有',
         '法无所有，云何有缚有脱？',
         '答：如焰诳人无实而能诳；昙无竭自说五喻，正答此事。'),
    ], 41),
    ('譬喻之辩', [
        ('问曰：若众生福德因缘故海生珍宝',
         '宝何以生大海难得之处？',
         '答：生浊世贪者覆藏，生好世无惜者；难得故贵——诸佛出世亦如是。'),
    ], 53),
    ('献华属师之辩', [
        ('问曰：释提桓因，何以化作',
         '帝释何以化华与萨陀波仑？',
         '答：爱乐佛道、欲摄众生入佛道；先试已成亲旧，故守护供养。'),
        ('问曰：萨陀波仑以身供养昙无竭',
         '女何以不以身供昙无竭？',
         '答：不废本师；又女身罪秽，心虽清白，外有讥谤故。'),
        ('问曰：长者女初舍父母',
         '已属萨陀波仑，何以复施？',
         '答：初来为法供养未以身施；今闻深义问难，重发诚心以身施。'),
    ], 64),
    ('上受之辩', [
        ('问曰：若昙无竭欲令萨陀波仑',
         '令善根具足，何以还与？',
         '答：上受——至诚施断贪着不望还得，大得福德而无所失。'),
    ], 67),
    ('坐卧七岁之辩', [
        ('问曰：诸大菩萨说法不应疲极',
         '说法何以疲极入宫？',
         '答：随世人法；众香城众生不常求道，受五欲则妨废求道。'),
        ('问曰：为法故何以不应坐卧',
         '为法何以不应坐卧？',
         '答：无是定法；大欲精进自誓——初求法时身尚不惜，何况疲惓。'),
        ('问曰：萨陀波仑先知师七岁不出不',
         '先知师七岁不出不？',
         '答：初来不知；师亦常七岁不出，故自誓终不坐卧。'),
        ('问曰：人身软弱',
         '人身软弱，何能七岁不坐卧？',
         '答：是时人寿长，七岁如今七日；如胁比丘六十出家，胁不至席。'),
        ('问曰：昙无竭入三昧',
         '入三昧何以乃至七岁？',
         '答：令新发意信受——心口相应能说能行，则信受易度；如痈疮熟则易破。'),
        ('问曰：萨陀波仑云何得知',
         '云何知七岁当出？',
         '答：先曾展转闻知；或初入三昧时自说七岁为限——如佛告阿难一月入定。'),
    ], 83),
    ('血洒之辩', [
        ('问曰：若福德成就',
         '福德成就，魔何能蔽水？',
         '答：新发意能成小愿，未能却魔。'),
        ('问曰：若萨陀波仑爱法',
         '若刺身而死，谁复听法？',
         '答：如破骨出髓已答；诸天守护故不死，魔知心不可沮坏，水则还出。'),
        ('问曰：不见水时何以不作是念',
         '不见水时，何以不念求水？',
         '答：先有水处即时皆无，知魔所作——血是命本，故刺身中水种洒地。'),
    ], 100),
    ('出定之辩', [
        ('问曰：若诸菩萨入微妙三昧中',
         '微妙三昧中，谁能令起？',
         '答：入时自作限齐，时至自在而起；悲心故生觉观——如自期闻犍捶声。'),
        ('问曰：乐有四种',
         '乐有四种，何以但说三禅乐？',
         '答：欲界众生多贪乐受；涅槃乐无所有心不喜，上四禅断苦乐——三禅乐，乐之极。'),
    ], 107),
]

PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：摩诃般若波罗蜜，于佛法', '问曰：若无佛，即是邪见', '问曰：若福德成就'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 108, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [3] and lun_mk == [23], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {25, 27, 29, 31, 33, 36, 39, 48, 53, 57, 59, 64, 67, 70, 72, 74,
         76, 81, 87, 90, 97, 100, 105}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'
assert len(QCARD) == len(ROUND_SPANS), f'问卡{len(QCARD)} != 回合{len(ROUND_SPANS)}'

CAPTION = {0, 1, 2}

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
a2 = idx('问曰：释提桓因，何以化作')
assert a1 == 23 and a2 == 53

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, 106)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 106
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, False, False]

SECTIONS = [
    ('壹', '经 · 诸佛无来无去：五喻与七岁立定', '经 · 昙无竭品 · ' + zishu(*SEC_BOUNDS[0]),
     '萨陀波仑问诸佛来去，昙无竭正答「诸佛无所从来、去亦无所至」：诸法如即是佛；'
     '连下五喻——焰、幻、梦、海宝、箜篌，明来去皆因缘假相。接着帝释献华、萨陀波仑以身属师、'
     '尽奉五百车（昙无竭受已还与）；昙无竭七岁入定，萨陀波仑七岁经行住立，'
     '敷座洒地而魔蔽其水——刺身出血洒地，都无异心。'),
    ('贰', '论一 · 二谛会通：无来无去之辩', '论释 · 二组八回合 · ' + zishu(*SEC_BOUNDS[1]),
     '「诸法如」即诸法实相；问难者以「五指合为拳」立佛实有，龙树以二谛会通：'
     '世谛故说佛说般若，第一义故佛空无来去；种智寂灭、无所得故名佛。'
     '拳喻、五种求、法身色身二种佛身层层推进，末以海宝喻收「懈怠者不得见佛」。'),
    ('叁', '论二 · 属师、上受与七岁立定之释', '论释 · 四组十二回合 · ' + zishu(*SEC_BOUNDS[2]),
     '以身属师是断疑后的供养；长者女属萨陀波仑，不废本师、免恶名；昙无竭受已还与，'
     '是「至诚施、断贪着、大得福德而无所失」的上受。七岁立定一连六问：随世人法、'
     '大欲精进、人寿长如胁比丘、令新发意信受；血洒三问答新发意「能成小愿未能却魔」；'
     '末辨入定自作限齐与三禅乐之极。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷九十九 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">昙无竭品 — 诸佛无来无去五喻 — 二谛会通 — 以身属师 — 七岁立定 — 刺血洒地</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十九：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 99
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十九</b>（昙无竭品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>萨陀波仑问「诸佛从何所来、去至何所」，昙无竭正答：<b>诸佛无所从来、去亦无所至</b>——诸法如即是佛。为明此义连下<b>五喻</b>：焰、幻、梦、海宝、箜篌。随后萨陀波仑<b>以身属师</b>、尽奉五百车；昙无竭<b>七岁入定</b>，萨陀波仑七岁经行住立，魔蔽其水便<b>刺血洒地</b>。论释以<b>二谛</b>会通「有佛／无佛」，逐事解答。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>逐事求解。左侧<b>节点轨</b>标出全卷三十一重推进，紫签<b>回合</b>标出论中攻防。</p>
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
    <p>① 经一通读：五喻与七岁立定（20 分钟）→ ② 论一「如之辩」七回合：二谛、拳喻、五种求（25 分钟）→ ③ 献华属师与上受之辩（15 分钟）→ ④ 坐卧七岁、血洒、出定之辩（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">诸法如即是佛，无来无去</div><div class="sub">焰·幻·梦·海宝·箜篌五喻</div><div class="tap">点击展开</div></div>
    <div class="back">诸佛不可以色身见，法身无来无去：如焰中无水、幻事无实、梦无所从来；如海宝从善根生、箜篌声众缘合——佛身从无量功德因缘生，来无所从、去无所至。分别佛有来去者，是愚夫无智之数。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">二谛会通，破着不取无</div><div class="sub">世谛说有佛 · 第一义佛即空</div><div class="tap">点击展开</div></div>
    <div class="back">世谛故言「佛说般若」，第一义故说「诸佛空无来无去」。说「无佛」是破着佛想，不是取无佛想——佛常寂灭、无戏论相；若人分别戏论，则堕邪见。拳喻与五种求，把「佛」推求到底都不可得。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">大欲精进，新发意能成小愿</div><div class="sub">七岁立定 · 刺血洒地</div><div class="tap">点击展开</div></div>
    <div class="back">萨陀波仑七岁不坐不卧，是「大欲、大精进、恭敬法」的自誓；魔蔽其水便刺血洒地——信力大故都无异心，魔不得便。但新发意菩萨能成小愿、未能却魔：精进与道力，各有刻度。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="诸法实相——性空、无所得、空等诸法门。诸法如不动相，诸法如即是佛：无生法、无灭法、实际、空、寂灭、虚空性皆无来无去，离是诸法更无佛，诸佛如与诸法如，一如无分别。"><b>问一</b>昙无竭说「诸法如即是佛」，何等是「诸法如」？</div>
  <div class="qz" data-a="二谛：世谛故言佛说般若，第一义故言诸佛空无来无去。五众和合故名为佛——和合故有即是实无；三十二相菩萨时亦有。破着佛想不取无佛想：佛常寂灭无戏论，分别则堕邪见。"><b>问二</b>「若无佛则无说般若者」这一问难，龙树怎么通？</div>
  <div class="qz" data-a="昙无竭受已还与是「上受」：萨陀波仑至诚心施、断诸贪着、不望还得，大得福德而无所失；又诸女先已以身属萨陀波仑，遂其本意故还与。"><b>问三</b>昙无竭既受五百女人与五百乘车，何以又还给萨陀波仑？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷第一百（终卷）</b>　〈昙无竭品〉之终与〈嘱累品〉第九十：昙无竭说般若「诸法平等、离、无边、一味」之相，萨陀波仑座上得六百三昧；佛三嘱般若于阿难——「一灯复然余灯，莫作最后断种人」。全论百卷，至此终卷。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd99-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/99.md 双语对勘版与 split/99.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十九</div>',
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
        H.append('<div class="caption">大智度论卷第九十九'
                 '<span class="ctrans">《大智度论》第九十九卷</span></div>')
        RENDER_LOG.append((107, 'caption'))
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
covered.add(107)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(108)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(108)), '有段落未落盘'
assert covered == set(range(108)), f'段落覆盖异常: 缺 {sorted(set(range(108)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
