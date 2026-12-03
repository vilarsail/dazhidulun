#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第七十五 · 灯喻品第五十七之余 / 梦中入三昧品第五十八 / 恒伽提婆品第五十九 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
本卷三品四组经论交替；两组嵌套攻防立回合（「翻覆之辩」：佛反问须菩提心灭更生／如如住／
如能见如；「梦中之辩」：梦三昧有益／梦业集成／梦中回向）。论中九处设问多为龙树自问自答，
升级为问卡；本卷无他宗问难（NANnan 空）。
特例：经一 b11（58 字）虽短但挂链轨，按规则仍渲染声部段而非经文卡。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/75.md')
NOTES = os.path.join(ROOT, 'split/75.notes.md')
OUT = os.path.join(ROOT, 'study/75.html')

sys.argv = ['build_75.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十三重单元 ----------------
CHAIN = [
    # —— 壹 经一 · 灯喻品之余（blocks 4–15）——
    ('初心后心之难', '须菩提白佛言：“世尊！菩萨',
     '初心不至后心、后心不在初心，心心数法不俱——善根凭什么增益而得无上道？'),
    ('灯喻·非初非后燋炷', '譬如燃灯，为用初焰燋炷',
     '非初焰燋炷亦非离初焰，非后焰燋炷亦非离后焰——炷实燋；得道亦非初非后、不离初后。'),
    ('十地具足而得菩提', '具足十地，得阿耨多罗三藐',
     '从初发意行般若，具足干慧地乃至佛地——十地皆佐助成无上道。'),
    ('佛翻覆难·心灭更生', '若心灭已，是心更生不',
     '佛连番反问：心灭已更生不（堕常）？心生是灭相不？灭相是灭不？——二理皆过。'),
    ('如如住·不作实际', '亦如是住，如如住',
     '须菩提答「如如住」；然实际即是涅槃，久贵涅槃故不得即心作实际。'),
    ('无处所行·第一义中行', '世尊！是菩萨摩诃萨如是行',
     '如是行为无处所行——住诸法如中无念处无念者；又答第一义中行，二行不可得故。'),
    ('不取相·不坏相', '不作是念：我当坏诸法相',
     '方便力故于诸法不取相亦不坏相——知一切诸法自相空故，住自相空入三三昧。'),
    ('三三昧成就众生', '见众生作法中行',
     '见作法中行教令无作、我相中行教令行空、一切相中行教令无相——以三三昧成就众生。'),
    # —— 贰 论释一（blocks 17–55）——
    ('问难缘起·不增不减之疑', '“须菩提问佛：以初心得',
     '须菩提上闻诸法不增不减，自生疑：不增不减云何得道？——故作初心后心之难。'),
    ('非初非后·深因缘答', '佛以深因缘法答',
     '但以初心得则初发心便是佛；无初心则无后心——初心集功德，后心具足断烦恼习。'),
    ('灯炷焰三者配释', '“灯”譬菩萨道',
     '灯譬道、炷譬无明烦恼、焰譬初地乃至金刚三昧相应智慧——非一焰而炷燋尽。'),
    ('干慧地·未得禅定水', '“干慧地”有二种',
     '声闻有慧无定故名干慧；菩萨位则初发心乃至未得顺忍。'),
    ('性地·八人·见地·薄地', '“性地”者，声闻人，从暖',
     '性地得顺忍；八人地即无生忍入菩萨位；见地即阿鞞跋致地；薄地烦恼余习皆薄。'),
    ('离欲·已作·辟支·菩萨·佛地', '“离欲地”者，离欲界等',
     '离欲得五神通；已作地成就佛地；菩萨地摄欢喜地至法云地；佛地自地行具足、他地观具足。'),
    ('理穷·答如如住', '佛如是翻覆难',
     '灭相即灭则一心堕二时，不灭实是灭相——二理有过，须菩提自以所证答如如住。'),
    ('不取有无·行于中道', '若取相，是相皆虚诳妄语',
     '取相则堕有法，破相则堕断灭——方便力离有无二边；自相空破一切法相亦自破。'),
    ('邪愿受身·绳系鸟喻', '众生于六道中，种种作愿',
     '放恣造业堕三恶道、修善生欲界、离欲生色界、舍色入无色——皆是邪愿，如绳系鸟绳尽复还。'),
    # —— 叁 论释二 · 梦中入三昧（blocks 68–85）——
    ('离二边答·破昼日', '须菩提意：“若言有益',
     '言有益则梦虚诳般若实法云何增益，言无益则梦中有善——离二边：昼日尚破何况梦中。'),
    ('思是真业·四种法生心', '“业”者，身、口业',
     '业是身口业、思是意业，思是真业；见闻觉知四法生心——梦中所见皆因先所历。'),
    ('昼梦心无异·取相故生', '须菩提意谓：“梦中业实',
     '昼日心梦中心无异，皆因四种生——诸法虽空，凡夫取相则有因缘业生。'),
    ('弥勒不证·涅槃亦空', '复有人言：弥勒以是空',
     '舍利弗以涅槃为证，弥勒知涅槃亦空、无所得故不证——知涅槃相而不取证，名甚深。'),
    ('不见而自得·不生疑', '肉眼、天眼分别取相',
     '是法空无相无作，肉眼天眼分别取相故不见、慧眼无分别亦不见——虽不见亦不疑自得。'),
    # —— 伍 经三 · 净佛世界诸愿（blocks 87–108）——
    ('行檀时见饥寒·发愿净土', '有菩萨摩诃萨行檀波罗蜜',
     '见众生饥寒冻饿衣服弊坏，愿成佛时国土众生衣服饮食如六天——具足檀波罗蜜。'),
    ('六道之名亦无', '见众生有六道别异',
     '愿我国土无六道之名，一切众生皆同一业、修四念处乃至八圣道分。'),
    ('生死边如虚空·无往来', '虽生死道长，众生性多',
     '生死边如虚空、众生性边亦如虚空——是中实无生死往来，亦无解脱者。'),
    # —— 陆 论释三 · 释净土愿（blocks 110–118）——
    ('三种福德·转轮天王', '我今福德、智慧未成就',
     '但行慈悲于众生无益——深行三种福德：作转轮圣王、天王、神通圣人，引导众生住布施。'),
    ('生死虽长·是事皆空', '生死虽长，是事皆空',
     '发愿已疲厌心起名邪忆念——生死如虚空如梦，非实长远；佛智慧亦无量，度亦不难。'),
    # —— 柒 经四 · 恒伽提婆品（blocks 121–126）——
    ('恒伽提婆发愿', '尔时，有一女人，字恒伽',
     '女人从坐起偏袒右肩，发愿尽行六波罗蜜取净佛世界；散华供养，与众生共之回向菩提。'),
    ('微笑放光·授记金花', '劫名星宿，佛号金花',
     '佛知其深心因缘而微笑放光：毕女身受男子形，生阿閦佛国净修梵行——从一佛国至一佛国，未尝不见佛。'),
    ('然灯佛所初发心', '从何处殖德本、种善根',
     '从然灯佛所种善根初发心——如释迦以五华散佛受记，此女闻已发愿，今得果报。'),
    # —— 捌 论释四 · 释女人受记（blocks 128–137）——
    ('良药不择贵贱', '大人有得道分，余人无分',
     '佛法不然，随众生业因缘——良药疗病不择贵贱；佛因其自说而与受记，免人生疑。'),
    ('恒伽提婆·名号供养', '“恒伽”是河名',
     '恒伽是河、提婆名天——父母供恒伽神得此女；生富家闻法信乐，金缕织衣供养上佛。'),
    ('愿女身受记·五碍之辨', '有人言：此女宿世以人多',
     '着欲情多故世世不能转男身；或言宿愿女身受记——经说女人五碍，不说不得受记。'),
]
CHAIN_TOTAL = len(CHAIN)

# 论中设问九处升级为问卡（b68 兼作「梦中之辩」回合首）
QCARD_ANCHORS = [
    '问曰：何以故不说菩萨似辟支佛地', '问曰：若须菩提已说是心如如',
    '问曰：若教化众生令得空便足', '问曰：舍利弗何以故梦难',
    '问曰：弥勒何以但说空而不答', '问曰：有何次第故',
    '问曰：如是大众闻说净国土行', '问曰：何以名为“恒伽提婆”',
    '问曰：是女福德应久转女人',
]

ROUND_GROUPS = [
    ('翻覆之辩', [
        ('须菩提尊重是法故叹言',
         '心为住、为灭耶？——佛反问',
         '须菩提叹因缘法甚深；佛依六情所见生灭反问：心灭已更生不？心生是灭相不？灭相是灭不？'),
        ('佛如是翻覆难',
         '理穷而答：如如住，不作实际',
         '灭相即灭则一心堕二时，言不灭实是灭相——二理皆过；自以所证智慧答「如如住」，佛追问心可作实际不。'),
        ('须菩提不能遍知故',
         '如深不？如能见如不？',
         '如是一相不二、无所知；心忆想分别、有所知——不住如、法性、实际，才是真行深菩萨道。'),
    ], 42),
    ('梦中之辩', [
        ('问曰：舍利弗何以故梦难',
         '梦中入三昧，有益于般若不？',
         '梦虚诳如狂、三三昧是实法——须菩提离二边答：般若不分别昼夜，昼日尚破何况梦中。'),
        ('舍利弗闻须菩提所说',
         '梦中所作业，有集成不？',
         '梦心眠覆微弱不能集成；觉时善恶心和合方能助成——昼日心中梦中无异，取相故有。'),
        ('舍利弗复问：“若菩萨',
         '梦中六度回向，是实回向不？',
         '须菩提转问弥勒；弥勒以无二无别不答——如舍利弗不见得阿罗汉法，菩萨得无生忍亦不生疑。'),
    ], 85),
]

# 本卷设问皆论主自设（或代弟子发问以释义），无他宗问难
NANnan = set()

STORIES = []   # 恒伽提婆授记为经文场景，按经声部呈现
PREF_LEADS = {}

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 139, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'
assert not [i for i, b in enumerate(BLOCKS) if not b['trans']], '有无译文块'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

DIVJ = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【经】')]
DIVL = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('【论】')]
assert DIVJ == [3, 57, 86, 120], f'经标记异常: {DIVJ}'
assert DIVL == [16, 67, 109, 127], f'论标记异常: {DIVL}'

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
assert not (QCARD & set(DIVJ + DIVL)), '问卡不得落在分隔条块'

CAPTION = {0, 1, 2, 56, 119, 138}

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
            jing_mode = True; RENDER_LOG.append((i, 'divider')); continue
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
            if len(o0) <= 60 and no is None:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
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

s0, s1, s2, s3 = 0, DIVL[0], 56, DIVL[1]
s4, s5, s6, s7 = DIVJ[2], DIVL[2], 119, DIVL[3]
assert s0 == 0 and s1 == 16 and s2 == 56 and s3 == 67 and s4 == 86
assert s5 == 109 and s6 == 119 and s7 == 127

SEC_BOUNDS = [(0, 15), (16, 55), (56, 66), (67, 85), (86, 108), (109, 118), (119, 126), (127, 138)]
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
assert SEC_BOUNDS[-1][1] == 138

SECTIONS = [
    ('壹', '卷首 · 灯喻品之余【经】', '经文 · 十二段',
     '须菩提难佛：初心不至后心，善根云何增益而得无上道？佛举灯喻——非初焰燋炷亦非离初焰，'
     '非后焰燋炷亦非离后焰；具足十地而得菩提。佛更翻覆难须菩提：心灭已更生不？心生是灭相不？'),
    ('贰', '论释一 · 释灯喻与十地', zishu(*SEC_BOUNDS[1]) + ' · 论释 · 一回合',
     '龙树释问难缘起与灯喻现证：灯譬道、炷譬无明、焰譬初地乃至金刚三昧智慧；'
     '逐地配释干慧地至佛地二种。佛翻覆之难须菩提理穷而答如如住——末明不取有无二边、'
     '以三三昧断众生邪愿、我我所与诸相。'),
    ('叁', '梦中入三昧品【经】', '经文 · 九段',
     '舍利弗问：梦中入三三昧有益于般若不？梦中所作业有集成不？梦中六度回向是实回向不？'
     '须菩提转问弥勒；弥勒以一切法无二无别、不见能答所答——不答之答。'),
    ('肆', '论释二 · 释梦中之辩', zishu(*SEC_BOUNDS[3]) + ' · 论释 · 一回合',
     '梦虚诳如狂、三三昧是实法——须菩提离二边答：般若不分别昼夜，昼日尚破何况梦中。'
     '梦业眠覆不能集成、觉时和合助成；昼日心中梦中无异，取相故有。弥勒知涅槃亦空、'
     '无所得故不证——知涅槃相而不取证，名甚深。'),
    ('伍', '经三 · 净佛世界诸愿', '经文 · 二十二段',
     '行六波罗蜜时见众生饥寒短命、瞋恚懈怠、愚痴邪见、三聚六道、株杌沟坑、四姓主名、'
     '无通无光短寿无相好——一一致愿：我作佛时令我国土无如是事，乃至无其名；'
     '末结生死边如虚空，实无往来。'),
    ('陆', '论释三 · 释净土愿', zishu(*SEC_BOUNDS[5]) + ' · 论释',
     '次第之义：得无生忍受记已，唯余净佛世界成就众生二事。见饥寒者深行三种福德，'
     '作转轮圣王、天王、神通圣人引导众生；发愿已疲厌心起名邪忆念——生死如虚空如梦，不应生厌。'),
    ('柒', '恒伽提婆品【经】', '经文 · 六段',
     '女人恒伽提婆于大众中发愿尽行六波罗蜜、取净佛世界；散华供养，佛微笑放光授记：'
     '未来劫名星宿、佛号金花，毕女身生阿閦佛国——从一佛国至一佛国，未尝不见佛。'),
    ('捌', '论释四 · 释女人受记', zishu(*SEC_BOUNDS[7]) + ' · 论释',
     '何以但一女人发愿？——良药疗病不择贵贱，随业因缘皆得受记。恒伽提婆名号因缘；'
     '着欲情多故世世女身；经说女人五碍而不说不得受记——末结阿难叹未曾有：少法而得大果报。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷第七十五 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第七十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">灯喻非初非后 — 十地具足 — 如如住 — 梦中三昧 — 净佛世界诸愿 — 恒伽提婆受记</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷七十五：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 75
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷七十五</b>（灯喻品之余 · 梦中入三昧 · 恒伽提婆）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷七十五</b>，三品连释：<b>灯喻品</b>之余——初心后心不俱，云何得道？佛举<b>灯喻</b>作答；<b>梦中入三昧品</b>——梦是虚诳，梦中所修有益否？<b>恒伽提婆品</b>——一位女人发愿净佛世界，佛微笑授记，当来作金花佛。</p>
  </div>
  <div class="icard">
    <h3>怎么读两组「回合」？</h3>
    <p>本卷有两组嵌套攻防：<b>「翻覆之辩」</b>——佛反问须菩提心灭更生不、灭相是灭不，须菩提理穷而答「如如住」；<b>「梦中之辩」</b>——舍利弗三难梦中修行，须菩提离二边答，再转弥勒不答。论中另九处设问升级为问卡。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-jing"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 精读<b>灯喻</b>与初心后心之难（20 分钟）→ ② 十地二种配释速览（10 分钟）→ ③ 翻覆之辩三回合（15 分钟）→ ④ 梦中之辩三回合（15 分钟）→ ⑤ 净土诸愿选读「无六道之名」「生死边如虚空」（15 分钟）→ ⑥ 恒伽提婆受记（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">非初非后而燋炷</div><div class="sub">灯喻 · 十地佐助</div><div class="tap">点击展开</div></div>
    <div class="back">断惑不由孤立的一念：但以初心得则初发心便是佛，无初心则无后心——初心集种种无量功德，后心具足故能断烦恼习。灯譬道、炷譬无明、焰譬初地乃至金刚三昧智慧，十地皆佐助成无上道。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不取相、不坏相</div><div class="sub">离有无二边 · 三三昧度生</div><div class="tap">点击展开</div></div>
    <div class="back">取相则堕有法，破相则堕断灭——方便力故不作「我当坏诸法相」之念，住自相空入三三昧：无作断众生邪愿（绳系鸟喻）、空断我我所、无相断诸相，以三三昧成就众生。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">生死如虚空，不生疲厌</div><div class="sub">净佛世界 · 女人亦得受记</div><div class="tap">点击展开</div></div>
    <div class="back">见不净世界相而致愿净佛世界；发愿已疲厌心起名邪忆念——生死边如虚空、众生性边亦如虚空，实无往来无解脱者。恒伽提婆一女人散华发愿，佛即微笑授记：良药疗病不择贵贱。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="如灯炷非独初焰燋、亦不离初焰，非独后焰燋、亦不离后焰——初心集功德、后心具足断烦恼习；从初发意行般若，具足干慧地乃至佛地，十地皆佐助成无上道。"><b>问一</b>灯喻如何答「初心后心不俱，善根云何增益」之难？</div>
  <div class="qz" data-a="梦心眠覆、不自在故无有势力，不能集成果报；觉时善恶心和合方能助成。昼日心中梦中无异，皆因见闻觉知四种生——凡夫取相则有因缘业生，不取相则无。"><b>问二</b>梦中所作的业，有集成（招感果报）吗？</div>
  <div class="qz" data-a="弥勒知见二人各有所执、不能通达，故不答；或言弥勒正以空答——我不见是法可答、不见能答者，不见授记人、授记法与授记处，一切法无二无别；「如我所说法，如是不证」。"><b>问三</b>舍利弗问梦中回向，弥勒为什么「不答」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷七十六</b>　〈学空不证品〉第六十。阿罗汉以空故不证、菩萨以空故不证——同是学空，何以取舍大异？贤吉菩萨受记与诸三昧相助，深行方便将次第展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd75-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/75.md 双语对勘版与 split/75.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷七十五</div>',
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
SEC_SHORT = ['壹 灯喻品余·经', '贰 论释·灯喻与十地', '叁 梦中入三昧·经', '肆 论释·梦中之辩',
             '伍 经·净土诸愿', '陆 论释·释净土愿', '柒 恒伽提婆·经', '捌 论释·女人受记']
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
assert not (set(range(139)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(139)), '有段落未落盘'
assert covered == set(range(139)), f'段落覆盖异常: 缺 {sorted(set(range(139)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}({len(ROUND_GROUPS)}组), '
      f'qcards={len(QCARD)}, chains={CHAIN_TOTAL}, 覆盖={len(covered)}/{len(BLOCKS)})')
