#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷五十 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复标记查找（卷 23 先例）；本卷【经】后连续多个经文块，
 jing_next 持续到【论】分隔条才复位（卷 32/46 先例），但仅【经】后首块
 且 ≤60 字者出经文卡，其余一律经声部（本卷发趣品余为 60 余块连排短问答，
 若逐块出经文卡会淹没正文）；经文卡补链号锚点（卷 44 先例）；
 问答合写的 qcard 若同时是链条单元，补链号轨（卷 27/33 先例）；
 节界锚点 SEC_STARTS 单调断言 fail fast（卷 37 先例）；
 段尾「◎」（分段工具残留）统一剥除（卷 31/34 先例）。）

用法（在项目根目录运行）：
    python3 study/build_50.py split/50.md split/50.notes.md study/50.html

数据：
    split/50.md        原文＋白话逐段对照
    split/50.notes.md  ①—㊶ 术语注释（本卷实际 41 条）
输出：
    study/50.html      单文件自包含教学页（一卷一页）

卷五十结构（通读 split/50.md 后手工标注；释发趣品第二十之余＋释出到品
第二十一，卷中换题一次；六组【经】/【论】交替）：
    章壹   发趣品余·经——七地至十地登地图谱：七地二十法所不应着＋二十法
           应具足；八地四法、复五法；九地十二法；十地当知如佛（过九地住
           佛地，是名大乘发趣）
    章贰   论释·七地——不可得故不着（众生空/法空）；因见问答；具足空三
           义（七地以相空为具足）；自相空问答；三分清净；无缘大悲（得好
           宝欲与爱子喻）；不念众生·净佛世界问答；无生忍粗智细；说不二
           一相破魔网；转见转烦恼（烦恼即实相）；等定慧地；佛眼问答；不
           染爱（七地竟）
    章叁   论释·八地——顺入众生心（良医诊病喻）；七地欲取涅槃诸佛拥护；
           三种观佛国（世自在王佛将法积比丘）；如实观佛身（见法身是为见
           佛）；如幻三昧与报生三昧；随应受身乃至受畜生身（八地竟）
    章肆   论释·九地与十地——世界→世界海→世界种；得如所愿·知天语（四
           无碍）；胎生家姓眷属出家诸成就（佛传浓缩）；功德具足（罗汉自
           利重利他轻）；十地法云地降魔、诸佛光从顶入（九地竟）
    章伍   出到品·经——须菩提三问：是乘何处出至何处住（从三界出至萨婆
           若住，以不二法故）；是乘何处住（无住处）；谁当乘是乘出（无人
           乘出）——「若人欲使X出」十八番排比
    章陆   出到品·论释三答——更称之辩（何以更称而答·以近为远）；乘体之
           辩（是佛法还是菩萨法·一相与无相）；空难之辩（出世间何以说空）；
           无住之辩（前言住今言无住）；不可得之辩（二种不可得·于人何益）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · CHAIN 37 单元：壹章经文清单 6 目（法数骨架）；论释按「地」逐条立目，
    同一法目之连续小段合并；伍章经文按三问立 3 目；陆章论释按答/辩立 7 目；
  · 五组嵌套问答立 ROUND_GROUPS（更称之辩 2·乘体之辩 2·空难之辩 1·
    无住之辩 1·不可得之辩 2，共 8 回合）；发趣品余部四个孤立问答（因见·
    自相空·净佛世界·佛眼）非攻防嵌套，不立回合，保持 v-q/v-a 声部；
  · 他宗问难九处：自相空（经文取舍之难）、不念众生（行愿相违之难）、
    佛眼（七地何说得佛眼）、更称而答（佛行起难）、以近为远（时无形难）、
    一相与不一（前后相违）、出世间何以说空（义理之难）、前住今无住
    （前后相违）、不可得何益（实用之难）；因见云何、是佛法还是菩萨法、
    此云何不可得为论主设问；
  · STORIES 四则：白象入胎、右胁降生、逾城出家、法云地降魔——皆论释中
    引出的叙事段；转轮王地、瞿毗耶眷属等仅一语带过，不立故事。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '50.md')
    NOTES = os.path.join(BASE, 'split', '50.notes.md')
    OUT   = os.path.join(BASE, 'study', '50.html')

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
    t = trans.replace('回答道：', '答：').replace('回答：', '答：').replace('回答说：', '答：') \
        if trans else trans   # 「回答X：」回字会残留在上一片译文尾部，统一归一为「答：」再对位
    tps = [t for t in re.split(r'(?=(?:问：|答：))', t) if t] if t else []
    if len(tps) == len(pieces):
        return list(zip(pieces, tps))
    return [(p, trans) for p in pieces]

def parse_blocks():
    lines = [l.replace('◎', '') for l in open(SRC, encoding='utf-8').read().split('\n')]
    # 本卷卷末一段带「◎」（分段工具残留），统一剥除（卷 31/34 先例）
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

# ---------------- 2. 语义标注层 ◆ 每卷重写（通读原文后手工标注） ----------------
# 锚点规则：取原文段首 6–15 字，必须截在该段首个术语角标（①等）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 链条 37 单元：（标签, 锚点, 领读）——壹章经文清单 6 + 贰章七地释 10 +
# 叁章八地释 6 + 肆章九地十地释 5 + 伍章经三问 3 + 陆章论释三答 7
CHAIN = [
    # —— 壹 发趣品余·经（七地至十地登地图谱）——
    ('七地·二十法所不应着', '“云何菩萨不着我？”',
     '经文第一组清单：我、众生、断常二见、三界、三宝戒见等二十法，皆「毕竟不可得故」不着。'),
    ('七地·二十法应具足', '“云何菩萨应具足空',
     '第二组清单：具足空、无相证、三分清净、大悲、无生忍、一相、定慧等——二十法应具足。'),
    ('八地·具足四法', '“云何菩萨顺入众生心？”',
     '八地四法：顺入众生心、游戏神通、观诸佛国、如实观佛身。'),
    ('八地·具足五法', '“云何菩萨知上下诸根？”',
     '八地增五法：知上下诸根、净佛世界、如幻三昧、常入三昧、随应善根受身。'),
    ('九地·具足十二法', '“云何菩萨受无边世界所度之分？”',
     '九地十二法：受无边世界所度之分、知天语，及胎生家姓眷属出生出家、庄严佛树、功德成满。'),
    ('十地·当知如佛', '“云何菩萨住十地',
     '十地如佛：六度四念处乃至十八不共法、一切种智具足满；过九地住佛地——是名大乘发趣。'),
    # —— 贰 论释·七地 ——
    ('总释·不可得故不着', '者言：我等二十法',
     '龙树总答：我见僧见属众生空，断常戒见属法空——不可得故不着。'),
    ('释「因见」', '问曰：余者可知',
     '问：余者可知，「因见」云何？答：于因果法中着心取相——非因说因，或因果一异。'),
    ('释「具足空」三义', '“具足空”者，若菩萨',
     '三义：尽行十八空／行众生空法空／行毕竟空不着；七地以相空为具足。'),
    ('释「无缘大悲」', '“一切众生中具足慈悲智”者',
     '悲有三缘，此中无缘大悲名具足：深入实相后悲念众生——如得好宝，深心欲与爱子。'),
    ('净国问答', '问曰：若不念众生者',
     '问：不念众生云何净佛世界？答：教化不取相，善根福德清净——是无碍庄严。'),
    ('释「无生忍智」', '“无生法忍”者',
     '忍粗智细：初名忍后名智；于无生灭实相信受通达无碍不退，名无生忍。'),
    ('释「一相」破魔网', '“说诸法一相”者',
     '十二入皆魔网，唯不二法是实；为令众生离十二入，常说不二一相。'),
    ('释「转见转烦恼」', '“转见”者，是菩萨',
     '先转我见边见以入道，今转法见涅槃见直趣佛道；烦恼即实相，如转不净为净。'),
    ('佛眼问答', '问曰：是七地中',
     '问：七地何以说得佛眼？答：是中应学佛眼，于诸法无碍，似如佛眼。'),
    ('释「不染爱」', '“不染爱”者，是',
     '七地犹有肉身习气：入定不着、出定有着；故佛说于六尘中行舍心。（七地竟）'),
    # —— 叁 论释·八地 ——
    ('顺入众生心', '“顺入众生心”者',
     '如良医诊病知差久近：谁可度、何时可度、以何乘度——菩萨顺观众生心之所趣。'),
    ('游戏诸神通', '“游戏诸神通”者',
     '七地欲取涅槃，诸佛拥护还生度生心；好庄严神通，随意自在无挂碍。'),
    ('观诸佛国', '“观诸佛国”者',
     '三种观国：神通飞到／佛将至十方／天眼自见；初取净相，后得不着心故还舍。'),
    ('如实观佛身', '“如实观佛身”者',
     '佛身如幻如化，随众生业因缘所见；「见法身者，是为见佛」。'),
    ('如幻与报生三昧', '“入如幻三昧”者',
     '如幻三昧役心能作；报生三昧如人见色不用心力——自然成事，胜于如幻。'),
    ('随应受身', '“随众生所应善根受身”者',
     '知以何身何语何方便受身，乃至受畜生身而化度之。（八地竟）'),
    # —— 肆 论释·九地与十地 ——
    ('受无边世界所度分', '“受无边世界所度之分”者',
     '世界→世界海→世界种层层扩展；净不净杂三种世界中，摄取应度有利益者。'),
    ('得如所愿·知天语', '“得如所愿”者',
     '五度福德般若智慧具足故无愿不得；宿命智、愿智、四无碍智故通一切语。'),
    ('胎生家姓眷属出家', '“处胎成就”者',
     '白象入胎、右胁降生、刹利婆罗门贵姓、纯菩萨眷属、逾城出家——佛传诸成就。'),
    ('功德具足', '“一切诸善功德成满具足”者',
     '七地自利、八九地利他；罗汉自利重利他轻，诸天利他自未除——皆不名具足。（九地竟）'),
    ('当知如佛', '“当知如佛”者',
     '入法云地：眉间放光降魔，十方诸佛光从顶入——十地功德变为佛法。'),
    # —— 伍 出到品·经（三问）——
    ('三问之一·乘从三界出', '佛告须菩提：“汝所问',
     '是乘从三界中出，至萨婆若中住，以不二法故；下以「若人欲使X出」遍历诸法。'),
    ('三问之二·乘无住处', '“须菩提！汝所问是乘',
     '大乘无住处：一切法无住相；如法性非住非不住。'),
    ('三问之三·谁当乘是乘', '“须菩提！汝所问谁当乘',
     '无有人乘是乘出：乘、出者、所用法、出时皆无所有，毕竟净故。'),
    # —— 陆 出到品·论释三答 ——
    ('答一·何以更称而答', '问曰：佛已知须菩提所问',
     '般若十万偈非一坐说尽；异时异日故称第三问而答。'),
    ('答一·乘是菩萨法', '问曰：是乘为是佛法',
     '至金刚三昧功德清净变为佛法；至佛更无所去故言住——劫尽火烧三千世界喻。'),
    ('答一·一相与无相', '问曰：先言“不一故不合”',
     '问：不一不合与一相何以前后异？答：为引导凡夫说一相，实是无相。'),
    ('答一·出世间法亦空', '问曰：六波罗蜜有道俗',
     '问：出世间六度无所著何以说空？答：菩萨漏未尽或取相爱着，从凡夫法边生故亦空。'),
    ('答二·无住之答', '问曰：上言“是乘到萨婆若',
     '前说住今说无住——以空、不二法故言住；如幻如梦，虽有行住非实是住。'),
    ('答三·释「出」义', '者言：“出”者',
     '到佛道边出、成就故名出；乘者六度、出者菩萨——三法皆空。'),
    ('答三·毕竟净', '问曰：一切法本末不可得',
     '依无破有，于有得净于无未净；毕竟清净故——菩萨乘是乘出萨婆若。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('更称之辩', [
        ('问曰：佛已知须菩提所问', '何以更称而答？',
         '答：般若十万偈非一坐说尽；异时异日故称第三问。'),
        ('问曰：色有形可见', '时无形，何以近远相转？',
         '答：以不可思议神通力——梦中复梦，展转故是一夜。'),
    ], '以是故，更称其问而答'),
    ('乘体之辩', [
        ('问曰：是乘为是佛法', '是佛法还是菩萨法？',
         '答：是乘是菩萨法，至金刚三昧变为佛法；至佛更无所去故言「住」。'),
        ('问曰：先言“不一故不合”', '不一不合与一相相违？',
         '答：一相即无相；为引导凡夫，故说一相。'),
    ], '“实际”者，是诸法末后实相'),
    ('空难之辩', [
        ('问曰：六波罗蜜有道俗', '出世间六度何以说空？',
         '答：菩萨漏未尽或取相爱着；此法从凡夫法边生，云何是实。'),
    ], '是大乘即是无相'),
    ('无住之辩', [
        ('问曰：上言“是乘到萨婆若', '前言住今言无住？',
         '答：以空、不二法故言住——如幻如梦，虽有行住非实是住。'),
    ], '此中佛自说：“法性、法性相空'),
    ('不可得之辩', [
        ('问曰：有二种不可得', '此云何不可得？',
         '答：是法无故不可得——非智慧少不能得。'),
        ('问曰：一切法本末不可得', '不可得于人何益？',
         '答：依无破有，于有得净于无未净；毕竟清净义最究竟。'),
    ], '此中佛自说不可得因缘'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：若尔者，佛此中何以但说',   # 自相空之难（经文取舍）
    '问曰：若不念众生者',             # 净国之难（行愿相违）
    '问曰：是七地中',                 # 佛眼之难（七地何说得佛眼）
    '问曰：佛已知须菩提所问',         # 更称而答之难（佛行起难）
    '问曰：色有形可见',               # 时无形之难
    '问曰：先言“不一故不合”',         # 前后相违之难
    '问曰：六波罗蜜有道俗',           # 出世间何以说空之难
    '问曰：上言“是乘到萨婆若',        # 前住今无住之难
    '问曰：一切法本末不可得',         # 不可得何益之难
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('“处胎成就”者', '于兜率天上如故'),
    ('“生成就”者', '人所贵故'),
    ('“出家成就”者', '况诸凡细'),
    ('“当知如佛”者', '是名十地当知如佛'),
]
CUES = ()   # 本卷无对话引文声部

PREF_LEADS = {}   # 本卷无序跋

# ---------------- 3. 定位 ----------------
def find(blocks, anchor):
    for i, b in enumerate(blocks):
        o = b['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit('锚点未找到: ' + anchor)

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找——卷 23 先例"""
    for i in range(start, len(blocks)):
        if blocks[i]['orig'].strip() == anchor:
            return i
    raise SystemExit('锚点未找到(自后查找): ' + anchor)

def find_sub(blocks, anchor):
    for i, b in enumerate(blocks):
        if anchor in b['orig']:
            return i
    raise SystemExit('止点未找到: ' + anchor)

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
    is_verse = '\n' in b['orig'] and voice != 'jing'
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
    """小问卡：与大问卡同族样式的细粒度问题卡
    （问卡若是某链条单元，补链号锚点与进度轨，保证侧栏可定位——卷 27/33 先例）"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="qcard{nan} has-trans"{ch_attr}>{rail}<span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card_html(b, ch=None):
    """经文卡：【经】分隔条后紧邻的短经文（≤60字），含白话对照。
    经文卡若是链条单元，补链号锚点与进度轨（卷 44 先例）。"""
    inner = termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    ch_attr, rail = '', ''
    if ch:
        no, lab = ch[0], ch[1]
        ch_attr = f' id="ch-{no}"'
        rail = f'<span class="rail" title="单元 {no}/{CHAIN_TOTAL} · {lab}"><i>{no}</i></span>'
    return (f'<div class="lemma-card"{ch_attr}>{rail}<span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 41 条

    # ---- 卷内定位（六组【经】/【论】交替＋卷中换题） ----
    i_title  = find(blocks, '大智度论释发趣品第二十之余')     # 块0 卷首标题
    i_lun1   = find(blocks, '【论】')                          # 第一组【论】（发趣品余论释起）
    i_s3     = find(blocks, '“顺入众生心”者')                 # 叁章＝八地论释
    i_s4     = find(blocks, '“受无边世界所度之分”者')         # 肆章＝九地十地论释
    i_pin2   = find(blocks, '大智度论释出到品第二十一')       # 块118 出到品品题
    i_s6     = find_from(blocks, '【论】', i_pin2 + 1)        # 陆章＝出到品论释
    i_volend = find(blocks, '大智度论卷第五十')

    SEC_STARTS = [i_lun1, i_s3, i_s4, i_pin2, i_s6, i_volend]
    for a, b2 in zip(SEC_STARTS, SEC_STARTS[1:]):
        assert a < b2, f'大节边界非单调: {a} >= {b2}'   # fail fast（build_37 先例）

    chain_idx = [find(blocks, a) for _, a, _ in CHAIN]
    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            assert en > s, f'回合止点早于起点: [{gname}]{lab}'
            round_spans.append((s, en, gname, lab, lead, k + 1))

    # 小问卡：每个以「问曰」起头的回合首块（本卷无回合外的节开篇之问）
    qcard_set = set()
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    caption_set = {i_title, i_pin2}

    def voice_of(i, b):
        o = b['orig']
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e):
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 上一块是否为【经】标记
        jing_first = False  # 【经】后首块（短则出经文卡，其余一律经声部）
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
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True; jing_first = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            # 本卷【经】后有连续多个经文块：jing_next 持续到【论】分隔条才复位
            # （卷 32/46 先例）；但仅首块且 ≤60 字出经文卡，其余一律经声部——
            # 发趣品余经文为 60 余块连排短问答，逐块出卡会淹没正文
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                no, lab, note = chain_map.get(i, (None, None, ''))
                if len(o) <= 60 and jing_first and i not in story_set:
                    H.append(lemma_card_html(b, (no, lab) if no else None))
                else:
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_first = False
                continue
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第五十(释第十九品讫第二十品) 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b, chain_map.get(i)))
                continue
            v = voice_of(i, b)
            no, lab, note = chain_map.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    chain_map = {idx: (n + 1, lab, lead) for n, ((lab, _, lead), idx) in enumerate(zip(CHAIN, chain_idx))}
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 发趣品余·经 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>发趣品余 · 七地至十地登地图谱</h2>
    <span class="meta">六目 · 约{chars(0, i_lun1)}千字</span></div>
    <p class="lead">【经】须菩提问「云何菩萨住十地」，佛以法数作答：七地「二十法所不应着」又「二十法应具足」；八地四法、复五法；九地十二法；十地「当知如佛」。这是登地菩萨的检查表——先扫一遍清单，再随下一章的论释逐条入义。</p>''')
    emit_range(0, i_lun1 - 1)
    H.append('</section>')

    # —— 贰 论释·七地 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>论释 · 七地——不可得故不着</h2>
    <span class="meta">十目 · 四问答 · 约{chars(i_lun1, i_s3)}千字</span></div>
    <p class="lead">【论】龙树逐条释七地：二十法不可得故不着（众生空、法空）；具足空三义，七地以相空为具足；无相证可证不可修；无缘大悲深入实相而后悲念众生；定慧相等地，入定出定的最后一点着气，以六尘舍心化之。四个小问答穿插其间：因见云何、何以但说自相空、不念众生云何净国、七地何说得佛眼。</p>''')
    emit_range(i_lun1, i_s3 - 1)
    H.append('</section>')

    # —— 叁 论释·八地 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>论释 · 八地——神通游戏</h2>
    <span class="meta">六目 · 约{chars(i_s3, i_s4)}千字</span></div>
    <p class="lead">【论】八地之释：顺入众生心如良医诊病，知差久近可治不可治；七地欲取证涅槃，十方诸佛拥护还生度生心；三种观佛国之路径（世自在王佛将法积比丘为证）；「见法身者，是为见佛」；如幻三昧役心能作，报生三昧如人见色不用心力。</p>''')
    emit_range(i_s3, i_s4 - 1)
    H.append('</section>')

    # —— 肆 论释·九地与十地 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>论释 · 九地与十地——功德成满</h2>
    <span class="meta">五目 · 约{chars(i_s4, i_pin2)}千字</span></div>
    <p class="lead">【论】九地：世界→世界海→世界种层层扩展，受无边世界所度之分；六度具足故得如所愿；胎生家姓眷属出家诸成就，把一整部佛传浓缩成清单；七地自利、八九地利他，故功德具足。十地：坐道场入法云地，眉间放光降魔，十方诸佛光从顶入——十地功德变为佛法。</p>''')
    emit_range(i_s4, i_pin2 - 1)
    H.append('</section>')

    # —— 伍 出到品·经三问 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>出到品 · 须菩提三问</h2>
    <span class="meta">三问 · 约{chars(i_pin2, i_s6)}千字</span></div>
    <p class="lead">【经】发趣已毕，须菩提再问三题：这乘从哪里出、到哪里住？它究竟住在哪里？既然一切法不可得，谁在乘它而出？佛答：从三界出、至萨婆若住；无住处；无人乘——「若人欲使实际出／色空出／六度出……」十八番排比：凡欲使法出者，即是欲使无相法出。</p>
    <div class="bigq"><span class="bq-tag">问</span><p>是乘何处出、至何处住？——又，是乘何处住？——又，谁当乘是乘出？</p>
    <p class="trans">须菩提三问：这大乘之乘从何处出、到何处安住？其次，它究竟住在哪里？最后，既然一切法不可得，又是谁在乘它而出？佛以「从三界出、至萨婆若住」「无住处」「无有人乘」三答层层收摄。</p></div>''')
    emit_range(i_pin2, i_s6 - 1)
    H.append('</section>')

    # —— 陆 出到品·论释三答 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>论释三答 · 五场小辩</h2>
    <span class="meta">七目 · 五辩八回合 · 约{chars(i_s6, len(blocks))}千字</span></div>
    <p class="lead">【论】佛已答过二问，何以更称而答？——般若十万偈，非一坐说尽。是乘是菩萨法，至金刚三昧变为佛法，至佛更无所去故言「住」；一相实是无相；出世间六度亦空；「到萨婆若住」与「无住处」不相违——以空不二法故言住。末释「出」义：乘者六度，出者菩萨，三法皆空，毕竟净故。</p>''')
    emit_range(i_s6, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(offs):
        return ''.join(f'<a class="ol-ch" href="#ch-{n}">{n}　{CHAIN[n-1][0]}</a>'
                       for n in offs)
    CH_SEC = [(1, range(1, 7)), (2, range(7, 17)), (3, range(17, 23)),
              (4, range(23, 28)), (5, range(28, 31)), (6, range(31, 38))]
    ol = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, num, title in [('sec-1', '壹', '发趣品余·登地图谱'), ('sec-2', '贰', '论释·七地'),
                            ('sec-3', '叁', '论释·八地'), ('sec-4', '肆', '论释·九地与十地'),
                            ('sec-5', '伍', '出到品·经三问'), ('sec-6', '陆', '论释三答·五场小辩')]:
        ol += f'<a class="ol-sec" href="#{sid}">{num} {title}</a>'
        for s, rng in CH_SEC:
            if f'sec-{s}' == sid:
                ol += chain_links(rng)
    ol += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    H.append(FOOT_HTML.replace('OL_SECS', ol))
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
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 50  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十</b>（发趣品余·出到品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这是一部什么书？</h3>
    <p>《大智度论》是<b>龙树</b>（约二三世纪）为《摩诃般若波罗蜜经》（大品般若经，90 品）所写的<b>注释</b>，后秦时由<b>鸠摩罗什</b>在长安逍遥园译出。梵本十万偈，罗什「三分除二」译为一百卷——本页为卷五十，释「发趣品」之余并开「出到品」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题，标注为「问」；少数是代外道、声闻发出的<b>问难</b>，标注为「问·难」。<b>答曰</b>是论主的回答。<span class="fu-demo">复次</span>表示「再补充一条理由」。本卷上半是登地法数清单，左侧的<b>单元进度轨</b>为你防迷路。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-jing"></i>经 · 经文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替六组，经文出「经文卡」或「经」声部。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（45–75 分钟）</h3>
    <p>① 壹章速览法数清单（10 分钟）→ ② 贰章选读<b>具足空三义</b>与<b>无缘大悲</b>（10 分钟）→ ③ 叁肆章读八地九地诸成就与降魔叙事 → ④ 伍陆章精读<b>三问五辩</b>——本卷义理核心（15 分钟）→ ⑤ 读毕自测。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">登地是一张检查表</div><div class="sub">七地二十不着·二十具足……十地如佛</div><div class="tap">点击展开</div></div>
    <div class="back">发趣品以法数立骨架：不应着的（我、断常、三宝见）、应具足的（空、无生忍、大悲）、八地神通、九地功德、十地如佛。法数不是知识清单，每一条都是一处功夫——配合论释逐条入义。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不可得的三个层次</div><div class="sub">有无之净 → 毕竟净 → 乘空而出</div><div class="tap">点击展开</div></div>
    <div class="back">「依无破有」只于有得净，于无仍未清净（尚依止于无）；毕竟净则一切法本末不可得——菩萨正用这不可得法，乘是乘出萨婆若。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">住与无住不二</div><div class="sub">「到萨婆若住」何以又说「无住处」</div><div class="tap">点击展开</div></div>
    <div class="back">以空、不二法故言「住」——如幻如梦，虽有坐卧行住，非实是住；法性非住非不住。至佛更无所去，故假名曰住。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="自相空。住六地的菩萨福德深厚、根机锐利，惯于分别诸法取相，故七地正以「相空」为具足空来破它——佛或时也说有为空无为空、不可得空名具足空。"><b>问一</b>七地菩萨以什么为「具足空」？为什么？</div>
  <div class="qz" data-a="「若人欲使色空出，是人为欲使无相法出」——色空相本不出三界、不住萨婆若，法本无出无入；欲使法出，正是不达无相。"><b>问二</b>「若人欲使色空出三界」，过在何处？</div>
  <div class="qz" data-a="以空、不二法故言住：至佛更无胜处可去故言住，如劫尽火烧无所烧便自灭；同时一切法无住相，故非住非不住——两说不相违。"><b>问三</b>「乘至萨婆若住」与「是乘无住处」如何不相违？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十一</b>　胜出品：摩诃衍（大乘）与三界乃至一切声闻辟支佛法相较，何以名为「胜出」——大如品之前的正面立宗。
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
<div class="credits">生成自 split/50.md 双语对勘版与 split/50.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d50-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d50-trans')}catch(e){}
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
  var segs=[].slice.call(document.querySelectorAll('.seg[id^="ch-"]'));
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
<title>大智度论 · 卷五十 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷一：纸面排印风 ============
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
.sw-jing{background:var(--bronze)}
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
  <h1>大智度论<span class="vol">卷第五十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">发趣品之余——七地至十地登地图谱 — 出到品——是乘出三界至萨婆若三问</div>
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
