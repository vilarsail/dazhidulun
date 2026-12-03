#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷四十二 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、find_from 重复标记、
 qcard 链号轨、jing_next 持续到【论】才复位（卷 32 先例）；
 节界锚点 SEC_STARTS 单调断言 fail fast（卷 37 先例）；
 卷 41 先例：SEC_STARTS 只取章首、J[0] 不作节界）

用法（在项目根目录运行）：
    python3 study/build_42.py split/42.md split/42.notes.md study/42.html

数据：
    split/42.md        原文＋白话逐段对照
    split/42.notes.md  ① 术语　释义……（本卷实际 48 条，①—㊺）
输出：
    study/42.html      单文件自包含教学页（一卷一页）

卷四十二结构（通读 split/42.md 后手工标注；释集散品第九之上，一卷一品、
经论交替六组）：
    章壹   不觉不得——须菩提心悔：不见菩萨行般若、不得诸法集散，「是字
           不住亦不不住」；重说之辩（四种爱·小草大树）；未行般若有菩萨耶
           （非本有今无·遮断灭）；心悔二因缘；集散相与田上谷喻；集散不可
           得；车喻名字无住处；一五之辩（非不住·护二谛）；说火烧口；
           五众重说·十喻但五；离寂灭不生种种别；虚空凿户牖喻
    章贰   异门破名——名字于五受阴乃至十八不共法中不可说（虚空·四大·
           圣名·佛名皆不可说）；异门之辩（小儿镜中像喻·地破）；阿鞞跋致
           性中住（小儿贵性中生）
    章叁   不住门——色即是空空即是色，色乃至六度中不应住；谦让门与不住
           门；般若种种名字（观修相应合入习住）；不住之辩二回合（着法爱
           心难遣·无相三昧鸟飞喻·不住而不入灭定）
    章肆   字门与神通——文字字门、诸神通中不应住；二种菩萨；一字门
           （闻「阿」字知诸法无生）；文字陀罗尼
    章伍   不住于行·不受三昧——色无常乃至如相实际陀罗尼三昧门不应住；
           无方便以吾我心住是作色行；不受三昧广大之用；萨婆若慧亦不受
           （十八空）；不受之辩四回合（善无记何故不住·热金丸喻·二种着·
           迦叶闻乐不安★·十八空观）
    章陆   先尼梵志——先尼信般若不取相，四处求智不可得，此彼岸不度；
           何因缘说先尼（引证小乘尚有法空）；先尼诣佛问六师生处、佛
           破如去我见、得道出家证阿罗汉★；论议（初信·一五之辩·秤喻）；
           世间即是涅槃相，一相无相

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 故事标「缘」一处：先尼梵志诣佛问六师生处→佛破如去→得道出家证阿罗
    汉（删若婆婆罗门知食乳糜当成佛起，至鬓发自堕证阿罗汉止）；故事内
    问答（问佛言／佛告先尼／答言）保守并入叙事声部，不拆「对」；
  · 他宗问难判定五处：「有集散相何以言不觉不得」（论与经文张力）、「和
    合未散时应有名字」（破不可得宗）、「地水火风实法云何但名字」（实有
    论者之难）、「观无常苦空有何咎而强破五众」（难破法太过）、「二乘不受
    何云不共」（声闻立场之难）；重说型与释名型设问不标问难；
  · 九组嵌套攻防：重说之辩（2）·集散之辩（1）·名字之辩（2）·五喻之辩
    （2）·不集不散之辩（1）·异门之辩（1）·不住之辩（2）·不受之辩（4）
    ·先尼之辩（2），共 17 回合；30 目设 rail（含经文二目：假名不可说、
    先尼之信）；17 个问曰全部是回合首块 → 17 张问卡。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '42.md')
    NOTES = os.path.join(BASE, 'split', '42.notes.md')
    OUT   = os.path.join(BASE, 'study', '42.html')

# ---------------- 1. 解析正文块 ----------------
PUNCT_TURN = '。？！；：”'   # 问曰：/答曰： 之前出现这些字符，才算对话轮换标记

def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段。
    只在对话轮换处切——问曰：/答曰： 须居段首，或紧邻句末标点；
    「尔时，世尊以偈答曰：」「摩犍提问曰：」式的行文标记不切（否则碎块+译文重复）。"""
    marks = [m.start() for m in re.finditer(r'问曰：|答曰：', orig)]
    cuts = sorted({0} | {m for m in marks if m == 0 or orig[m - 1] in PUNCT_TURN})
    pieces = [orig[a:b] for a, b in zip(cuts, cuts[1:] + [len(orig)]) if orig[a:b]]
    if len(pieces) <= 1:
        return [(orig, trans)]
    tps = [t for t in re.split(r'(?=(?:问：|答：))', trans) if t] if trans else []
    if len(tps) == len(pieces):
        return list(zip(pieces, tps))
    return [(p, trans) for p in pieces]

def parse_blocks():
    lines = [l.replace('◎', '') for l in open(SRC, encoding='utf-8').read().split('\n')]
    # 段首「◎」（分段工具残留标记）统一剥除（卷 31/33/34 先例；本卷预防性保留）
    blocks, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line or line.startswith('#') or line.startswith('>'):
            i += 1; continue
        orig = [line]; i += 1
        while i < n and lines[i].strip() and not lines[i].startswith('>') and not lines[i].startswith('#'):
            orig.append(lines[i].rstrip()); i += 1
        trans = []
        while i < n and (not lines[i].strip() or lines[i].startswith('>')):
            if lines[i].startswith('>'):
                trans.append(lines[i].lstrip('>').strip())
            i += 1
        blocks.append({'orig': '\n'.join(orig), 'trans': '\n'.join(trans)})
    merged, j = [], 0
    while j < len(blocks):
        b = blocks[j]
        if b['orig'].strip() in ('问曰：', '答曰：') and j + 1 < len(blocks):
            nx = blocks[j + 1]
            merged.append({'orig': b['orig'].strip() + nx['orig'],
                           'trans': (b['trans'] + nx['trans']).strip()})
            j += 2
        else:
            merged.append(b); j += 1
    # —— 段尾悬「问曰：/答曰：」（前邻句末标点）是对话轮换标记，并入下一段段首，
    #    否则切分后会产生孤立的标记块
    for k in range(len(merged) - 1):
        o, t = merged[k]['orig'], merged[k]['trans']
        for mk, tmk in (('问曰：', '问：'), ('答曰：', '答：')):
            if o.endswith(mk) and len(o) > 3 and o[-4] in PUNCT_TURN:
                moved = t.endswith(tmk)
                merged[k] = {'orig': o[:-3], 'trans': t[:-2] if moved else t}
                nxt = merged[k + 1]
                nt = nxt['trans']
                if moved and not nt.startswith(tmk):
                    nt = tmk + nt
                merged[k + 1] = {'orig': mk + nxt['orig'], 'trans': nt}
                break
    out = []
    for b in merged:
        for o, t in split_qa_pairs(b['orig'], b['trans']):
            out.append({'orig': o, 'trans': t})
    return out

def parse_notes():
    terms = {}
    for line in open(NOTES, encoding='utf-8'):
        m = re.match(r'^([①-⑳㉑-㉟㊱-㊿])\s*([^　]+)　(.+)$', line.strip())
        if m:
            terms[m.group(1)] = (m.group(2), m.group(3))
    return terms

# ---------------- 2. 语义标注层 ◆ 卷四十二（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 30 目（rail；含经文二目）——
CHAIN = [
    ('问：先品已说，何以重说', '问曰：先品中已说',
     '答：四种爱——欲爱易见、有爱小难遣、非有爱似智慧难遣、法爱过患难见故重说；小草易除，大树难除。'),
    ('释：不觉不得与不见之别', '复次，上法与此法',
     '前品闻说「不见」，此说不觉、不得——以不觉不得故不见，非智慧力少故不见。'),
    ('问：未行般若有菩萨耶', '问曰：未行般若波罗蜜时',
     '答：从无始已来众生不可得，非行般若故不可得——凡夫随假名谓为有；非本有今无，本有今无则堕断灭。'),
    ('释：心悔二因缘', '复次，须菩提心悔',
     '畏堕妄语罪：法决定无我而言有菩萨为说般若；又一切法不可得空故皆空——无集无散故。'),
    ('释：集散相·田上谷喻', '譬如眼、色因缘生眼识',
     '三事和合生触受想思，邪忆念生罪业、正忆念生善法，展转受报名「集」；生无来处、灭无去处——非如田上谷运致聚集，诳惑于眼。'),
    ('问：有集散相，何以不觉不得', '问曰：若尔，有集、散相',
     '答：无来处故集不可得、无去处故散不可得；生灭无故、毕竟空故集不可得，业因缘不失故散不可得；观灭谛集不可得、观集谛散不可得。'),
    ('问：名字何以不住·车喻', '问曰：是名字何以故不住',
     '答：法空故名字无住处——轮辋辐毂和合有车名，车名非轮等中住亦不离中住，一异中求皆不得；五众离散尚无，何况无五众。'),
    ('问：和合未散时应有名字', '问曰：若散时名字不可得',
     '答：一不作五、五不作一（如五匹布不得为一匹用）；「非不住」：若和合亦无名则世谛灭，二谛俱无诸法错乱。'),
    ('释：说火则烧口', '复次，若因缘中有名字者',
     '名字在法中说火烧口、说有塞口；不在法中求火得水——久远共传名字故因名识事，非住非不住。'),
    ('问：五众何以复说·十喻但五', '问曰：如上来说五众',
     '答：上直说五众，今说五众如梦如幻——凡夫圣人同皆不住；十喻随众生心说五，事辩故不尽说，或以五众故说五喻。'),
    ('释：离·寂灭·不生种种别', '“离”有二种',
     '身离心离、离名字离自相；寂灭二种、不生二种、不灭三种——此中但说后种：破名字故；「不示」者诸观灭语言道断。'),
    ('问：如法性实际云何不集散', '问曰：五众法有集',
     '答：得如、法性等名「集」，失名「散」——如虚空无集散，凿户牖名集、塞名散；佛法佛名无所依止故皆空。'),
    ('经：假名施设·名字不可说', '“世尊！诸法因缘和合',
     '菩萨名字于五受阴、十二入、十八界乃至十八不共法中不可说；梦响影焰化、虚空、四大、圣名、佛名法名皆不可说——闻之心不没不畏，住阿鞞跋致性中。'),
    ('释：异门破菩萨名字', '释曰：上来',
     '非住非不住门外更以异门破：菩萨非五众、五众非菩萨、互不相属——梦中无所见虚妄不可说，虚空无相但有名字。'),
    ('问：四大实法，云何但名字', '问曰：如梦、虚空等',
     '答：小儿镜中像喻——凡夫见微尘和合谓为实地，天眼散地但见微尘，慧眼破散都不可得；若地是实，火观时应皆是火。'),
    ('释：阿鞞跋致性中住', '须菩提知空相如是',
     '闻「不可得」不恐不畏即是阿鞞跋致性中住——未得无生忍未蒙授记，如小儿在贵性中生，虽未成事以姓贵故便贵。'),
    ('释：谦让门与不住门', '释曰：上须菩提以',
     '前以谦让门说般若（虽言不说而实说），今以不住门直为菩萨说；般若种种名字——观、习、合、相应、入、念、学、思惟、修、住，行中分别。'),
    ('问：空即是不住，何以更说', '问曰：先说诸法空',
     '答：先虽说，着法爱心难遣故今更说；无相三昧不取相而不入灭定——如鸟于虚空无所依而能高飞。'),
    ('问：不住而不入灭定', '问曰：人心得缘便起',
     '答：色即是空、空即是色，第二品已说——空故无所住；乃至不应六波罗蜜中住亦如是。'),
    ('释：二种菩萨·字门', '释曰：有二种菩萨',
     '习禅定者生神通，学读者知文字；一字门如闻「阿」字知诸法本无生、闻「头佉」生大悲心——余如文字陀罗尼广说。'),
    ('问：善无记法何故不应住', '问曰：垢法中不应住',
     '答：虽非罪而生罪因缘——以吾我心住色着色，虽言我行般若是世间行，不具足般若不能至一切智。'),
    ('问：观无常苦空有何咎', '问曰：是色无常、苦、空等',
     '答：二种着——欲着与见着：观无常破欲着得解脱；犹着法生见者为说色相空，离见着——热金丸虽金可贪，以热故不可取。'),
    ('问：二乘不受，何云不共', '问曰：声闻、辟支佛',
     '答：彼不受三昧无广大之用，不利不深不坚固；声闻漏尽时方得、菩萨久来知；迦叶闻菩萨伎乐不能自安——二乘习气于菩萨为烦恼。'),
    ('问：何以用十八空观', '问曰：何以故用是十八空',
     '答：取相着故生诸结使——色乃至陀罗尼三昧门相皆是烦恼根本；佛法中乃至无有法微相可取。'),
    ('问：何因缘说先尼梵志', '问曰：此中何因缘说先尼',
     '答：经说毕竟无相，人疑怪不信——引证小乘尚有法空，何况行大乘者；下接先尼诣佛问六师生处。'),
    ('释：先尼之信·初信入实相', '是经论议：先尼信者',
     '初信「佛能令我得道」；次闻破吾我从本无我——信力已入诸法实相，不受色是如去乃至识是如去。'),
    ('问：梵志何以皆答不也', '问曰：梵志何以答佛',
     '答：本总相为我，佛今一一别问——一不作五；五众生灭则失罪福、不自在；离五众无相非我相——种种因缘知无我。'),
    ('释：四处求智不可得', '复次，梵志推求得道智慧',
     '内、外、内外、无智四处求之皆无定相——智境相待如称与物，离物无称离称无物；着观者邪见，不着者得道。'),
    ('释：不受不舍波罗蜜', '“不舍”者',
     '诸法中皆有助道力故名「不舍」；实相毕竟空无所得故名「不受」——结使颠倒虚妄无所舍，如实相无相无忆念。'),
    ('释：世间即是涅槃相', '复次，诸结使烦恼',
     '此彼岸不度故名为般若——世间相即是涅槃相，一相所谓无相；以未具足诸功德、大慈悲本愿力故不灭；非法亦非非法，一切相不受。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('重说之辩', [
        ('问曰：先品中已说', '先品已说，何以重说？',
         '答：四种爱层层递难——法爱过患难见故重说；小草加功少易除，大树功重难除。'),
        ('问曰：未行般若波罗蜜时', '未行般若时，为有菩萨耶？',
         '答：从无始已来众生不可得，非行般若故不可得——非本有今无，本有今无则堕断灭。'),
    ], '复次，须菩提心悔'),
    ('集散之辩', [
        ('问曰：若尔，有集、散相', '有集散相，何以言不觉不得？',
         '答：无来处故集不可得、无去处故散不可得；毕竟空故集不可得，业因缘不失故散不可得。'),
    ], '问曰：是名字何以故不住'),
    ('名字之辩', [
        ('问曰：是名字何以故不住', '名字何以不住？——车喻',
         '答：法空故名字无住处；车名非轮等中住亦不离中住，一异中求皆不得。'),
        ('问曰：若散时名字不可得', '和合未散时，应有名字？',
         '答：一不作五、五不作一；若和合亦无名则世谛灭、二谛俱无诸法错乱——故非住非不住。'),
    ], '复次，若因缘中有名字者'),
    ('五喻之辩', [
        ('问曰：如上来说五众', '五众集散已说，何以复说？',
         '答：上直说五众，今说如梦如幻——凡夫圣人同皆不住。'),
        ('问曰：十譬喻中何以但说五事', '十喻何以但说五事？',
         '答：随众生心说五喻，事辩故不尽说；或以五众故说五喻。'),
    ], '“离”有二种'),
    ('不集不散之辩', [
        ('问曰：五众法有集', '如、法性、实际无相违，云何不集不散？',
         '答：得名为集、失名为散——如虚空凿户牖名集、塞名散。'),
    ], 'JING@“善”、“不善”'),
    ('异门之辩', [
        ('问曰：如梦、虚空等', '地水火风实法，云何但名字？',
         '答：小儿镜中像喻；天眼散地但见微尘，慧眼破散都不可得——若地是实，火观时应皆是火。'),
    ], '水、火、风，亦如是'),
    ('不住之辩', [
        ('问曰：先说诸法空', '空即是不住，何以更说不应住？',
         '答：着法爱心难遣故更说；无相三昧——如鸟于虚空无所依而能高飞。'),
        ('问曰：人心得缘便起', '云何不住而不入灭定？',
         '答：色即是空、空即是色，空故无所住——第二品已说。'),
    ], 'JING@问曰：人心得缘便起'),
    ('不受之辩', [
        ('问曰：垢法中不应住', '善、无记法何故不应住？',
         '答：虽非罪而生罪因缘——以吾我心住色是世间行，不具足般若不能至一切智。'),
        ('问曰：是色无常、苦、空等', '观无常有何咎，而强破五众？',
         '答：二种着——观无常破欲着，着法生见者为说色相空离见着。'),
        ('问曰：声闻、辟支佛', '二乘亦不受，何云不与二乘共？',
         '答：彼无广大之用不利不深不坚固；迦叶闻菩萨伎乐不能自安——二乘习气于菩萨为烦恼。'),
        ('问曰：何以故用是十八空', '何以用十八空观诸法皆空？',
         '答：取相着故生诸结使——相是烦恼根本，佛法中乃至无微相可取。'),
    ], 'JING@问曰：何以故用是十八空'),
    ('先尼之辩', [
        ('问曰：此中何因缘说先尼', '何因缘说先尼梵志？',
         '答：毕竟无相难信，引证小乘尚有法空——先尼问六师生处，佛破如去我见，闻之得道。'),
        ('问曰：梵志何以答佛', '梵志何以皆答「不也」？',
         '答：本总相为我，佛一一别问——一不作五、五众生灭失罪福、离五众无相。'),
    ], '复次，梵志推求得道智慧'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：若尔，有集、散相',             # 论说有集散相与经说不觉不得之张力
    '问曰：若散时名字不可得',             # 和合未散应有名字——破「不可得」宗
    '问曰：如梦、虚空等',                 # 地水火风实法云何但名字（实有论者）
    '问曰：是色无常、苦、空等',           # 观无常足矣，何强破五众法
    '问曰：声闻、辟支佛',                 # 声闻立场：二乘亦不受，何云不共
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('复次，如删若婆婆罗门', '从佛得眼不虚故'),   # 先尼诣佛问六师生处→佛破如去→出家证阿罗汉
]
CUES = ()   # 故事内问答保守并入叙事声部

PREF_LEADS = {}   # 本卷无序文

# 节开篇之问（升级为问卡；若同时是链条单元则带 rail）
# 本卷问曰全部是回合首块，无独立的节开篇之问。
QCARD_ANCHORS = []

# ---------------- 3. 定位 ----------------
def find(blocks, anchor):
    for i, b in enumerate(blocks):
        o = b['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit('锚点未找到: ' + anchor)

def find_sub(blocks, anchor):
    for i, b in enumerate(blocks):
        if anchor in b['orig']:
            return i
    raise SystemExit('止点未找到: ' + anchor)

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找（skill §5 坑位惯例）"""
    for i in range(start, len(blocks)):
        if blocks[i]['orig'].strip() == anchor:
            return i
    raise SystemExit('锚点未找到(自后查找): ' + anchor)

# ---------------- 4. 渲染 ----------------
def mark_inline(t):
    t = re.sub(r'^(复次，|又如|更有人言，?)', r'<span class="fu">\1</span>', t, count=1)
    def _mk(m):
        # 只标注「对话轮换」的 问曰：/答曰：（段首或紧邻句末标点），行文答曰不加标记
        st = m.start()
        if st == 0 or t[st - 1] in PUNCT_TURN:
            cls = 'mk-q' if m.group(0) == '问曰：' else 'mk-a'
            return f'<span class="mk {cls}">{m.group(0)}</span>'
        return m.group(0)
    t = re.sub(r'问曰：|答曰：', _mk, t)
    t = re.sub(r'(“[^”]{1,3}”者，今当说。)', r'<span class="signpost">\1</span>', t)
    t = re.sub(r'(略说“[^”]{1,6}”义?竟。?)', r'<span class="signpost">\1</span>', t)
    return t

def termify(t, terms):
    def rep(m):
        k = m.group(0)
        if k in terms:
            tm, gl = terms[k]
            return f'<sup class="term" data-t="{html.escape(tm)}" data-g="{html.escape(gl)}">{k}</sup>'
        return k
    return re.sub(r'[①-⑳㉑-㉟㊱-㊿]', rep, t)

VOICE = {'q': '问', 'a': '答', 'jing': '经', 'verse': '偈', 'story': '缘', 'cue': '对', 'lun': '论'}

def seg_html(b, voice, chain_no=None, chain_label=None, note=''):
    o_esc = html.escape(b['orig'])
    is_verse = '\n' in b['orig'] and voice not in ('jing', 'story', 'cue')   # 多行叙事段非偈
    inner = mark_inline(termify(o_esc, TERMS))
    if is_verse:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has_trans = ' has-trans' if t else ''
    is_nan = voice == 'q' and b['orig'].startswith(tuple(NANnan))
    kind = ' nan' if is_nan else ''          # 独立 class，勿拼成 v-qnan（CSS 永不命中）
    vtag = '问难' if is_nan else VOICE[voice]
    chain_attr, rail = '', ''
    if chain_no:
        chain_attr = f' id="ch-{chain_no}"'
        rail = (f'<span class="rail" title="单元 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has_trans}"{chain_attr}>'
            f'{rail}<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard_html(b, ch=None):
    """小问卡：与大问卡同族样式的细粒度问题卡"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    # 问卡若是某链条单元（节开篇之问），补链号锚点与进度轨，保证侧栏可定位
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="qcard{nan} has-trans"{ch_attr}>{rail}<span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card_html(b):
    """经文卡：【经】分隔条后紧邻的短经文（≤60字），含白话对照"""
    inner = termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 48 条

    # ---- 卷内定位 ----
    i_cap1   = find(blocks, '大智度论释集散')                 # 卷题（集散品·含①角标）
    i_volend = find(blocks, '大智度论卷第四十二')             # 卷尾
    J = []                                                    # 六段【经】块
    st = 0
    for _ in range(6):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    assert all(J[n] < J[n + 1] for n in range(5)), f'【经】块位置异常: {J}'
    assert J[0] == i_cap1 + 2, f'首【经】应紧跟卷题与译者: J[0]={J[0]}'

    # 节界锚点单调断言（卷 37 先例，fail fast）；J[0] 在壹章内部，不作节界
    SEC_STARTS = [i_cap1, J[1], J[2], J[3], J[4], J[5]]
    SEC_ENDS   = [J[1] - 1, J[2] - 1, J[3] - 1, J[4] - 1, J[5] - 1, i_volend]   # 含端
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'节界非单调: {a} >= {b2}'

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN:
        n += 1
        chain_map[find(blocks, anc)] = (n, lab, lead)
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        if gend.startswith('JING@'):    # 组止于其后第一个【经】（分组标记不可作锚）
            a = find(blocks, gend[5:])
            e = find_from(blocks, '【经】', a + 1)
        else:
            e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            assert en > s, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s, en, gname, lab, lead, k + 1))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    # 小问卡：节开篇之问 + 每个以「问曰」起头的回合首块
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    caption_set = {i_cap1}

    def voice_of(i, b):
        o = b['orig']
        if o.startswith(CUES): return 'cue'
        if i in story_set: return 'story'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or chain_map
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False
        open_stack = []     # 已开启回合的 lr 索引（关闭检查针对已开回合本身）
        for i in range(s, e + 1):
            b = blocks[i]
            while open_stack and lr[open_stack[-1]][1] <= i:
                H.append('</div></div>'); open_stack.pop()
            while k < len(lr) and lr[k][0] == i:
                _, _, gname, lab, lead, rno = lr[k]
                H.append(f'<div class="round"><div class="rtag"><span class="rg">{gname}</span>'
                         f'<span class="rl">回合 {rno} · {lab}</span>'
                         + (f'<em class="rn">{lead}</em>' if lead else '')
                         + '</div><div class="rbody">')
                open_stack.append(k); k += 1
            o = b['orig']
            for pa, lead in PREF_LEADS.items():
                if o.startswith(pa):
                    H.append(f'<div class="leadnote">{lead}</div>')
                    break
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            # 本卷【经】后有连续多个经文块：jing_next 持续到【论】分隔条才复位
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if i in caption_set:
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.startswith('圣者龙树') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第四十二 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b, cmap.get(i)))
                continue
            v = voice_of(i, b)
            no, lab, note = cmap.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 不觉不得 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>集散品(一) · 不觉不得</h2>
    <span class="meta">一经一论 · 十二目 + 五回合 · 约{chars(SEC_STARTS[0], SEC_ENDS[0])}千字</span></div>
    <p class="lead">【经】须菩提白佛：「我不觉、不得是菩萨行般若波罗蜜，当为谁说？我不得一切诸法集、散」——<b>是字不住，亦不不住</b>，是字无所有故。【论】<b>重说之辩二回合</b>（四种爱·小草大树喻／未行般若有菩萨耶——非本有今无，遮断灭见）；心悔二因缘；<b>集散相</b>：生无来处灭无去处，非如田上谷；<b>名字之辩二回合</b>（车喻／一不作五·非不住护二谛）；说火烧口；五喻之辩；离寂灭种种别；虚空凿户牖喻。</p>''')
    emit_range(SEC_STARTS[0], SEC_ENDS[0])
    H.append('</section>')

    # —— 贰 异门破名 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>集散品(二) · 异门破名</h2>
    <span class="meta">一经一论 · 四目 + 一回合 · 约{chars(SEC_STARTS[1], SEC_ENDS[1])}千字</span></div>
    <p class="lead">【经】诸法因缘和合假名施设，所谓菩萨——名字于五受阴乃至十八不共法中<b>不可说</b>；梦响影焰化、虚空、四大、圣名、佛名皆不可说；闻之心不没不畏，住阿鞞跋致性中。【论】<b>异门破</b>：菩萨非五众、互不相属；梦喻但诳耳目；<b>异门之辩</b>：四大实法云何但名字？——小儿镜中像喻，慧眼破散实地都不可得；阿鞞跋致性如小儿贵性中生。</p>''')
    emit_range(SEC_STARTS[1], SEC_ENDS[1])
    H.append('</section>')

    # —— 叁 不住门 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>集散品(三) · 不住门</h2>
    <span class="meta">一经一论 · 三目 + 二回合 · 约{chars(SEC_STARTS[2], SEC_ENDS[2])}千字</span></div>
    <p class="lead">【经】欲行般若波罗蜜，色乃至六波罗蜜中<b>不应住</b>——色空不名为色，离空亦无色；<b>色即是空，空即是色</b>。【论】谦让门与不住门；般若种种名字（观·习·合·相应·入·念·学·思惟·修·住）；<b>不住之辩二回合</b>：空即是不住何以更说（着法爱心难遣·鸟飞喻）？云何不住而不入灭定（空故无所住）？</p>''')
    emit_range(SEC_STARTS[2], SEC_ENDS[2])
    H.append('</section>')

    # —— 肆 字门与神通 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>集散品(四) · 字门与神通</h2>
    <span class="meta">一经一论 · 一目 · 约{chars(SEC_STARTS[3], SEC_ENDS[3])}千字</span></div>
    <p class="lead">【经】文字字门（一字门·二字门）与诸神通中<b>不应住</b>——诸字诸字相空、神通相空。【论】二种菩萨：习禅定者生神通、学读者知文字；<b>一字门</b>：闻「阿」字知诸法本无生、闻「头佉」生大悲心、闻「阿尼吒」入道圣行——余如文字陀罗尼广说；是二事毕竟空故不于中住。</p>''')
    emit_range(SEC_STARTS[3], SEC_ENDS[3])
    H.append('</section>')

    # —— 伍 不住于行·不受三昧 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>集散品(五) · 不受三昧</h2>
    <span class="meta">一经一论 · 四目 + 四回合 · 约{chars(SEC_STARTS[4], SEC_ENDS[4])}千字</span></div>
    <p class="lead">【经】色无常不应住、如相实际不应住、陀罗尼三昧门不应住；无方便以吾我心住是<b>作色行</b>——不具足般若不能成就萨婆若；<b>不受三昧</b>广大之用，不与声闻辟支佛共；萨婆若慧亦不受——十八空故。【论】<b>不受之辩四回合</b>：善无记法何故不应住／观无常有何咎（二种着·热金丸喻）／二乘不受何云不共（<b>迦叶闻乐不安</b>——习气于菩萨为烦恼）／何以用十八空（取相着故生诸结使）。</p>''')
    emit_range(SEC_STARTS[4], SEC_ENDS[4])
    H.append('</section>')

    # —— 陆 先尼梵志 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>集散品(六) · 先尼梵志</h2>
    <span class="meta">一经一论 · 六目 + 二回合 · 约{chars(SEC_STARTS[5], SEC_ENDS[5])}千字</span></div>
    <p class="lead">【经】先尼梵志信般若不取相——四处求智慧不可见，内外空故；心得信解，无法可受；<b>此彼岸不度</b>故名为般若。【论】何因缘说先尼（引证小乘尚有法空）；<b>先尼诣佛问六师生处</b>——佛七问「如去」皆答不也，闻之得道出家证阿罗汉；先尼之辩二回合（初信／何以皆答不也）；四处求智如称与物；<b>世间即是涅槃相，一相所谓无相</b>。</p>''')
    emit_range(SEC_STARTS[5], SEC_ENDS[5])
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    CH_BY_SEC = [CHAIN[0:12], CHAIN[12:16], CHAIN[16:19], CHAIN[19:20], CHAIN[20:24], CHAIN[24:30]]
    for sid, stitle, chs in [('sec-1', '壹 集散品(一)·不觉不得', CH_BY_SEC[0]),
                             ('sec-2', '贰 集散品(二)·异门破名', CH_BY_SEC[1]),
                             ('sec-3', '叁 集散品(三)·不住门', CH_BY_SEC[2]),
                             ('sec-4', '肆 集散品(四)·字门与神通', CH_BY_SEC[3]),
                             ('sec-5', '伍 集散品(五)·不受三昧', CH_BY_SEC[4]),
                             ('sec-6', '陆 集散品(六)·先尼梵志', CH_BY_SEC[5])]:
        sec_links += f'<a class="ol-sec" href="#{sid}">{stitle}</a>'
        if chs:
            sec_links += chain_links(chs, off)
            off += len(chs)
    sec_links += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    H.append(FOOT_HTML.replace('OL_SECS', sec_links))
    html_out = ''.join(H)
    open(OUT, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

# ---------------- 5. 页面模板（文案 ◆ 每卷重写；CSS/JS 保持不动） ----------------
VOL_TITLES = ['序·缘起义','如是我闻总说','住王舍城','菩萨义','摩诃萨埵','十喻','佛土愿','放光','放光(余)','十方菩萨来',
 '舍利弗因缘','檀·法施(余)','尸罗波罗蜜','尸罗(余)','羼提·忍辱','毗梨耶·精进','禅波罗蜜','般若波罗蜜','三十七品','三十七品(余)',
 '八背舍','八念(余)','十想','十力','四无所畏','十八不共法','大慈大悲','六神通','布施随喜','善根供养',
 '十八空','四缘','到彼岸','见一切佛世界','报应品','习相应品','习相应品(余)','往生品(上)','往生品(中)','往生品(下)',
 '三假品','集散品(上)','集散品(下)','幻人无作品','摩诃萨品','乘乘品','摩诃衍品(余)','四念处品','发趣品','发趣品(余)',
 '胜出品','会宗品','无生品','天主品','幻人听法品','顾视品','宝塔校量品','劝受持品','校量舍利品','挍量法施品',
 '随喜回向品','照明品','信谤品(余)','叹净品(余)','无作实相品(余)','叹信行品','叹信行品(余)','魔事品','两不和合品(余)','佛母品(余)',
 '大事起品','大如品','阿毗跋致品','转不转品(余)','灯喻品(余)','学空不证品','梦中不证品(余)','愿乐品','称扬品(余)','无尽方便品',
 '六度品(余)','大方便品','大方便品(余)','三慧品(余)','道树品','遍学品','次第学品(余)','六喻品','四摄品(余)','实际品',
 '照明品(余)','净佛土品','净佛土品(余)','毕定品(余)','七喻品','涅槃如化品','萨陀波仑品','萨陀波仑品(余)','昙无竭品','昙无竭品(终)']

def zone_of(v):
    if v == 1: return 'z0'
    return 'z1' if v <= 34 else ('z2' if v <= 70 else 'z3')

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦'),
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷四十二·集散品上）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 42  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷四十二</b>（集散品·上）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>上一卷（三假品）立「但有名字」，本卷<b>集散品第九（上）</b>把名字拆到底：须菩提言「不觉、不得菩萨行般若，不得诸法集、散」——<b>是字不住，亦不不住</b>。随后以「不住门」直说：色即是空、空即是色，色乃至六度、字门、神通、无常、如相、陀罗尼三昧门中皆不应住，收束于「不受三昧」与先尼梵志得道。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：三个关键词</h3>
    <p><b>集散不可得</b>——生无来处、灭无去处，非如田上谷运致聚集；<b>不住亦不不住</b>——车喻（轮辋辐毂和合有车名，一异中求皆不得），但若名字亦无则二谛俱坏，故非住非不住；<b>不受三昧</b>——一切法不受，广大之用不与二乘共，萨婆若「不可以相行得，相行有垢故」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替六组；卷尾有<b>先尼梵志</b>全卷唯一长故事。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章重说之辩与车喻（15 分钟）→ ② 精读第 5 目集散相·田上谷喻（10 分钟）→ ③ 叁章不住之辩＋「色即是空」（15 分钟）→ ④ 伍章不受之辩与迦叶闻乐（15 分钟）→ ⑤ 陆章先尼梵志故事（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">集散不可得</div><div class="sub">生无来处，灭无去处</div><div class="tap">点击展开</div></div>
    <div class="back">眼色因缘生识，展转受报名为「集」，念念灭、因缘离名为「散」——但生时无来处，非如田上谷运致聚集；灭时无去处，非如散谷与民。生无故集不可得，灭无故散不可得；毕竟空故集不可得，业因缘不失故散不可得。诸法如幻化，但诳惑于眼。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不住，亦不不住</div><div class="sub">车喻护二谛</div><div class="tap">点击展开</div></div>
    <div class="back">名字在法中住，法空故名字无住处——如车，轮辋辐毂和合有车名，散则失名；车名非轮等中住、亦不离轮等住，一异中求皆不得。但若名字因缘和合亦无，则世俗语言众事都灭，世谛无故第一义谛亦无，二谛无故诸法错乱——故「非住、非不住」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不受三昧，不与二乘共</div><div class="sub">相行有垢，萨婆若亦不受</div><div class="tap">点击展开</div></div>
    <div class="back">无方便以吾我心于色中住是「作色行」，不具足般若；二种着——欲着与见着。菩萨不受三昧有广大之用：声闻漏尽时方得诸法不受，菩萨久来知一切法不受；迦叶闻菩萨伎乐不能自安——二乘习气于菩萨为烦恼。萨婆若不可以相行得，相行有垢故——萨婆若慧亦不受。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="名字本应安住在法中，但法空故名字无住处：如车，轮辋辐毂和合故有车名，散则失名；车名非轮等中住、亦不离轮等住，一异中求皆不得。但若名字因缘和合亦无，则世谛灭、二谛俱无、诸法错乱——故说「非住、非不住」。"><b>问一</b>「是字不住，亦不不住」是什么意思？「非不住」为何必须保留？</div>
  <div class="qz" data-a="无来处故集不可得、无去处故散不可得；生无故集不可得、灭无故散不可得；毕竟空故集不可得、业因缘不失故散不可得；观世间灭谛故集不可得、观世间集谛故散不可得——集散四门皆不可得。"><b>问二</b>论明明说了「集」与「散」的相状，须菩提为何还说「不觉、不得」？</div>
  <div class="qz" data-a="菩萨有无相三昧，于一切法不取相而不入灭定；色即是空、空即是色——空故无所住；如鸟于虚空中无所依而能高飞，菩萨于诸法中不住而能行菩萨道。"><b>问三</b>菩萨于一切法不住，为什么不会堕入灭尽定？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四十三</b>　释集散品第九之下：般若三问——「何者是般若波罗蜜？何以故名般若波罗蜜？是谁般若波罗蜜？」诸法实相不可破不可坏，离二边行中道；无相门破法、不受三昧与诸余三昧，舍利弗与须菩提的最后攻防。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  OL_SECS
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/42.md 双语对勘版与 split/42.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷四十二（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d42-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d42-trans')}catch(e){}
  setTrans(saved==='1');
  bt.addEventListener('click',function(){setTrans(!document.body.classList.contains('show-trans'))});
  document.addEventListener('click',function(e){
    if(e.target.closest('.term'))return;  // 术语角标只弹注释，不切换段落译文
    var seg=e.target.closest('.seg,.qcard');
    if(seg&&seg.classList.contains('has-trans')&&(e.target.closest('.orig')||e.target.closest('.who')))
      seg.classList.toggle('open');
  });
  var pop=document.getElementById('tpop');
  document.addEventListener('click',function(e){
    var t=e.target.closest('.term');
    if(t){e.stopPropagation();
      pop.innerHTML='<b>'+t.dataset.t+'</b>'+t.dataset.g;
      pop.style.display='block';
      var r=t.getBoundingClientRect();
      pop.style.left=Math.min(Math.max(10,r.left+window.scrollX-120),window.scrollX+document.documentElement.clientWidth-280)+'px';
      pop.style.top=(r.bottom+window.scrollY+8)+'px';return;}
    pop.style.display='none';
  });
  document.querySelectorAll('.fn-card').forEach(function(c){c.addEventListener('click',function(){c.classList.toggle('open')})});
  document.querySelectorAll('.qz').forEach(function(q){q.addEventListener('click',function(){
    if(q.classList.contains('shown')){q.classList.remove('shown');q.querySelector('.ans')&&q.querySelector('.ans').remove();return;}
    q.classList.add('shown');var a=document.createElement('div');a.className='ans';a.textContent=q.dataset.a;q.appendChild(a);})});
  var olBtn=document.getElementById('ol-btn');
  if(olBtn)olBtn.addEventListener('click',function(){document.getElementById('outline').classList.toggle('show')});
  var secs=[].slice.call(document.querySelectorAll('.chapter,.subsec'));
  var links=[].slice.call(document.querySelectorAll('.outline a'));
  var chainLinks={};document.querySelectorAll('.outline a.ol-ch').forEach(function(a){chainLinks[a.getAttribute('href').slice(1)]=a});
  var segs=[].slice.call(document.querySelectorAll('.seg[id^="ch-"],.qcard[id^="ch-"]'));
  function spy(){
    var y=window.scrollY+140,cur=null;
    secs.forEach(function(s){if(s.offsetTop<=y)cur=s.id});
    links.forEach(function(a){a.classList.toggle('act',a.getAttribute('href')==='#'+cur)});
    var curCh=null;
    segs.forEach(function(s){if(s.offsetTop<=y)curCh=s.id});
    for(var k in chainLinks)chainLinks[k].classList.toggle('act',k===curCh);
    var rail=document.querySelector('.rail.on');rail&&rail.classList.remove('on');
    var el=curCh&&document.getElementById(curCh);if(el){var r=el.querySelector('.rail');r&&r.classList.add('on')}
  }
  window.addEventListener('scroll',spy);spy();
  var pb=document.getElementById('pbar');
  window.addEventListener('scroll',function(){
    var h=document.documentElement,p=h.scrollTop/(h.scrollHeight-h.clientHeight);
    pb.style.width=(p*100).toFixed(2)+'%';
  });
})();
</script>
</body>
</html>'''

HTML_HEAD = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>大智度论 · 卷四十二 · 对话流剧场</title>
<style>
/* ============ 大智度论·纸面排印风 ============
   底色近纸，正文以字排为主；声部以左侧章型小签区分，
   大色块仅保留给「问」（极浅水痕），其余尽量素纸。 */
:root{
  --paper:#f8f4ea; --paper2:#f1ebdc; --card:#fdfaf2;
  --ink:#26221c; --ink2:#7d7362; --line:#ded4bf; --line2:#ece4d2;
  --cinnabar:#a63a28;            /* 朱：路标与答签 */
  --indigo:#3d5062;              /* 靛：问 */
  --plum:#5a4c68;                /* 紫：偈与回合 */
  --moss:#57683f;                /* 苔：缘（故事） */
  --bronze:#7d6428;              /* 铜：经文 */
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font-family:"Songti SC","Noto Serif SC","Source Han Serif SC",serif;
  background:var(--paper);color:var(--ink);line-height:1.95;font-size:16.5px}
::selection{background:#ead9ac}
a{color:var(--cinnabar)}
#pbar{position:fixed;top:0;left:0;height:2px;width:0;background:var(--cinnabar);z-index:99}

/* ---- 扉页 ---- */
header.mast{max-width:1080px;margin:0 auto;padding:56px 20px 26px;text-align:center}
.mast .m-kick{font-size:.82rem;letter-spacing:.45em;color:var(--ink2);margin-bottom:18px}
.mast h1{font-size:1.95rem;font-weight:600;letter-spacing:.22em;display:inline-block;position:relative}
.mast h1 .vol{font-size:1rem;letter-spacing:.2em;color:var(--cinnabar);margin-left:16px;vertical-align:4px}
.mast .seal{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;
  background:var(--cinnabar);color:#f8f4ea;border-radius:6px;font-size:.82rem;line-height:1.25;
  letter-spacing:.1em;vertical-align:middle;margin-left:22px;transform:rotate(3deg);
  box-shadow:1px 2px 0 rgba(90,40,20,.25)}
.mast .m-sub{margin-top:14px;font-size:.92rem;color:var(--ink2);letter-spacing:.06em}
.mast .m-rule{max-width:520px;margin:26px auto 0;border-top:1px solid var(--ink);position:relative}
.mast .m-rule::after{content:"";position:absolute;left:0;right:0;top:3px;border-top:1px solid var(--line)}

/* ---- 工具栏 ---- */
.hbar{position:sticky;top:0;z-index:60;background:rgba(248,244,234,.94);backdrop-filter:blur(5px);
  border-bottom:1px solid var(--line2);display:flex;align-items:center;gap:10px;
  padding:7px 16px;font-size:.82rem;color:var(--ink2)}
.hbar .sp{flex:1}
.hbtn{border:1px solid var(--line);background:transparent;border-radius:999px;padding:3px 15px;
  font-size:.82rem;color:var(--ink2);cursor:pointer;font-family:inherit;letter-spacing:.05em}
.hbtn.on{background:var(--cinnabar);border-color:var(--cinnabar);color:#fff}
#ol-btn{display:none}

/* ---- 百卷地图：细签条 ---- */
.mapwrap{max-width:1080px;margin:22px auto 0;padding:0 20px}
.map-head{font-size:.85rem;color:var(--ink2);letter-spacing:.08em;margin-bottom:8px}
.map-head b{color:var(--cinnabar)}
.ticks{display:flex;flex-wrap:wrap;gap:2px;align-items:flex-end}
.tk{width:8px;height:20px;border-radius:2px;display:block;cursor:default}
.tk.z0{background:#a63a28}.tk.z1{background:#3d5062}.tk.z2{background:#57683f}.tk.z3{background:#7d6428
  ;opacity:.85}
.tk.z1,.tk.z2{opacity:.55}
.tk.here{background:var(--cinnabar);height:30px;width:12px;box-shadow:0 1px 0 rgba(0,0,0,.2)}
.tk.on{background:var(--cinnabar);height:30px;width:12px;box-shadow:0 1px 0 rgba(0,0,0,.2)}
.map-legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.8rem;color:var(--ink2);margin-top:8px}
.map-legend .lg{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.lg.z0{background:#a63a28}.lg.z1{background:#3d5062}.lg.z2{background:#57683f}.lg.z3{background:#7d6428}

/* ---- 布局 ---- */
.layout{max-width:1080px;margin:0 auto;padding:0 20px 60px;display:flex;gap:34px;align-items:flex-start}
main{flex:1;min-width:0;max-width:660px}

/* ---- 入门层 ---- */
details.intro{border-top:1px solid var(--ink);border-bottom:1px solid var(--line);
  margin:26px 0 6px;background:transparent}
details.intro summary{cursor:pointer;padding:13px 2px;font-size:.95rem;letter-spacing:.12em;color:var(--ink)}
details.intro summary span{float:right;font-size:.74rem;color:var(--ink2);letter-spacing:.05em}
.intro-bd{padding:2px 2px 20px;display:grid;grid-template-columns:1fr 1fr;gap:18px 26px}
.icard{font-size:.94rem;line-height:1.95;color:#4b4437}
.icard h3{font-size:.98rem;color:var(--cinnabar);margin-bottom:5px;letter-spacing:.1em}
.icard p{margin:0}
.fu-demo{color:var(--cinnabar);font-weight:700}
.vlegend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.84rem;margin-bottom:4px}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:0}
.sw-q{background:var(--indigo)}.sw-a{background:var(--cinnabar)}.sw-lun{background:#9a8f7c}
.sw-verse{background:var(--plum)}.sw-story{background:var(--moss)}.sw-cue{background:#b3a6c4}
.term-demo{color:var(--cinnabar);border:1px solid var(--cinnabar);border-radius:50%;padding:0 3px;font-size:.7rem}

/* ---- 章节 ---- */
section.chapter{margin-top:58px}
.ch-head{display:flex;align-items:baseline;gap:14px;padding-bottom:9px;margin-bottom:16px;
  border-bottom:1px solid var(--ink);position:relative}
.ch-head::after{content:"";position:absolute;left:0;right:0;bottom:2px;border-bottom:1px solid var(--line)}
.ch-head .num{font-size:.92rem;color:var(--cinnabar);letter-spacing:.1em}
.ch-head h2{font-size:1.16rem;font-weight:600;letter-spacing:.08em}
.ch-head .meta{margin-left:auto;font-size:.8rem;color:var(--ink2);white-space:nowrap;letter-spacing:.05em}
.lead{color:var(--ink2);font-size:.95rem;margin-bottom:20px}
.caption{text-align:center;color:var(--ink2);font-size:.92rem;margin:12px 0;letter-spacing:.12em}
.chain-note{text-align:center;color:var(--ink2);font-size:.85rem;letter-spacing:.25em;margin:20px 0 14px}
.lemma-card{border:1px solid var(--bronze);outline:1px solid var(--bronze);outline-offset:3px;
  background:var(--card);padding:20px 24px;margin:22px 8px;text-align:center}
.lemma-card .lk{display:inline-block;color:var(--bronze);font-size:.74rem;letter-spacing:.4em;
  border:1px solid var(--bronze);padding:1px 8px 1px 12px;margin-bottom:10px}
.lemma-card .orig{font-size:1.2rem;font-weight:700;letter-spacing:.2em}
.lemma-card .trans{font-size:.92rem;color:var(--ink2);margin-top:6px}
/* 经→论交替（逐段注释型卷） */
.divider{display:flex;align-items:center;gap:12px;margin:26px 0 12px;font-size:.76rem;letter-spacing:.28em}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--line)}
.divider span{padding:1px 10px 1px 14px;border-radius:999px;border:1px solid}
.divider.d-jing span{color:var(--bronze);border-color:var(--bronze)}
.divider.d-lun span{color:var(--cinnabar);border-color:var(--cinnabar)}
.v-jing .who{background:var(--bronze);color:#fdfaf2}
.v-jing{background:#f6f1df;border-left:2px solid var(--bronze);padding-left:13px}
.qcard.nan{border-top-style:dashed}
.qcard.nan .qk{letter-spacing:.12em}
.bigq{border:1px solid var(--indigo);border-top:3px solid var(--indigo);background:var(--card);
  padding:22px 24px 18px;margin:4px 0 20px;position:relative}
.bigq .bq-tag{position:absolute;top:-13px;left:16px;background:var(--indigo);color:#f8f4ea;
  border-radius:3px;padding:1px 13px;font-size:.8rem;letter-spacing:.3em}
.bigq p{font-size:1.02rem;font-weight:600;color:var(--indigo)}
.bigq .trans{font-size:.92rem;font-weight:400;color:var(--ink2);margin-top:8px}
/* ---- 小问卡：与大问卡同族的细粒度问题卡 ---- */
.qcard{border:1px solid var(--indigo);border-top:2.5px solid var(--indigo);background:var(--card);
  padding:13px 18px 12px;margin:10px 0 12px;position:relative}
.qcard .qk{position:absolute;top:-11px;left:14px;background:var(--indigo);color:#f8f4ea;
  border-radius:3px;padding:0 11px;font-size:.78rem;letter-spacing:.25em}
.qcard .orig{color:var(--indigo)}
.qcard.has-trans .orig{cursor:pointer}
.qcard.has-trans .orig::after{content:"译";display:inline-block;margin-left:9px;font-size:.66rem;
  color:#b6ab96;border:1px solid var(--line);border-radius:50%;width:16px;height:16px;
  line-height:15px;text-align:center;vertical-align:3px}
.qcard .trans{display:none;margin-top:7px;padding:8px 14px;background:var(--paper2);
  border-left:2px solid #c4b48c;font-size:.93rem;color:#554c40;line-height:1.85;white-space:pre-line}
body.show-trans .qcard .trans,.qcard.open .trans{display:block}

.subsec{margin-top:38px}
.sub-head{display:inline-block;font-size:1.05rem;letter-spacing:.15em;color:var(--ink);
  border-bottom:2px solid var(--cinnabar);padding-bottom:2px;margin-bottom:10px}
.subsec .lead{margin-top:6px}

/* ---- 领读注 ---- */
.leadnote{font-size:.93rem;line-height:1.75;color:#6a6152;margin:0 0 4px;padding-left:10px;
  border-left:2px solid var(--cinnabar)}
.leadnote::before{content:"领读 · ";color:var(--cinnabar);letter-spacing:.08em}

/* ---- 段落（声部）：章型边签 + 素纸 ---- */
.seg{position:relative;display:flex;gap:11px;padding:11px 4px 11px 0;margin:6px 0;border-radius:2px}
.seg .who{flex-shrink:0;width:22px;height:22px;margin-top:7px;border-radius:3px;font-size:.74rem;
  display:flex;align-items:center;justify-content:center;letter-spacing:0}
.seg .bd{flex:1;min-width:0}
.seg .orig{white-space:pre-wrap}
.seg.has-trans .orig{cursor:pointer}
.seg.has-trans .orig::after{content:"译";display:inline-block;margin-left:9px;font-size:.66rem;
  color:#b6ab96;border:1px solid var(--line);border-radius:50%;width:16px;height:16px;
  line-height:15px;text-align:center;vertical-align:3px}
.seg .trans{display:none;margin-top:7px;padding:8px 14px;background:var(--paper2);
  border-left:2px solid #c4b48c;font-size:.93rem;color:#554c40;line-height:1.85;white-space:pre-line}
body.show-trans .seg .trans{display:block}
.seg.open .trans{display:block}

.v-a .who{background:var(--cinnabar);color:#f8f4ea}
.v-a{border-left:2px solid #d9a79b;padding-left:13px}
.v-lun .who{background:#9a8f7c;color:#fdfaf2}
.v-lun{padding-left:32px}
.v-q{background:#eef1f4;border-left:2px solid var(--indigo);padding-left:13px}
.v-q .who{background:var(--indigo);color:#f8f4ea}
.v-q.nan .who{width:auto;padding:0 4px;font-size:.66rem;letter-spacing:.02em}
.v-q .orig{color:#2e3c49}
.v-q.nan{border-left-style:dashed}
.v-story{background:#f2f0e2;border-left:2px solid var(--moss);padding-left:13px}
.v-story .who{background:var(--moss);color:#f8f4ea}
.v-cue{padding:2px 0 2px 34px;display:block}
.v-cue .who{display:none}
.v-cue .orig{color:#8b7ca0;font-size:.95rem;letter-spacing:.12em;text-align:center}
.v-verse{display:block;padding:18px 8px;text-align:center}
.v-verse .who{display:none}
.v-verse .orig{color:var(--plum);font-size:1em;line-height:2.05;letter-spacing:.12em;font-weight:600;white-space:normal}
.v-verse .trans{text-align:center}

.mk{font-weight:700}
.v-q .mk-q{color:#26333f}
.v-a .mk-a,.v-lun .mk-a{color:var(--cinnabar)}
.fu{color:var(--cinnabar);font-weight:700}
.signpost{display:inline-block;background:#efe8d3;border:1px solid var(--line);color:var(--bronze);
  border-radius:3px;padding:0 7px;margin:0 2px;font-size:.92em;letter-spacing:.06em}

/* 因缘轨 */
.rail{position:absolute;left:-13px;top:13px;z-index:2}
.rail i{display:flex;align-items:center;justify-content:center;width:24px;height:24px;font-style:normal;
  border-radius:50%;border:1.5px solid var(--cinnabar);color:var(--cinnabar);font-size:.78rem;font-weight:700;
  background:var(--paper)}
.rail.on i{background:var(--cinnabar);color:#f8f4ea}
.rail.on::after{content:"";position:absolute;left:11px;bottom:-8px;width:2px;height:8px;background:var(--cinnabar)}

/* ---- 回合 ---- */
.round{margin:18px 0 18px 6px;border-left:2px solid #cfc3d6;padding-left:18px}
.rtag{font-size:.92rem;line-height:1.75;margin-bottom:4px}
.rtag .rg{color:#f8f4ea;background:var(--plum);border-radius:3px;padding:1px 9px;margin-right:8px;letter-spacing:.1em;font-size:.85rem}
.rtag .rl{color:var(--plum);letter-spacing:.04em}
.rtag .rn{display:block;font-style:normal;color:#6a6152;font-size:.93rem}
.rtag .rn::before{content:"— ";color:var(--plum)}

/* ---- 读毕 ---- */
.fn-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin:18px 0}
.fn-card{border:1px solid var(--line);background:var(--card);padding:16px 18px;cursor:pointer;position:relative}
.fn-card:hover{border-color:var(--cinnabar)}
.fn-card .cn{font-size:1rem;font-weight:700;color:var(--cinnabar);letter-spacing:.04em}
.fn-card .sub{font-size:.8rem;color:var(--ink2);margin-top:3px}
.fn-card .tap{position:absolute;right:12px;bottom:9px;font-size:.68rem;color:#b6ab96}
.fn-card .back{display:none;margin-top:10px;border-top:1px dashed var(--line);padding-top:10px;
  font-size:.93rem;color:#4b4437;line-height:1.9}
.fn-card.open .back{display:block}
.quiz{border:1px solid var(--line);background:var(--card);padding:20px 22px;margin:20px 0}
.quiz h3{font-size:.98rem;color:var(--ink);letter-spacing:.12em;margin-bottom:10px}
.qz{padding:11px 14px;border-bottom:1px dashed var(--line);cursor:pointer;font-size:.94rem}
.qz:last-child{border-bottom:none}
.qz b{color:var(--cinnabar);margin-right:10px;letter-spacing:.1em}
.qz .ans{margin-top:8px;font-size:.93rem;color:var(--moss);border-top:1px dashed var(--line);padding-top:8px;line-height:1.9}
.nextv{border:1px solid var(--line);border-left:3px solid var(--indigo);padding:15px 20px;font-size:.93rem;background:var(--card)}

/* ---- 侧栏 ---- */
.outline{position:sticky;top:46px;width:252px;flex-shrink:0;font-size:.87rem;
  max-height:calc(100vh - 64px);overflow:auto;padding:4px 0}
.ol-head{font-weight:700;letter-spacing:.3em;padding:0 8px 8px;margin-bottom:6px;
  border-bottom:1px solid var(--ink)}
.outline a{display:block;color:var(--ink2);text-decoration:none;padding:3.5px 8px;line-height:1.55}
.outline a:hover{color:var(--cinnabar)}
.outline a.ol-sub{padding-left:22px;font-size:.85rem}
.outline a.ol-ch{padding-left:22px;font-size:.85rem;color:#9a8f7c}
.outline a.act{color:var(--cinnabar)}
.outline a.act::before{content:"▪ ";color:var(--cinnabar)}

/* 术语弹卡 */
#tpop{display:none;position:absolute;z-index:80;max-width:270px;background:var(--card);
  border:1px solid var(--ink);border-top:2px solid var(--cinnabar);color:#3c352a;
  padding:10px 14px;font-size:.9rem;line-height:1.75;box-shadow:3px 4px 0 rgba(60,50,30,.12)}
#tpop b{color:var(--cinnabar);display:block;margin-bottom:3px;letter-spacing:.05em}
.term{color:var(--cinnabar);cursor:pointer;font-weight:700;margin-left:1px}
.credits{text-align:center;color:#b6ab96;font-size:.8rem;padding:34px 10px;letter-spacing:.05em}

/* ---- 响应式 ---- */
@media (max-width:880px){
  .layout{display:block}
  #ol-btn{display:inline-block}
  .outline{display:none;position:fixed;left:12px;right:12px;top:54px;bottom:12px;z-index:70;
    max-height:none;width:auto;background:var(--paper);border:1px solid var(--line);padding:12px}
  .outline.show{display:block}
  .intro-bd{grid-template-columns:1fr}
  .ch-head .meta{display:none}
  .rail{left:-4px}
  body{font-size:16px}
  .mast h1{font-size:1.8rem;letter-spacing:.18em}
}
</style>
</head>
<body>
<div id="pbar"></div>
<header class="mast">
  <div class="m-kick">龙树菩萨造 · 后秦鸠摩罗什奉诏译</div>
  <h1>大智度论<span class="vol">卷第四十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">释集散品第九(上) — 不觉不得 — 集散不可得 — 车喻不住不不住 — 异门破名 — 不住门·色即是空 — 不受三昧 — 先尼梵志</div>
  <div class="m-rule"></div>
</header>
<div class="hbar">
  <button class="hbtn" id="btn-trans">白话对照</button>
  <button class="hbtn" id="ol-btn">本卷骨架</button>
  <span class="sp"></span>
  <span style="letter-spacing:.03em">术语角标可点击 · 段末「译」可展开</span>
</div>
<div class="layout">
<main>
'''

if __name__ == '__main__':
    main()
