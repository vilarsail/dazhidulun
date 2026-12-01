#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十 · 实际品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷（实际品一整卷）：divider / v-jing / jing_next 持久（build_55/85 先例）。
论中问曰多为龙树自问自答，升级为问卡（build_58/71 先例）；三处真疑难标问难。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/90.md')
NOTES = os.path.join(ROOT, 'split/90.notes.md')
OUT = os.path.join(ROOT, 'study/90.html')

sys.argv = ['build_90.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十九重推进 ----------------
CHAIN = [
    # —— 壹 经一 · 为实际故行般若（2–9）——
    ('为实际故行般若', '须菩提白佛言：“世尊！若众生', 2,
     '众生毕竟不可得，为谁行般若？——佛答：为实际故；实际与众生际不二无别。'),
    ('建立实际于实际难', '须菩提白佛言：“世尊！若实际', 3,
     '若实际即众生际，则是建立自性于自性；佛答：以方便力建立众生于实际。'),
    ('何等是方便力·布施', '须菩提白佛言：“世尊！何等是诸', 4,
     '云何立众生于实际而不坏实际相？——佛答：建立众生于布施，说施前际空、后际空、中际空。'),
    ('持戒·除舍杀生', '以方便力故，教众生持戒', 5,
     '教众生舍杀生乃至舍邪见：如汝所分别法，诸法无如是性——持戒果报自性空。'),
    ('忍辱·所瞋谁', '“复次，须菩提！菩萨摩诃萨见众生', 6,
     '教修忍辱：我于何法中瞋？谁为瞋者？所瞋者谁？——性空法中无有所瞋。'),
    ('精进·无懈怠法', '方便力故，见众生懈怠', 7,
     '性空中无懈怠法、无懈怠者——教众生于六度乃至十八不共法中莫懈怠，不堕二法。'),
    ('禅定·莫生乱想', '见众生乱心，以方便力', 8,
     '见众生乱心，教当修禅定生一心：性空中无法可得——若乱、若一心。'),
    ('住性空·自行教人', '般若波罗蜜，住性空，以方便力故', 9,
     '住性空教众生取甘露味：性空不退亦无退者；自行六度亦教人行，从一佛国至一佛国。'),
    # —— 贰 经二 · 性空中求一切种智（10–27）——
    ('性空云何求种智', '须菩提白佛言：“世尊！若诸法性常空', 10,
     '常空中众生、法非法俱不可得，云何求一切种智？——若法性不空，菩萨不依性空成佛。'),
    ('法住相', '“须菩提！若内空性不空', 12,
     '内空性不空则坏空性；性空无住处、无来去，是名法住相——无聚散增减生灭垢净。'),
    ('化四众喻', '“须菩提！譬如佛化作四众', 14,
     '佛化四众说法千万亿劫，化众不得道果——无根本实故；诸法性空亦无根本实事。'),
    ('颠倒中拔出众生', '“须菩提！菩萨摩诃萨亦如是', 15,
     '众生堕颠倒故，拔令住不颠倒；颠倒即无颠倒——但颠倒多、不颠倒少。'),
    ('无漏不如第一义', '“须菩提！亦有诸', 16,
     '四念处等无漏法虽无漏，不如第一义相；为诸法实相性空故求菩提，遍行一切道。'),
    ('甚希有·不坏性空相', '须菩提白佛言：“世尊！甚希有', 18,
     '行是性空法而不坏性空相——色即是性空，性空即是色，乃至菩提与性空不二。'),
    ('无分别云何发心', '须菩提白佛言：“世尊！若一切法空', 20,
     '若一切法无分别，云何发愿我得菩提？——行二相则无菩提，不二不分别即是菩提。'),
    ('菩提何处行', '须菩提白佛言：“世尊！若菩萨摩诃萨', 22,
     '菩提非取故行、非舍故行——菩萨菩提何处行？佛以化人、阿罗汉梦中菩提两问作答。'),
    ('不行十地耶', '“世尊！将无菩萨摩诃萨不行', 24,
     '菩提无处行，岂非不行十地六度？——佛印：不具足诸法，终不得阿耨多罗三藐三菩提。'),
    ('住相具足十地', '“是菩萨摩诃萨住色相中', 25,
     '住色相乃至菩提相中，能具足十地得菩提；诸相常寂灭，世谛故说得菩提。'),
    # —— 叁 论一 · 释「为实际」与十二因缘（28–54）——
    ('先难法·今难众生', '释曰：上品中须菩提种种因缘难', 29,
     '上品难「法空云何有五道」，今难「众生空为谁行般若」——先难法为众生，今难众生为法。'),
    ('实法即实际', '佛答：“为实际故', 30,
     '须菩提意为度众生，佛意为一切实法——众生假名虚诳毕竟不可得，实法即是实际。'),
    ('逆观十二因缘', '菩萨既得苦因缘，复推生因缘', 36,
     '生因缘是有，有因是取，取因缘是爱，爱因缘是受，受因缘是触——从老死逆推至无明。'),
    ('良医灭火喻', '众生过去、现在老死等苦', 47,
     '过去病不可治、现在病不可却，但破未来苦因缘——良医灭火，但为未来火不令更烧。'),
    ('求无明即入实际', '菩萨欲断无明故，求无明体相', 52,
     '以内空外空观内外法，求无明体相时即入毕竟空——求无明体，当下是明，名为实际。'),
    ('蚕丝自缚喻', '观诸法如幻如化，众生颠倒', 53,
     '众生自起烦恼如蚕出丝自裹缚，入沸汤火炙——菩萨知本末皆空而起大悲。'),
    # —— 肆 论二 · 住实际与方便布施门（55–62）——
    ('住实际无咎', '是故住实际无咎', 55,
     '实际毕竟空、众生际不异——为觉悟狂惑颠倒凡夫，故行般若，令众生住实际而不坏实际。'),
    ('实际着实际难', '是时，须菩提更问', 56,
     '众生际实际不异，云何以实际着实际？自性不应自性中住，如指端不能自触指端。'),
    ('复着布施·说施实相', '众生闻已发心，折薄烦恼', 59,
     '从悭中拔出又着布施；福尽受苦、富贵造罪——故为说布施实相：三世皆毕竟空。'),
    ('甘露味甘露果', '菩萨语施者言：“布施等法', 61,
     '布施是初入佛法门；不念不着如布施体相，则得甘露味（八圣道）、甘露果（涅槃）。'),
    # —— 伍 论三 · 性空中行道（63–80）——
    ('安立性空求种智', '须菩提白佛言：“世尊！若一切法性空', 63,
     '性空无法及非法，云何住中求种智？——菩萨安立性空中，能行布施等诸法。'),
    ('十八空自性亦空', '复次，“须菩提！十八空', 65,
     '十八空若性不空是为坏空体——能令一切法空，自不空则为虚诳、堕常边生烦恼。'),
    ('狂人喻·破妄想不破众生', '复次，得诸法实相者', 70,
     '凡夫未得实相，种种忆想分别，如狂人妄有所见——菩萨住性空中但破众生妄想，不破众生。'),
    ('何等是性空·何等是道', '“菩萨不为菩萨道故', 73,
     '第一义中无分别，世谛中有分别：诸法实相名性空；布施乃至八十好，是菩萨道。'),
    ('随意寿命·如幻道', '是菩萨知一切法性空故', 78,
     '知性空故能行种种道度众生；得无生忍入如幻道，一时变化千亿万身，随众生寿命而受形。'),
    ('诸佛唯一道', '佛告须菩提：“一切法性空', 79,
     '一切法性空是诸佛真法：得是法名为佛，说是法名为度众生；离性空则无道无果。'),
    # —— 陆 论四 · 菩提无处行（81–99）——
    ('不坏色等诸法相', '须菩提欢喜白佛言：“甚希有', 81,
     '色实相即是性空，性空云何自坏性空？不作空不空等分别示相，是名不坏。'),
    ('菩提何处得', '须菩提问：“世尊！若诸法性空', 84,
     '诸法性空无别异，菩萨于何处得菩提？——若分别有二相，则不得菩提。'),
    ('取·舍三种分别', '须菩提复问：“若菩提不取中行', 86,
     '取名实法名著行，舍名空法不着行；菩提不取中行、不舍中行——如化人无处行。'),
    ('不行者云何至十地', '须菩提复问：“若不行者', 95,
     '菩提虽无处行，不具足六波罗蜜终不得菩提；不舍色等法，亦不着菩提相。'),
    ('得道时无所得', '佛欲明是事故，反问须菩提', 96,
     '断烦恼得道时，如梦五众、道、道果决定一法不可得——住无相门入道，云何取相？'),
    ('世谛说有菩萨', '佛言：“菩提亦如是，世谛法故', 98,
     '世谛故说有菩萨有色等乃至菩提；菩提中无定法无众生无菩提，观菩提无增无减。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('实际着实际之辩', [
        ('是时，须菩提更问', '实际云何着实际',
         '难：众生际实际不异，即是实际着实际、自性着自性。答：一亦不可得——二法不一不二，毕竟寂灭无戏论。'),
        ('又问：“云何名方便', '云何名方便',
         '答：建立众生于檀中，说施先际后际空中际亦空——知实际的菩萨到众生边；众生复着施，故更说施实相。'),
    ], 63),
    ('菩提行处之辩', [
        ('须菩提问：“世尊！若诸法性空', '性空无别异，何处得菩提',
         '难：诸法性空无别异，菩萨于何处得菩提？——佛可其意：若分别有二相，则不得菩提。'),
        ('须菩提复问：“若菩提不取中行', '不取不舍，当于何处行',
         '答：取是实法名著行、舍是空法不着行；佛反问化人何处行、阿罗汉梦中菩提何处行——无处行。'),
    ], 89),
    ('阿罗汉梦眠之辩', [
        ('问曰：菩提有三种', '何以问「梦中菩提」',
         '难：阿罗汉无梦，佛何以问梦中菩提？——佛以必无处故问，欲明必无行法。'),
        ('问曰：乃至佛犹尚有眠', '佛尚有眠，何以言不眠',
         '引佛命阿难敷僧小眠、萨遮尼干问佛昼眠之答——漏尽无余虽眠不名痴；须菩提言尚不眠，指不为梦眠。'),
    ], 95),
]

# 论中问难（他人/听者发难者）
NANnan = {
    '问曰：若众生及法从本已来无', '问曰：上业何以名“有”', '问曰：乃至佛犹尚有眠',
}

STORIES = []
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 101, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert jing_mk == [1] and lun_mk == [28], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {31, 34, 40, 42, 45, 68, 74, 89, 91}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'
assert all(i not in QCARD | set(CHAIN_MAP) for i in [0, 100]), '锚落在品题上'

CAPTION = {0, 100}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def cap_text(o):
    return o.replace('◎', '').replace('【经】', '').replace('【论】', '').strip()

def seg_block(b, voice, no=None, label=None, note=''):
    o = b['orig'].replace('◎', '')
    inner = bt.mark_inline(bt.termify(html.escape(o), TERMS))
    if '\n' in o:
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
    o = b['orig'].replace('◎', '')
    inner = bt.termify(html.escape(o), TERMS)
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
        o0 = b['orig'].lstrip('◎')
        while open_stack and lr[open_stack[-1]][1] <= i:
            H.append('</div></div>'); open_stack.pop()
        while k < len(lr) and lr[k][0] == i:
            _, _, gname, lab, lead, rno = lr[k]
            H.append(f'<div class="round"><div class="rtag"><span class="rg">{gname}</span>'
                     f'<span class="rl">回合 {rno} · {lab}</span>'
                     + (f'<em class="rn">{lead}</em>' if lead else '')
                     + '</div><div class="rbody">')
            open_stack.append(k); k += 1
        if o0 == '【经】' or o0 == '【论】':
            dj = o0 == '【经】'
            H.append(f'<div class="divider {"d-jing" if dj else "d-lun"}"><span>{"经文" if dj else "论释"}</span></div>')
            jing_mode = dj; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(cap_text(o0)), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if no or len(o0) > 60:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            else:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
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

assert idx('须菩提白佛言：“世尊！若众生') == 2
assert idx('释曰：上品中须菩提种种因缘难') == 29
assert idx('佛言：“菩提亦如是，世谛法故') == 98
s1 = 10
s2 = lun_mk[0]   # 28
s3 = 55
s4 = 63
s5 = 81
assert s1 == 10 and s2 == 28 and s3 == 55 and s4 == 63 and s5 == 81

SEC_BOUNDS = [(0, s1 - 1), (s1, s2 - 1), (s2, s3 - 1), (s3, s4 - 1), (s4, s5 - 1), (s5, 100)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 100
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, True, False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 实际品：为实际故行般若', '经 · 实际品 · ' + zishu(*SEC_BOUNDS[0]),
     '须菩提问：众生毕竟不可得，菩萨为谁行般若？佛答：为实际故——实际与众生际不二无别。'
     '何等是方便力？佛以六度一一作答：建立众生于布施、持戒、忍辱、精进、禅定，'
     '说施前际空、后际空、中际空；住性空中自行十善亦教人行，成就众生次第至一切种智。'),
    ('贰', '经二 · 性空中求一切种智', '经 · 实际品 · ' + zishu(*SEC_BOUNDS[1]),
     '诸法性常空，云何求一切种智？佛答：正因法性不空则坏空性、菩萨不依性空成佛。'
     '化四众说法不得道果——无根本实故；众生堕颠倒故拔令住不颠倒。末三问菩提行处：'
     '非取非舍、化人无处行、阿罗汉梦中无行处；佛印：不具足诸法终不得菩提，世谛故说得菩提。'),
    ('叁', '论一 · 释「为实际」：十二因缘逆观', '论释 · ' + zishu(*SEC_BOUNDS[2]),
     '龙树先判先难法、今难众生；再释佛答「为实际」：初发意为灭众生苦发大悲，寻苦因缘由生故'
     '——从老死逆推：生、有、取、爱、受、触、六入、名色、识、行，齐止无明。'
     '求无明体相即入毕竟空，求无明体当下是明，名为实际；蚕丝自缚喻明众生颠倒。'),
    ('肆', '论二 · 住实际与方便布施门', '论释 · 一回合 · ' + zishu(*SEC_BOUNDS[3]),
     '实际毕竟空、众生际不异——住实际无咎；实际云何着实际？不一不二、毕竟寂灭。'
     '方便者：建立众生于布施，说施三世空；众生从悭拔出复着布施，故为说布施实相'
     '——不念不着，得甘露味（八圣道）、甘露果（涅槃）。'),
    ('伍', '论三 · 性空中行道：诸佛唯一道', '论释 · ' + zishu(*SEC_BOUNDS[4]),
     '住性空云何求种智？安立性空中能行布施等诸法。十八空自性亦空；性空无来无去是名常住法相。'
     '为谁作方便？凡夫如狂人妄有所见——菩萨住性空中但破众生妄想，不破众生。'
     '第一义无分别世谛有分别：实相名性空，万行是菩萨道；从本已来常空，虚空喻，随意寿命如幻行。'),
    ('陆', '论四 · 菩提无处行：化人与阿罗汉梦', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[5]),
     '色实相即是性空，性空不自坏；菩提非取中行非舍中行——佛以化人无处行、阿罗汉梦中菩提'
     '两问作答；阿罗汉有眠不眠之辨、佛现眠受人法。末答：不具足六波罗蜜终不得菩提；'
     '得道时无所得，世谛故说有菩萨。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第九十 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">为实际故行般若 — 方便六度立众生 — 性空求种智 — 十二因缘逆观 — 诸佛唯一道 — 菩提无处行</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 90
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十</b>（实际品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷一整卷释〈实际品〉。眼目一句：<b>实际与众生际不二无别</b>——众生毕竟不可得，
    菩萨「为实际故行般若」；以方便力建立众生于布施、持戒、忍辱、精进、禅定，
    而不坏实际相。论中再以十二因缘逆观解释「为实际」：求无明体相，当下是明，名为实际。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>铜色分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），
    <span class="fu-demo">【论】</span>后是龙树义疏。论中<b>问曰</b>多为龙树自问自答，已升级为问卡；
    「为谁作方便」「有与行」「佛尚有眠」三处是真疑难，标为「问难」。
    左侧<b>节点轨</b>标出全卷三十九重推进。</p>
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
    <p>① 经一「为实际故行般若」与方便六度（20 分钟）→ ② 经二化四众喻与菩提何处行（15 分钟）→
    ③ 论一十二因缘逆观与良医灭火喻（20 分钟）→ ④ 论三狂人喻、虚空喻、诸佛唯一道（20 分钟）→
    ⑤ 论四化人与阿罗汉梦之辩（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">实际与众生际不二</div><div class="sub">为实际故行般若</div><div class="tap">点击展开</div></div>
    <div class="back">众生假名虚诳毕竟不可得，菩萨为一切实法——实际——行般若波罗蜜。实际若异众生际，菩萨不应行般若；今二者不异，为觉悟狂惑颠倒凡夫，令住实际而不坏实际。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">求无明体，当下是明</div><div class="sub">十二因缘逆观 · 齐止无明</div><div class="tap">点击展开</div></div>
    <div class="back">寻苦因缘由生故，从老死逆推：生、有、取、爱、受、触、六入、名色、识、行，齐止无明——更求则无穷堕边见。求无明体相时即入毕竟空：无明相不可得，当下即是明，名为实际。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">菩提无处行</div><div class="sub">非取中行 · 非舍中行</div><div class="tap">点击展开</div></div>
    <div class="back">菩提不色中行、乃至不菩提中行——非取故行、非舍故行，如化人无处行、如阿罗汉梦中菩提无行处。然不具足六波罗蜜诸法终不得菩提；得道时无所得，世谛故说有菩萨。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="众生毕竟不可得，菩萨为实际故行般若——实际与众生际不二无别；为觉悟狂惑颠倒的凡夫，令众生住实际中而不坏实际相。"><b>问一</b>众生毕竟不可得，菩萨为谁行般若？</div>
  <div class="qz" data-a="以方便力建立众生于布施等，说布施前际空、后际空、中际亦空，施者、施报、受者亦空——不念不着布施异相，布施则能取甘露味、得甘露果，而不坏实际相。"><b>问二</b>何等是菩萨的方便力？</div>
  <div class="qz" data-a="如化人无处行、如阿罗汉梦中菩提无行处——菩提非取中行、非舍中行。然不具足十地六波罗蜜终不得菩提；住色相乃至菩提相中，世谛故说得菩提，第一义中无所得。"><b>问三</b>菩提非取非舍，究竟在何处行？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十一</b>　〈照明品(余)〉。实际安立之后，「照明」之义继续展开：菩萨照明诸法实相、趣向萨婆若的深行将在下一卷呈现。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd90-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/90.md 双语对勘版与 split/90.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十</div>',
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
SEC_SHORT = ['壹 经 · 为实际故行般若', '贰 经 · 性空求种智', '叁 论 · 十二因缘逆观',
             '肆 论 · 住实际与方便', '伍 论 · 性空中行道', '陆 论 · 菩提无处行']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(101)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(101)), '有段落未落盘'
assert covered == set(range(101)), f'段落覆盖异常: 缺 {sorted(set(range(101)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, qcards={len(QCARD)}, '
      f'chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
