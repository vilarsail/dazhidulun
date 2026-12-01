#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十六 · 涅槃如化品 + 萨陀波仑品(初) · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / v-jing / jing_next（build_55/85 先例）；品题 caption（build_85 先例）。
本卷前半辨「一切法皆是化、唯无诳相涅槃非化」；后半萨陀波仑品开篇，
论中蜜膊婆罗门/须达多一段为真实叙事区，以缘声部呈现（build_71 先例）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/96.md')
NOTES = os.path.join(ROOT, 'split/96.notes.md')
OUT = os.path.join(ROOT, 'study/96.html')

sys.argv = ['build_96.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷四十重推进 ----------------
CHAIN = [
    # —— 壹 经一 · 涅槃如化品（4–12）——
    ('平等中不动而行菩萨事', '须菩提白佛言：“世尊！若诸法平', 4,
     '平等无所作，云何行四摄度众生？——佛答：众生自知则佛无用神力；以空度五道。'),
    ('用何等空故一切法空', '须菩提言：“世尊！用何等空', 5,
     '佛答：菩萨远离一切法相，用是空故一切法空——下启空空之辩。'),
    ('化人作化·空空故空', '“须菩提！于汝意云何？若有化人', 6,
     '化人作化，颇有实事不空者不？——空及化人二事不合不散，空空故空。'),
    ('出世间法亦是化不', '须菩提白佛言：“世尊！若世间', 7,
     '世间法是化，四念处乃至十八不共法、贤圣人亦是化不？'),
    ('一切法皆是化', '须菩提白佛言：“世尊！是诸烦', 9,
     '烦恼断、圣果、佛道皆化不？——佛答：有生灭相者皆是变化。'),
    ('无诳相涅槃非变化', '须菩提言：“世尊！何等法非变', 10,
     '何等法非变化？——无生无灭法；何等不生不灭？无诳相涅槃，是法非化。'),
    ('为新发意说生灭如化', '“世尊！如佛自说：诸法平等', 11,
     '须菩提引佛语为难：性空即是涅槃，云何言涅槃非如化？——为新发意故分别说。'),
    ('云何教新发意·本有今无', '须菩提白佛言：“世尊！云何教', 12,
     '云何教新发意知性空？——佛答反问：诸法本有今无耶？全卷收于这一问。'),
    # —— 贰 论一 · 化喻与六种变化（15–53）——
    ('重问之答：经将讫故', '答曰：以是事难解故', 15,
     '平等无作相、利益有作相，二者难解——经将讫佛说深空，故虽先说而更问。'),
    ('可其平等·药师无功', '“平等法”无作相', 16,
     '佛可其平等、答其利益：若众生自知诸法平等，佛无恩力——如病人自知将适，药师无功。'),
    ('对治悉檀·众生空', '菩萨教化众生', 18,
     '教化是对治悉檀；须菩提以第一义无利益为难——佛但破颠倒，远离我相名众生空。'),
    ('爱多见多·法空', '众生有二种：一者、爱多', 19,
     '爱多得无我则厌离；见多于色等戏论常无常——故次说五众十二入十八界，是名法空。'),
    ('二空故一切法空', '答曰：“空”有种种', 21,
     '空有种种：火中无水亦名空、五众中无我、或言微尘在——佛答以无所得毕竟空，二空故一切法空。'),
    ('心惊·为新发意故问', '须菩提闻是已，心惊', 24,
     '须菩提惊：圣人应有少许实！——虽是阿罗汉深贵佛法，亦为新发意菩萨故问。'),
    ('以化为喻·圣人无分别', '凡夫人知变化是空不实', 29,
     '凡夫知化空而谓余法实，故以化为喻；圣人无所分别，不得以化为喻。'),
    ('六种变化：声闻乃至业', '“声闻变化”者', 33,
     '本无今有、已有还无即是化：声闻三十七品、辟支佛十二因缘、菩萨六度二通、佛三十二相十力、烦恼起业。'),
    ('业变化·六道果报', '“业变化”者，生', 39,
     '业变化生一切果报：恶业三恶道、善业三善道，上中下轻重如地狱品分别业品中说。'),
    ('何等法不如化·无诳涅槃', '须菩提求诸法实相，意犹未息', 45,
     '须菩提意谓有决定实法可依而精进——佛答：无生无灭即非化，唯无诳相涅槃。'),
    ('涅槃如化·二道无咎', '观诸有为法虚诳故', 51,
     '新发意着涅槃故说涅槃如化，无着则说非化；小乘以涅槃为实，大乘观色等如涅槃——二说无咎。'),
    ('教新发意·如临深坑', '须菩提复问：“云何教化', 52,
     '性空是凡夫大怖畏处，闻性空如临深坑——以何方便教诲新发意者？'),
    ('初自无故不应恐怖', '佛意：以新发意者怖畏', 53,
     '若法先有、以行道故无，应当恐怖；初自无故不应恐怖，但为除颠倒耳。'),
    # —— 叁 经二 · 萨陀波仑品开篇（56–62）——
    ('求般若当如萨陀波仑', '佛告须菩提：“菩萨摩诃萨求般', 56,
     '般若经卷末示范：求般若当如萨陀波仑——不惜身命、不求名利，闻空中声教东行。'),
    ('受教东行·三愿', '“尔时，萨陀波仑菩萨报空中声', 57,
     '萨陀波仑受教：为一切众生作大明、集一切佛法、得阿耨多罗三藐三菩提故。'),
    ('空中声教·善知识相', '“萨陀波仑菩萨复闻空中声言', 58,
     '空声再教：于空无相无作生信，以离相心求般若；何等是善知识？能说空无生法令人欢喜信乐。'),
    ('莫以世利随逐法师', '“‘汝善男子！莫以世利心故', 60,
     '莫以世利心随逐法师，但为爱法恭敬法故——求法动机的第一课。'),
    ('觉知魔事·方便受欲', '“‘尔时，当觉知魔事', 61,
     '恶魔假法令说法者受五欲；或说法者以方便力受而不染——当起净想，莫生污心。'),
    ('观实相·随法师', '“‘善男子！即当观诸法实相', 62,
     '诸法实相者一切法不垢不净，如幻如梦如响如化——观已随师，不久成就般若。'),
    # —— 肆 论二 · 常啼求法：善知识与师过（65–114）——
    ('本生为证·勤求可得', '释曰：上品中说', 65,
     '性空法非难得：本来常无更无新异；但一心勤精进不惜身命，便可得——故引本生为证。'),
    ('十二部经·本生得度', '此中说萨陀波仑本生为证', 66,
     '佛法十二部经，或因本生经得度：「彼人能得，我亦应得」——说萨陀波仑本生因缘。'),
    ('深心发意·乃名为发心', '答曰：新学菩萨有二种', 71,
     '新学有二：软心发意佛不以为发心，深心发意乃名为发心——如国王视一张㲲，贫者以为多。'),
    ('大雷音佛·初转法轮', '“大雷音佛”者', 76,
     '如大龙王降雨震雷，乌雀悉怖——佛初转法轮众生发心、外道慑伏，故称大雷音。'),
    ('常啼名义三释', '答曰：有人言：以其小时喜啼', 81,
     '何以名萨陀波仑（常啼）？小时喜啼、大悲泣众生、求法不得忧愁啼哭七日七夜——三释并陈。'),
    ('空中声教之由', '答曰：若诸佛、菩萨、诸天', 84,
     '空中声是谁？诸佛诸天怜愍其一心求道，或先世善缘鬼神发声示导。'),
    ('不念疲极·知虚诳故', '答曰：大欲、精进力故', 89,
     '疲极饥渴交来切身云何不念？——知皆虚诳无常如怨如贼，莫为身乐舍佛道。'),
    ('三种愿·受教', '萨陀波仑报空中声言，而自说', 92,
     '三愿自陈：众生堕无明闇我欲然智慧光明、有烦恼我欲设法药、堕邪道我为求无上道。'),
    ('三解脱门·离二边', '“于三解脱门中应生信心”者', 96,
     '三门是实相所入门，离是门皆虚诳；得解脱因缘在离众生相法相二边。'),
    ('善知识二相', '“善知识”义，如先说', 102,
     '略说二相：教一心向萨婆若、教空无相无作无生灭等般若法——如药师说服药法。'),
    ('于师生佛想·知恩', '“于师生佛想”', 105,
     '般若从师而得故视师如佛；小人渡水忘船——「所从闻般若者，即是我善知识」。'),
    ('见师过莫嫌恨·狗皮囊喻', '是故空中声教', 110,
     '见师过莫嫌恨：如狗皮囊盛宝不应弃宝，如罪人执烛不应拒明——不应以人废法。'),
    ('一心恭敬·如完牢之器', '有如是等种种诸师', 114,
     '种种诸师但一心恭敬不应念长短；于师不起增减，如完牢之器所受不漏。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('平等利益之辩', [
        ('问曰：是事佛先已答',
         '佛已答过，何以更问？',
         '答：平等难解故虽先说而更问；经将讫佛说深空，凡圣不能行到。'),
        ('问曰：须菩提何以作是问',
         '何以问「用何等空故一切法空」？',
         '答：空有种种，或言色空中有微尘根本在——须菩提问定二空。'),
        ('问曰：若尔者，此中何以说',
         '既二空，何以说「离一切法相」？',
         '答：法不可尽坏，但离邪忆想一切法自离——如神通人坏色相则石壁无碍。'),
    ], 26),
    ('空空之辩', [
        ('问曰：何以名为“空空故空”',
         '「空空故空」何义？',
         '答：破十八界实有故立十八空；破心中空法故用空空——化空不久住故不应分别是空是化。'),
    ], 31),
    ('一切如化之辩', [
        ('问曰：若一切法皆空、如化',
         '既一切如化，云何有种种别异？',
         '答：化虽不实而有种种形像——梦中好恶、镜像好丑，诸法空而各各有因缘。'),
    ], 33),
    ('烦恼业之辩', [
        ('问曰：诸烦恼是恶法',
         '烦恼恶法，云何生善业无动业？',
         '答：近因远因——为后身常乐修布施、为离欲界修禅定；我心和合故起业。'),
        ('问曰：烦恼是垢心',
         '垢净不得和合，云何垢心生善？',
         '答：一切心与慧俱生；我心无记柔软，故烦恼心中生善业无咎。'),
    ], 39),
    ('业变化之辩', [
        ('问曰：若从业有',
         '从业果有六道，何以言「变化」？',
         '答：圣人天眼观众生无始终中间；如化主远处作化，业在过去作今身变化。'),
        ('问曰：是诸变化皆业所作',
         '皆是业作，何以偏说「业变化」？',
         '答：业有净垢、凡圣二种，广分别无咎。'),
    ], 44),
    ('涅槃如化之辩', [
        ('问曰：唯佛一人是无诳人',
         '佛何以或说「都空」或说「不都空」？',
         '答：为新发意菩萨故说涅槃不如化——对治其着。'),
        ('问曰：可为人故转诸法相耶',
         '可为度人故转诸法相吗？',
         '答：性空不可转；佛受请住世但为度众生——随事为说。'),
    ], 52),
    ('新发意之辩', [
        ('问曰：若般若波罗蜜无相毕竟空',
         '散心忧愁求觅，岂能得般若？',
         '答：为新发意菩萨说萨陀波仑——一心不惜身故堪为证。'),
        ('问曰：若萨陀波仑是新发意',
         '得诸三昧见佛，云何名「新发意」？',
         '答：软心发意不名发心，深心发意乃名发心——如国王见一张㲲不以为多。'),
        ('问曰：若萨陀波仑菩萨，能作如是苦行',
         '苦行得三昧，何以未作佛？',
         '答：佛法无量无边，千万劫勤苦尚不可得；或如文殊住世未取实际。'),
    ], 76),
    ('常啼名义之辩', [
        ('问曰：萨陀波仑未得阿鞞跋致',
         '未得不退，何以名「菩萨摩诃萨」？',
         '答：有大菩萨故小者亦名大；深念般若不惜身命有大功德故。'),
        ('问曰：何以名“萨陀波仑',
         '「常啼」之名从何而来？',
         '答：小时喜啼、大悲泣众生、求法啼哭七日七夜——三释并陈。'),
        ('问曰：空中声为是何声',
         '空中之声究竟是谁？',
         '答：诸佛诸天怜愍示导；如蜜膊神导须达多——知识示导亦如是。'),
    ], 88),
    ('受教之辩', [
        ('问曰：疲极、饥渴，交来切身',
         '疲极饥渴切身，云何不念？',
         '答：大欲精进力故一心爱乐佛道；知皆虚诳如怨如贼，莫舍佛道。'),
        ('问曰：萨陀波仑不见其形',
         '不见形但闻声，何以便言「受教」？',
         '答：所求事急闻声则应；闻其理好则知其人好，不须眼见。'),
    ], 96),
    ('般若摄教之辩', [
        ('问曰：三解脱门摄在般若中不',
         '三门摄在般若中吗？',
         '答：一切法皆入般若；人皆畏苦故求解脱，于般若分中前说三门。'),
        ('问曰：初教“精进”，后教“三解脱门”',
         '又何故教「亲近善知识」？',
         '答：虽有好法无教者行时多错——如好药亦须良医；新发意岂能略教自具足。'),
    ], 102),
    ('师过之辩', [
        ('问曰：何以不但说亲近善知识',
         '何以说这许多「师过」因缘？',
         '答：弟子见师过其心自坏不得法利——如狗皮囊盛宝不应弃宝、罪人执烛不应拒明。'),
    ], 115),
]

PREF_LEADS = {}
STORIES = [
    ('如蜜膊', '萨陀波仑知识示导亦如是'),
]
NANnan = {'问曰：诸烦恼是恶法', '问曰：烦恼是垢心',
          '问曰：唯佛一人是无诳人', '问曰：若萨陀波仑是新发意',
          '问曰：若萨陀波仑菩萨，能作如是苦行', '问曰：三解脱门摄在般若中不'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 117, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [3, 55] and lun_mk == [13, 64], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {14, 20, 22, 26, 31, 35, 37, 40, 42, 47, 49,
         68, 70, 73, 78, 80, 83, 88, 93, 98, 100, 108}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 1, 2, 54}

story_set = set()
for s_anchor, e_anchor in STORIES:
    s, e = idx(s_anchor), bt.find_sub(BLOCKS, e_anchor)
    for x in range(s, e + 1):
        story_set.add(x)

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论', 'story': '缘'}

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
        if i in story_set:
            H.append(seg_block(b, 'story', no, lab, note)); RENDER_LOG.append((i, 'story'))
            covered.add(i); continue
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
a2 = idx('◎大智度论释萨陀波仑')
a3 = lun_mk[1]
assert a1 == 13 and a2 == 54 and a3 == 64

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, a3 - 1), (a3, 115)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 115
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 涅槃如化品：一切法皆是化', '经 · 涅槃如化品 · ' + zishu(*SEC_BOUNDS[0]),
     '须菩提问：平等无所作，云何行四摄？——佛以化人作化为喻：色即是化，乃至一切种智即是化。'
     '世出世法、贤圣果报皆如化，唯无生无灭的无诳相涅槃非化；而涅槃亦空，佛但为新发意故分别说。'),
    ('贰', '论一 · 空空故空与六种变化', '论释 · 六回合 · ' + zishu(*SEC_BOUNDS[1]),
     '龙树释「平等无作、利益有作」之难：教化是对治悉檀，佛但破颠倒。二空故一切法空；'
     '化虽不实而各各有因缘——声闻、辟支佛、菩萨、佛、烦恼、业六种变化；'
     '末判涅槃如化与非化的两套说法（小乘大乘二道无咎）。'),
    ('叁', '经二 · 萨陀波仑品：闻空教，东行求法', '经 · 萨陀波仑品 · ' + zishu(*SEC_BOUNDS[2]),
     '换题〈萨陀波仑品〉：求般若当如萨陀波仑——不惜身命、不求名利。空中声教他东行：'
     '莫念疲极睡眠、莫观左右、莫坏身相色相；莫以世利随逐法师，觉知魔事，观诸法实相而随师。'),
    ('肆', '论二 · 常啼求法：善知识与师过', '论释 · 五回合 · ' + zishu(*SEC_BOUNDS[3]),
     '龙树释本生为证与「常啼」名义；蜜膊神导须达多的故事示范「空中声教」。'
     '疲极饥渴云何不念？——虚诳如怨如贼。末以大篇幅辨「见师过莫嫌恨」：'
     '狗皮囊盛宝、罪人执烛，不应以人废法；一心恭敬如完牢之器。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷九十六 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">涅槃如化品 — 一切法皆是化 — 空空故空 — 六种变化 — 萨陀波仑品 — 常啼求法 — 见师过莫嫌恨</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十六：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 96
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十六</b>（涅槃如化品 · 萨陀波仑品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷两品：〈涅槃如化品〉——世间法是化，四念处乃至十八不共法、贤圣果报<b>亦皆是化</b>；佛答「有生灭相者皆是变化」，唯无诳相涅槃非化，而此分别只<b>为新发意菩萨</b>说。〈萨陀波仑品〉开篇——般若经卷末以「常啼菩萨」本生示范云何求般若：不惜身命、莫以世利随师、见师过莫嫌恨。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>推进。左侧<b>节点轨</b>标出全卷四十重推进，紫签<b>回合</b>标出论中攻防；论中蜜膊神导须达多一段是叙事插话，用绿色「缘」声部。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
      <span><i class="sw sw-verse" style="background:var(--moss)"></i>缘 · 本生叙事</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一「一切法皆是化」（15 分钟）→ ② 论一：二空与六种变化（25 分钟）→ ③ 经二萨陀波仑闻空教（10 分钟）→ ④ 论二：常啼名义、蜜膊故事与「师过之辩」（25 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">一切法皆是化</div><div class="sub">唯无诳相涅槃非化</div><div class="tap">点击展开</div></div>
    <div class="back">有生灭相者皆是变化——世出世法、贤圣果报无不是化；空空故空，不应分别是空是化。唯无生无灭的无诳相涅槃非化，而此分别只为新发意菩萨除怖：「初自无故，不应恐怖」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">化虽不实，各有因缘</div><div class="sub">六种变化 · 不实中有差别</div><div class="tap">点击展开</div></div>
    <div class="back">化像虽不实而随本形有好丑；六种变化（声闻/辟支佛/菩萨/佛/烦恼/业）各有因缘。「一切法皆是化」不废修行——化中修化，正是无所得行。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">见师过，莫嫌恨</div><div class="sub">狗皮囊盛宝 · 罪人执烛</div><div class="tap">点击展开</div></div>
    <div class="back">弟子见师过（若实若虚）其心自坏，不得法利。应念「师之过失不著于我，我但从师受般若」——如不以囊故弃宝、不以人罪拒烛明；一心不起增减，如完牢之器所受不漏。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="佛答：有生灭相者皆是变化——本无今有、今有后无，诳惑人心故。从因缘生法皆无自性，无自性故毕竟空，毕竟空故皆如化；唯无生无灭的无诳相涅槃非化。"><b>问一</b>佛凭什么说「一切法皆是化」？什么法不是化？</div>
  <div class="qz" data-a="空有种种（火中无水、五众无我、或言微尘在）；佛答以无所得毕竟空远离一切相——众生空、法空二空故一切法无有不空，如化人复作化，空空故空。"><b>问二</b>须菩提问「用何等空故一切法空」，佛怎么答？</div>
  <div class="qz" data-a="弟子见师过则心自坏、不得法利。应念我先世福德不具足故值杂行师；师过不著于我，我但从师受法——如不以囊弃宝、不以罪拒烛、不以人小不随其语。"><b>问三</b>为什么「见师过」是自失般若？应如何自处？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十七</b>　〈萨陀波仑品〉之余：受空中教东行啼哭七日，空中佛现指示众香城；昙无竭菩萨宫舍七宝庄严、日三时说般若，萨陀波仑得五十三昧门——本生故事正式展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd96-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/96.md 双语对勘版与 split/96.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十六</div>',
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
        H.append('<div class="caption">大智度论卷第九十六'
                 '<span class="ctrans">《大智度论》第九十六卷</span></div>')
        RENDER_LOG.append((116, 'caption'))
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
covered.add(116)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(117)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(117)), '有段落未落盘'
assert covered == set(range(117)), f'段落覆盖异常: 缺 {sorted(set(range(117)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
