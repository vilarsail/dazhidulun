#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十八 · 愿乐品+称扬品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
本卷为经论交替卷（愿乐64 / 称扬65前段），论中八处设问皆为龙树自问自答，
以问卡呈现（build_58/71 先例），不立回合组；沙弥喻为论内故事区。
"""
import os, sys, re, html, importlib.util
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/78.md')
NOTES = os.path.join(ROOT, 'split/78.notes.md')
OUT = os.path.join(ROOT, 'study/78.html')

sys.argv = ['build_78.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

MARKS = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕㉖㉗㉘㉙㉚㉛㉜㉝㉞㉟㊱㊲㊳㊴㊵㊶㊷㊸㊹㊿'

# ---------------- 语义层：本卷五十四重推进 ----------------
CHAIN = [
    # —— 壹 经一：愿乐品 · 帝释散华发愿 ——
    ('帝释念·出一切众生之上', '尔时，释提桓因',
     '帝释念：菩萨行六度乃至十八不共法时已出一切众生之上，何况成佛——众生应愿乐。'),
    ('散华发愿·不生退转念', '尔时，释提桓因以天曼陀罗华',
     '以散华福德回向：求佛道者令具足佛法；终不生一念令菩萨退转堕二乘。'),
    ('四弘誓愿', '“世尊！我愿诸菩萨倍复精进',
     '愿诸菩萨倍精进：自度亦度未度者，自脱亦脱未脱者——见众生生死苦故。'),
    ('三问随喜福德', '“世尊！善男子、善女人于初发意',
     '于初发意、久行、阿鞞跋致、一生补处菩萨功德随喜——各得几许福德？'),
    ('随喜福德不可称量', '佛告释提桓因：“憍尸迦',
     '四天下、三千大千世界尚可称知斤两；一分发渧海水可知滴数——随喜福德皆不可数知。'),
    ('不随喜者皆魔眷属', '释提桓因白佛言：“世尊！若众生',
     '帝释言：心不随喜菩提者皆是魔眷属，从魔中来——发心菩萨为破魔境界故生。'),
    # —— 贰 经一：心如幻与无分别 ——
    ('心如幻之难', '须菩提白佛言：“世尊，是心如幻',
     '须菩提难：是心如幻，云何能得阿耨多罗三藐三菩提？——全卷争点。'),
    ('幻心不可见', '佛告须菩提：“于汝意云何？汝见',
     '佛反问：汝见是心如幻不？——不见幻、不见心；离幻离心亦不见更有法得菩提。'),
    ('毕竟离·不堕有无', '“世尊！我不见更有法、何等法可',
     '法相毕竟离故不堕有无；般若乃至菩提皆毕竟离，不应修不应坏，无有法可得。'),
    ('以离得离之难·佛印可', '“世尊！若般若波罗蜜毕竟离者，',
     '二俱毕竟离，云何能有所得？佛印可：正以毕竟离故能得；非毕竟离即不名般若。'),
    ('所行义甚深', '须菩提白佛言：“世尊！菩萨摩诃',
     '须菩提叹所行义甚深；佛印：菩萨能为难事——行是深义而不证二乘。'),
    ('不为难·无所得行', '须菩提白佛言：“世尊！如我从佛',
     '须菩提言不为难：不得义可作证、不得般若作证、无作证者——是名无所得行。'),
    ('三喻无分别', '“世尊！譬如虚空不作是念',
     '虚空、幻人、镜像三喻：皆不作「谁近谁远」念——般若中无分别，二乘远萨婆若近之念亦无。'),
    ('五度亦无分别', '舍利弗问须菩提：“但般若波罗蜜',
     '舍利弗接问：禅乃至檀波罗蜜亦无分别？——五度皆无分别。'),
    ('六道差别之难', '“须菩提！若色无分别，乃至无为',
     '舍利弗难：一切法无分别，云何分别有六道生死、须陀洹乃至诸佛？'),
    ('颠倒故有六道', '须菩提报舍利弗：“众生颠倒因缘',
     '众生颠倒造业随业受六道身；须陀洹乃至佛道皆是无分别故有——应行无分别般若。'),
    # —— 叁 论释一：发心胜与沙弥喻 ——
    ('发心胜未发心', '众生有二种：一者、发心',
     '众生有发心未发心二种——发心者种无量佛因、欲度众生；余者但自求乐。'),
    ('频伽在壳喻', '发心菩萨有二种：一者、行诸波罗',
     '发心菩萨二种：行道者胜——如频伽鸟在壳未发声已胜诸鸟；如转轮太子在胎已胜诸子。'),
    ('沙弥发心·师失衣钵', '譬如一六神通阿罗汉，将一',
     '全卷最生动的故事：沙弥一发佛心，师即夺钵自担；退念小乘，师复还钵令担——如是至三。'),
    ('胜名但就一事', '复次，胜名不必一切事中皆胜',
     '胜名不必一切事中皆胜——但「一发心欲作佛度众生」为胜；如以飞言，鸟胜于人。'),
    ('二边之辩', '小乘人言：“乃至补处菩萨，尚不',
     '小乘言补处不胜沙弥，大乘论言发大乘心者胜二乘解脱——二边之论。'),
    ('初发心胜·中道', '是名二边，离是二边，名为中道',
     '离二边名中道；以其有义理实故应当取——初发心时便胜一切众生，何况成佛。'),
    ('人中善利·寿命中最', '“闻萨婆，若信者，得人中善利',
     '四种解「善利」；众生有命根与智慧命二种命——得智慧命故寿命中最，何况发心。'),
    ('散华显不着福', '答曰：虽不可与人，然自令心好',
     '罪福不可与人，然自令心好；帝释以随喜心与求佛道者——显此不着福。'),
    ('初发随喜·久行随喜之疑', '尔时，会中众生有作是念：“若如',
     '会中疑：初发心随喜与久行随喜有何差别？帝释为解众疑而问佛——近佛道者随喜福多。'),
    ('不随喜者从魔天来', '是时，帝释欢喜故白佛言：“世尊',
     '闻功德不随喜者是魔民、从魔天来——在魔境界积集恶心故；随喜心能破魔界。'),
    ('常值诸佛·六情不受恶尘', '佛可帝释意已，更称说随喜功德',
     '常忆念十方诸佛功德随喜故疾得见佛；深心欲令众生离苦——六情初不受恶尘。'),
    # —— 肆 论释二：毕竟离之辩 ——
    ('取空相难佛', '须菩提闻已，取是空无有心相难佛',
     '须菩提取空无有心相难佛：是心非心如幻，云何得菩提？佛反问：汝见空心如幻不？'),
    ('二离相得之难·佛印', '“世尊！今般若波罗蜜毕竟离，阿',
     '如以指触虚空——虚空无触，指不能触，何况二皆无触；佛印可：随诸法实相说故。'),
    ('行甚深义·不证二乘', '须菩提知佛所说甚深相，是故白佛',
     '能如是行则是行甚深义；佛可：一心以利智深入空而不证涅槃——是则为难。'),
    ('世谛·第一义各说', '是名菩萨无所得行；住是行中',
     '佛以世谛说难，须菩提以第一义谛说不难——对机不同，非相违也。'),
    ('譬喻明毕竟空', '此中说虚空等譬喻，此诸譬喻，为',
     '虚空等喻为明了毕竟空义——般若虽空，若有所修能成其事，如木人随作皆成。'),
    ('四河未会大海', '舍利弗问须菩提：“但般若无分别',
     '初发心未得无生忍者有分别——如四河未会大海则有别名，入海则无差别。'),
    ('空是实本·颠倒差别', '“业果报”者，所谓六道',
     '空、无所分别是其实本；但以颠倒不实故有六道差别——断三结亦因无分别法生。'),
    ('恒沙诸佛同无分别', '此中说因缘：“非但现在无分别',
     '非但现在无分别——过去恒河沙诸佛分别断尽入无余涅槃；行无分别般若得无分别菩提。'),
    # —— 伍 经二：称扬品 ——
    ('行真实法之问', '舍利弗语须菩提：“菩萨摩诃萨行',
     '舍利弗问：行般若为行真实法、为行无真实法？——须菩提答：无真实不可得，何况真实。'),
    ('天子念·应作礼', '尔时，欲、色界诸天子作是念',
     '天子念：发菩提心、行于等法、不作实际证、不堕二乘者——应当为作礼。'),
    ('大誓庄严·度不可得众生', '须菩提语诸天子：“诸菩萨摩诃萨',
     '须菩提语天子：于等法不证二乘不为难——知众生毕竟不可得而度之，是乃为难。'),
    ('与虚空共斗', '“为利益无所有众生故而大庄严',
     '为利益无所有众生而大庄严，如欲与虚空共斗——众生离故，大誓亦离。'),
    ('闻法不惊·色离即众生离', '“若菩萨摩诃萨闻是法，心不惊、',
     '闻是法心不惊不没即是行般若——色离即是众生离，色离即是六度离。'),
    ('心不没·无所有故', '佛告须菩提：“何因缘故，菩萨摩',
     '佛问何以心不没？须菩提答：般若无所有故不没、离故不没、寂灭故不没——没者没处皆不可得。'),
    # —— 陆 论释二：释称扬品 ——
    ('须菩提乐深空', '“真实法”者，审定、不变异，即',
     '真实法即审定不变异、可取可着；须菩提常乐深空心无障碍——故答行无真实。'),
    ('能行第一深义故礼敬', '尔时，欲、色界诸天子欢喜言',
     '天子欢喜：发菩萨心者皆应礼敬——能为难事，能行第一深义而不作证。'),
    ('一难一不难', '须菩提语诸天子：“菩萨于平等法',
     '平等法无为非所著处，众生虚诳假名是所著处——于颠倒着处能不着，是乃为难。'),
    ('调马见影不惊', '以是故，如是说：“众生空故，大',
     '众生空故大庄严亦空，庄严空而能发心为难——如调马自见影不惊，知影从身出故。'),
    ('法空故无怖畏处', '“色等法离故，众生亦离”',
     '众生空而法不空应有怖畏；法亦空则无生怖畏处——二空不畏，是真行般若。'),
    ('试问·须菩提为说法主', '复次，是第一平等义甚深难得',
     '第一平等义甚深，深处应没而不没——故佛试问；且佛以须菩提为说法主。'),
    ('为不敢问者命须菩提', '答曰：众中有人以佛智慧无量无边',
     '众中有人以佛智无量、自顾有量，有疑不敢问——为是人故命须菩提说。'),
    ('威德重不敢问', '答曰：大菩萨智慧亦大，不可思议',
     '大菩萨威德重，亦不敢问难；且阿罗汉辟支佛佛三界无明永尽故能如实说法。'),
    ('乐空偏善说空', '答曰：是事先已答，所谓“须菩提',
     '舍利弗智慧第一何以不命？——须菩提乐于空行、偏善说空，般若多说空故。'),
    ('无所有故不惊没', '须菩提白佛：“一切法毕竟空无所',
     '无所有故自相离、常寂灭故无忆想分别——没者、没处、没法皆不可得。'),
    ('三种天作礼之由', '众生多信有此天故，须菩提说言',
     '众生多信此天故说作礼；三种天但自求乐，菩萨舍自乐欲利益众生——礼不足贵。'),
    ('十方诸佛所念', '“须菩提！菩萨若能如是行般若，',
     '光音遍净广果净居诸清净天皆作礼；十方诸佛亦念是菩萨——当知如佛，必至佛道不退。'),
]
CHAIN_TOTAL = len(CHAIN)

# 本卷八处设问皆为龙树自问自答，不立回合组——以问卡呈现
QCARD_ANCHORS = [
    '问曰：诸阿罗汉、辟支佛及五通',
    '问曰：罪福不可以与人，虽欲与亦',
    '问曰：佛说言“难”，须菩提言“',
    '问曰：于平等法而不证，众生毕竟',
    '问曰：佛是一切智人，何以问弟子',
    '问曰：佛为一切智，何以不自为说',
    '问曰：若尔者，何以不令大菩萨说',
    '问曰：若尔者，舍利弗智慧第一，',
]
ROUND_GROUPS = []

# 问难（代他宗发难者）：二乘不服、散华与人、师弟子相违、二空均等
NANnan = {
    '问曰：诸阿罗汉、辟支佛及五通',
    '问曰：罪福不可以与人，虽欲与亦',
    '问曰：佛说言“难”，须菩提言“',
    '问曰：于平等法而不证，众生毕竟',
}

# 故事区间：沙弥发心喻（论内叙事）
STORIES = [('譬如一六神通阿罗汉', '师复以衣钵囊还与沙弥令担')]
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 112, f'段落数异常: {len(BLOCKS)}'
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
assert DIVJ == [3, 75], f'经标记异常: {DIVJ}'
assert DIVL == [29, 85], f'论标记异常: {DIVL}'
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

CAPTION = {0, 1, 2, 74, 111}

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

s0, s1, s2, s3, s4, s5 = 0, 13, DIVL[0], 74, DIVL[1], 85
assert s0 == 0 and s1 == 13 and s2 == 29 and s3 == 74
assert s4 == 85 and s5 == 85

SEC_BOUNDS = [(0, 12), (13, 28), (29, 43), (44, 73), (74, 84), (85, 111)]
SEC_STARTS = [a for a, _ in SEC_BOUNDS]
assert SEC_STARTS == sorted(SEC_STARTS), 'SEC_STARTS 非单调递增'
assert SEC_BOUNDS[-1][1] == 111
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'

SECTIONS = [
    ('壹', '卷首 · 经一：愿乐品 · 帝释散华发愿', '经文 · 九段',
     '换题〈愿乐品〉。帝释念菩萨行六度已出一切众生之上，遂散曼陀罗华发愿：求佛道者令具足佛法；'
     '愿诸菩萨倍精进，自度亦度未度者。继而三问：于初发意、久行、不退、补处菩萨功德随喜得几许福德？'
     '佛答：四天下尚可称量，随喜福德不可称量——不随喜者，从魔中来。'),
    ('贰', '经一 · 心如幻与无分别', '经文 · 十六段',
     '须菩提难：是心如幻，云何能得菩提？佛反问：汝见是心如幻不？——不见幻、不见心、不见更有法。'
     '「以离得离」之难，佛印可：正以毕竟离故能得。须菩提连设虚空、幻人、镜像诸喻：'
     '行般若者不见二乘远、萨婆若近——般若中无分别故；舍利弗难：一切法无分别，云何有六道差别？'),
    ('叁', '论释一 · 发心胜与沙弥喻', zishu(*SEC_BOUNDS[2]) + ' · 沙弥故事',
     '龙树释「发心胜一切众生」：发心者种无量佛因、欲度众生故胜；阿罗汉虽漏尽不如初发心——'
     '如转轮太子在胎已胜诸子，频伽鸟在壳已胜众鸟。中段插入本卷最生动的故事：'
     '六通阿罗汉携沙弥行路，沙弥一发佛心，师即夺钵自担；沙弥退念小乘，师复还钵令担——如是至三。'),
    ('肆', '论释二 · 随喜回向与毕竟离', zishu(*SEC_BOUNDS[3]) + ' · 问卡二',
     '帝释散华何以言「以此福德令求佛道者具足佛法」？——罪福不可与人，然自令心好，且显不着福。'
     '释随喜差别：近佛道者随喜福多；不随喜者从魔天来，随喜心能破魔界。'
     '下半转入须菩提「是心如幻」之难与「以离得离」之辩：佛知须菩提随实相说，印可「善哉」。'),
    ('伍', '经二 · 称扬品：真实法与大誓庄严', '经文 · 九段',
     '换题〈称扬品〉。舍利弗问：行般若是行真实法、还是无真实法？须菩提答：无真实不可得，何况真实！'
     '天子念发心者应作礼；须菩提进一层：于等法不证二乘不为难——大誓庄严度无量众生、'
     '知众生毕竟不可得而度之，是乃为难：如与虚空共斗。'),
    ('陆', '论释三 · 释称扬品', zishu(*SEC_BOUNDS[5]) + ' · 问卡六',
     '龙树释「真实法」：审定不变异即可取着；须菩提乐深空故答无真实。释一难一不难：'
     '众生虚诳假名是所著处，平等法无为非所著处——于颠倒着处能不着为难，如调马见影不惊。'
     '末连答四问：佛何以试问、何以不命大菩萨与舍利弗？——须菩提乐空偏善说空故。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十八 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">帝释散华发愿 — 随喜不可称量 — 心如幻 — 毕竟离 — 沙弥发心喻 — 大誓庄严 — 与虚空共斗</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十八：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 78
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十八</b>（愿乐品 · 称扬品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十八</b>，含两品：<b>愿乐品</b>——帝释散华发愿，随喜福德不可称量，不随喜者从魔天来；须菩提「心如幻」之难与「毕竟离」之辩；<b>称扬品</b>前段——行真实法之问，大誓庄严度不可得众生，「与虚空共斗」。论中夹一个家喻户晓的<b>沙弥发心</b>故事：一发佛心，阿罗汉师即夺钵自担。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经 + 论」交替？</h3>
    <p>铜色分隔条「经文」后是被注释的<b>经文</b>（帝释、须菩提、舍利弗的对话现场）；朱色「论释」后是<b>龙树的义疏</b>，以「问曰／答曰」推进——本卷八处设问皆为龙树自问自答，已升级为问卡。<span class="fu-demo">复次</span>表示再补充一条理由，左侧<b>节点轨</b>标出全卷五十四重推进。</p>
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
    <p>① 帝释散华发愿与三问随喜（15 分钟）→ ② <b>沙弥发心</b>故事（10 分钟）→ ③ 心如幻与「以离得离」之辩（20 分钟）→ ④ 三喻无分别与六道差别（15 分钟）→ ⑤ 称扬品「与虚空共斗」（15 分钟）→ ⑥ 调马见影与说法主四问（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">随喜破魔界</div><div class="sub">不随喜者从魔天来</div><div class="tap">点击展开</div></div>
    <div class="back">随喜福德不可称量——四天下尚可称知斤两，一分发渧海水可知滴数，随喜心福德皆不可数知。心不随喜菩提者是魔眷属、从魔天来：在魔境界积集恶心故。随喜心能破魔界，故求佛道者当以随喜回向菩提。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">正以毕竟离故能得</div><div class="sub">非不因般若 · 亦不以离得离</div><div class="tap">点击展开</div></div>
    <div class="back">般若乃至菩提皆毕竟离，如以指触虚空——无触不能触，何况二皆无触。但佛印可：正以毕竟离故能得菩提；若非毕竟离，则不名般若波罗蜜。无所有法中，不见能得者、所得法——是名无所得行。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">与虚空共斗</div><div class="sub">众生不可得而度之，是乃为难</div><div class="tap">点击展开</div></div>
    <div class="back">于等法不证二乘不为难——平等法无为，非所著处；知众生毕竟不可得而誓愿度之是乃为难——众生虚诳假名，是所著处。为利益无所有众生而大庄严，如与虚空共斗；菩萨闻此不惊不没，如调马见影不惊。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="四天下、三千大千世界尚可称知斤两，一分发渧取海水可知滴数，而随喜福德不可称量、不可数知——因为随喜心缘一切众生与诸佛善根，种于无量无边福田。"><b>问一</b>随喜福德何以「不可称量」？</div>
  <div class="qz" data-a="佛以世谛故说「难」——有人闻难事则发心；须菩提以第一义谛故说「不难」——不得甚深义一定相可作证，无所得故无所难。对机不同，非师弟子相违。"><b>问二</b>佛说「难」、须菩提说「不难」，何以不相违？</div>
  <div class="qz" data-a="诸法虽毕竟空无分别，但众生狂颠倒心造身口意业、随业受六道身——空与无分别是实本，颠倒不实故有差别；如四河未会大海则有别名，入海则无差别。"><b>问三</b>一切法无分别，云何有六道差别？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十九</b>　〈称扬品之余 · 嘱累品〉第六十六。佛说「二法魔不能坏」——观一切法空、不舍一切众生；本卷最重的嘱累将登场：佛以般若嘱累阿难，三千大千世界众生尽得阿罗汉，不如以般若一句教菩萨。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd78-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/78.md 双语对勘版与 split/78.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十八</div>',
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
SEC_SHORT = ['壹 愿乐品·帝释散华发愿', '贰 心如幻与无分别', '叁 发心胜与沙弥喻',
             '肆 随喜回向与毕竟离', '伍 称扬品·大誓庄严', '陆 释称扬品']
for k, short in enumerate(SEC_SHORT):
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{short}</a>')
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
covered.add(111)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(112)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(112)), '有段落未落盘'
assert covered == set(range(112)), f'段落覆盖异常: 缺 {sorted(set(range(112)) - covered)}'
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
