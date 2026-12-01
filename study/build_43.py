#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷四十三 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、find_from 重复标记、
 qcard 链号轨、jing_next 持续到【论】才复位（卷 32 先例）；
 节界锚点 SEC_STARTS 单调断言 fail fast（卷 37 先例）；
 卷 41 先例：SEC_STARTS 只取章首、J[0] 不作节界）

用法（在项目根目录运行）：
    python3 study/build_43.py split/43.md split/43.notes.md study/43.html

数据：
    split/43.md        原文＋白话逐段对照
    split/43.notes.md  ① 术语　释义……（本卷实际 41 条，①—㊶）
输出：
    study/43.html      单文件自包含教学页（一卷一页）

卷四十三结构（通读 split/43.md 后手工标注；释集散品第九之下 + 释行相品
第十，卷中换题一次；本卷卷题行连书「龙树菩萨造·后秦鸠摩罗什译」，无独立
造论者/译者行，故 J[0] = i_cap1 + 1）：
    章壹   集散品(下)·般若三问——何者是般若（实相不可破·离二边中道）、
           何以名般若（诸智慧中第一·因中说果）、是谁般若（世谛但属菩萨）；
           无所有不可得（十八空如大风散云）；水中月喻；三清净化生；
           化生之辩（供养无厌·本愿未满）
    章贰   行相品·无相门——无方便行色为行相；不受五重（行不行乃至不受
           亦不受）；空门与无相门；雹堕害谷喻；颇梨珠无定色；常无常二种
           皆堕取相；无相之辩四回合（着远离寂灭亦着·无受不受之异·
           弗沙佛赞释迦超越九劫）
    章叁   百八三昧·三事不异——首楞严为首百八三昧长列；诸佛授记；
           般若三昧菩萨三事不异；授记之辩二回合（涅槃一道·大城多门／
           取三昧相得授记耶）；佛赞无诤第一
    章肆   毕竟净·不可得而学——我乃至佛不可得毕竟净故；不出不生无得
           无作；空拳诳小儿；指月喻；不可得之辩二回合（新行菩萨两失·
           六十二见着般若／不见亦不见——入十八空故不见）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 本卷无叙事故事：弗沙佛赞释迦超越九劫为论中引证、空拳·指月·雹·
    颇梨珠皆为设喻，STORIES 留空；
  · 他宗问难判定四处：「实相常住何以又说第一」（前后说相违）、「经中
    常说五众在前何以先说六度」（引经次第不合）、「有力何用化生贪着其
    身」（行愿相违之难）、「行道取善恶相云何说无相」（事修为难）；其余
    （寂灭之疑·堕相之疑·不受之异·涅槃一道·无法可学）为论主设问；
  · 四组嵌套攻防：般若之辩（4）·无相之辩（4）·授记之辩（2）·不可得
    之辩（2），共 12 回合；30 目设 rail（含经文四目：般若三问经文、
    百八三昧、三事不异、学般若不可得）；10 张问卡（10 个问曰起头回合）；
    授记之辩·不可得之辩各一处「舍利弗问／难」起头的回合首块为问答合写
    （无 问曰/答曰 标记不可切分），保守保持论声部，发问由回合标签承担。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '43.md')
    NOTES = os.path.join(BASE, 'split', '43.notes.md')
    OUT   = os.path.join(BASE, 'study', '43.html')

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

# ---------------- 2. 语义标注层 ◆ 卷四十三（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 30 目（rail；含经文四目）——
CHAIN = [
    ('问：上来广说，何以言何者', '问曰：上来广说般若波罗蜜',
     '答：谦让门、不住门已说，今明般若体——一切诸法实相不可破不可坏，有佛无佛常住，非佛菩萨所作。'),
    ('释：离二边行中道', '复次，常是一边',
     '常断、常无常、苦乐、色无色、无明与尽、菩萨与六度、佛与菩提、般若与非般若——二门广说无量般若相，离二边行中道。'),
    ('释：三门·无所有不可得', '复次，离有、离无',
     '离有离无离非有非无；般若空故无所有，求常无常无定相故不可得——十八空如大风散云、大火烧草、金刚摧山。'),
    ('释：般若第一', '“何以故名般若波罗蜜”者',
     '般若（秦言智慧）一切智慧中第一，无上无比无等穷尽到边——如佛众生中第一、涅槃诸法中第一、僧众中第一。'),
    ('问：实相常住，何以又说第一', '问曰：汝先说诸法实相',
     '答：因中说果、果中说因无咎——布不可食从布得食，见好画言好手；实相生智慧即果中说因；不二法门一相无相不应难。'),
    ('释：三智不及般若', '复次，世间三种智慧',
     '世俗巧便、离生、出世间三智——声闻辟支佛漏尽清净而无大慈悲，不能饶益一切；般若毕竟清净无所著故最殊胜。'),
    ('释：智慧相应名波罗蜜', '复次，是智慧为度一切众生故',
     '为度众生得佛道故，智慧相应受想行识身口业诸法和合名波罗蜜——智慧多故名般若，念定多故名禅。'),
    ('释：是谁般若·但属菩萨', '“是谁般若波罗蜜”者',
     '第一义无知者见者；世谛故属菩萨——凡夫如蝇乐不净不好莲花；声闻辟支佛无深慈悲大厌世间；成佛转名一切种智。'),
    ('问：五众在前，何以先说六度', '问曰：此经中常说五众在前',
     '答：五众种种因缘强令无所有难解，般若即是无所有易解——如水中月易明其空，天上月难令无所有。'),
    ('释：不离般若·三清净化生', '菩萨入是门，观诸法实相',
     '不恐不怖即不离般若——色离色性虚诳无所有；渐近萨婆若得心净身净相净，破取相法受法性生身，常化生不处胞胎。'),
    ('问：何用化生，贪着其身', '问曰：若有力如此',
     '答：二事故——诸佛是众生中宝供养无厌；本愿度众生、净佛世界未满。福德方便力故常不离诸佛。'),
    ('释：空门与无相门', '释曰：前品用',
     '前品以空门破诸法，此品以无相门破诸法——无方便观色堕相，堕相则失般若行；一切法空故无相可取。'),
    ('问：行道取相，云何说无相', '问曰：人知善恶果报',
     '答：取相为初学者说，无相为行道住解脱门者说，不以粗事为难；以无相相破善法相，无相亦自破——如雹堕害谷，雹自消灭。'),
    ('释：诸法无定相·颇梨珠喻', '复次，一切法无相相为实',
     '身不净强以为净，如小儿取净相长者笑之；瞋心见人弊、淫心见人好——憎爱皆虚妄；如颇梨珠随色变，自无定色。'),
    ('释：常无常二种·皆堕取相', '是色从种种因缘和合',
     '色如水沫如幻如梦；常有久住与真实二种、无常有念念灭与相续坏二种——初发心久行二菩萨皆堕取相，色常无常相不可得。'),
    ('问：五众可作常观，云何寂灭', '问曰：是五众可作常',
     '答：不见五众常无常相故知离自相——知离自相即是寂灭如涅槃。'),
    ('问：初自无相，云何说堕相', '问曰：若尔者',
     '答：根钝不自觉心离五众着，转复着远离寂灭——于无相中生着；三十七品乃至十八不共法随义分别。'),
    ('释：着我能观·杂行道', '若菩萨观外诸法皆无相',
     '言「我能作是观」即堕相；离着相非道又念是修行般若亦堕相——依止爱见着善法，杂行道尚不得小乘；与上相违名有方便。'),
    ('问：无受三昧与不受三昧何异', '问曰：前说无受三昧',
     '答：前为空故，此为无相故；不远离者常行不息以大慈悲故——疾得佛道，如弗沙佛赞释迦超越九劫。'),
    ('经：更有余三昧·百八三昧', '舍利弗言：“但不离是三昧',
     '更有余三昧：首楞严为首，宝印、师子游戏、金刚……百八三昧长列；行是三昧疾得佛，为过去现在诸佛授记——不见不念，都无分别念。'),
    ('经问：三昧与菩萨一异', '舍利弗问须菩提：“菩萨摩诃萨住',
     '住三昧从过去佛授记耶？——般若不异三昧、三昧不异菩萨，三事不异故无授记；入诸法等三昧中诸法无异。'),
    ('问：涅槃一道，何以更问余三昧', '问曰：如佛说涅槃一道',
     '答：未近涅槃多有余道，近涅槃惟空无相无作一道——如大城多门皆得入城，众川万流皆归于海。'),
    ('问：取三昧相，得授记耶', '尔时，舍利弗还以空智慧难须菩提',
     '答：三事不异故无授记；实无忆想分别我心、不作「我当入今入已入」念——心清净不着微妙法故诸佛授记。'),
    ('释：佛赞无诤第一', '复次，如先说，于诸三昧',
     '于诸三昧不作忆想分别，觉与不觉自性无所有故不知不念——须菩提自未得而善说，佛赞无诤第一如所赞不虚。'),
    ('经问：如是学为学般若耶', '舍利弗白佛言：“世尊！菩萨摩诃萨如是学',
     '如是学为学般若、乃至四念处十八不共法——皆不可得故；我乃至佛、五阴四谛三界六度四果皆不可得，毕竟净故。'),
    ('释：学三昧即学般若', '是时，舍利弗作是念',
     '般若空相、三昧种种分别相，云何学三昧为学般若？——般若气分皆在诸三昧中；毕竟净者不出不生、不得不作。'),
    ('问：毕竟空学六度，何云无法可学', '问曰：菩萨用是毕竟空',
     '答：诸法不如凡夫所著——凡夫闻佛说法于圣道果报皆着，污染于道；着无所有处以为有，如空拳诳小儿。'),
    ('释：指月喻·凡夫小儿', '如人以指示月',
     '愚者看指不看月——凡夫着音声语言不取圣人意，不得实义还于实中生着；着五众乃至佛道，名为「著者」。'),
    ('释：新行菩萨两失', '舍利弗问：“若菩萨如是行',
     '新行菩萨无方便，闻般若忆想分别欲取——「我舍世间乐复不得般若」两失；以六十二见九十八使着般若不得萨婆若。'),
    ('释：不见亦不见', '与此相违者，能行般若波罗蜜',
     '不见般若、不见行者、不见缘法、不见亦不见——得萨婆若；入十八空故不见，非以无智故不见。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('般若之辩', [
        ('问曰：上来广说般若波罗蜜', '上来广说，何以又问何者是般若？',
         '答：谦让门、不住门已说，今明般若体——实相不可破，有佛无佛常住。'),
        ('问曰：汝先说诸法实相', '实相常住，何以又说智慧第一？',
         '答：因中说果、果中说因无咎——布不可食从布得食，见好画言好手。'),
        ('问曰：此经中常说五众在前', '五众在前，何以先说六度？',
         '答：五众强令无所有难解，般若即无所有易解——水中月易明其空。'),
        ('问曰：若有力如此', '有此神力，何用化生贪着其身？',
         '答：供养诸佛无厌、本愿度生净佛世界未满——常不离诸佛。'),
    ], '大智度论释行相品第十'),
    ('无相之辩', [
        ('问曰：人知善恶果报', '行道取善恶相，云何说无相？',
         '答：取相为初学者说，无相为住解脱门者说——雹堕害谷，雹自消灭。'),
        ('问曰：是五众可作常', '五众可作常无常观，云何言寂灭？',
         '答：不见常无常相故知离自相——离自相即寂灭如涅槃。'),
        ('问曰：若尔者', '初自无相，云何说无方便堕相中？',
         '答：根钝转着远离寂灭——于无相中生着。'),
        ('问曰：前说无受三昧', '无受三昧与不受三昧有何差异？',
         '答：前为空故，此为无相故——弗沙佛赞释迦超越九劫。'),
    ], 'JING@“不远离”者'),
    ('授记之辩', [
        ('问曰：如佛说涅槃一道', '涅槃惟一道，何以更问余三昧？',
         '答：未近涅槃多有余道，近涅槃惟空无相无作——大城多门皆得入城，众川万流皆归海。'),
        ('尔时，舍利弗还以空智慧难须菩提', '取三昧相，得授记耶？',
         '答：三事不异故无授记——心清净不着微妙法故诸佛授记。'),
    ], 'JING@复次，如先说，于诸三昧'),
    ('不可得之辩', [
        ('问曰：菩萨用是毕竟空', '毕竟空学六度，何云无法可学？',
         '答：诸法不如凡夫所著——着无所有处以为有，如空拳诳小儿。'),
        ('舍利弗问：“若菩萨如是行', '如是学则不学般若、不得萨婆若？',
         '答：新行菩萨忆想分别欲取两失——以六十二见九十八使着般若，不能得萨婆若。'),
    ], '与此相违者'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：汝先说诸法实相',             # 实相常住与智慧第一前后相违之难
    '问曰：此经中常说五众在前',         # 引经次第不合之难
    '问曰：若有力如此',                 # 有力何用化生贪着其身
    '问曰：人知善恶果报',               # 行道取善恶相，云何说无相
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
# 本卷无叙事故事：弗沙佛赞释迦为论中引证，空拳·指月·雹·颇梨珠皆为设喻。
STORIES = []
CUES = ()

PREF_LEADS = {}   # 本卷无序文

# 节开篇之问（升级为问卡；若同时是链条单元则带 rail）
# 本卷无独立的节开篇之问。另注：授记之辩·不可得之辩各有一处回合首块以
# 「舍利弗问／难」起头（尔时，舍利弗还以空智慧难须菩提…／舍利弗问："若菩萨
# 如是行…），且为问答合写而无 问曰/答曰 标记，无法切开——升级问卡会把
# 答语困进问卡，故保守保持论声部渲染，发问由回合标签承担。
QCARD_ANCHORS = []
QCARD_PREFIXES = ('问曰：',)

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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 41 条

    # ---- 卷内定位 ----
    i_cap1   = find(blocks, '大智度论释集散品')               # 卷题（集散品下·连书造译者）
    i_cap10  = find(blocks, '大智度论释行相品第十')           # 卷中换题（行相品）
    i_volend = find(blocks, '大智度论卷第四十三')             # 卷尾
    J = []                                                    # 四段【经】块
    st = 0
    for _ in range(4):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    assert all(J[n] < J[n + 1] for n in range(3)), f'【经】块位置异常: {J}'
    assert J[0] == i_cap1 + 1, f'首【经】应紧跟卷题（本卷无独立造译者行）: J[0]={J[0]}'

    # 节界锚点单调断言（卷 37 先例，fail fast）；J[0] 在壹章内部，不作节界
    SEC_STARTS = [i_cap1, i_cap10, J[1], J[2]]
    SEC_ENDS   = [i_cap10 - 1, J[1] - 1, J[2] - 1, i_volend]   # 含端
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

    # 小问卡：节开篇之问 + 每个以问卡前缀（问曰／舍利弗问难）起头的回合首块
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith(QCARD_PREFIXES):
            qcard_set.add(r[0])

    caption_set = {i_cap1, i_cap10}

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
                H.append('<div class="caption">—— 大智度论卷第四十三 终 ——</div>')
                continue
            if i in qcard_set and o.startswith(QCARD_PREFIXES):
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

    # —— 壹 集散品(下)·般若三问 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>集散品(下) · 般若三问</h2>
    <span class="meta">一经一论 · 十一目 + 五回合 · 约{chars(SEC_STARTS[0], SEC_ENDS[0])}千字</span></div>
    <p class="lead">【经】菩萨应思惟三问：<b>何者是般若？何以名般若？是谁般若？</b>——若法无所有不可得，是般若波罗蜜；舍利弗连环追问「何等法无所有」，须菩提答十八空故；色离色性、无所有是色性；如是学渐近萨婆若，得身净心净相净、常得化生。【论】<b>般若之辩四回合</b>（实相不可破·离二边中道／因中说果／水中月喻／何用化生）；三智不及；<b>是谁般若</b>——世谛但属菩萨，成佛转名一切种智。</p>''')
    emit_range(SEC_STARTS[0], SEC_ENDS[0])
    H.append('</section>')

    # —— 贰 行相品·无相门 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>行相品 · 无相门</h2>
    <span class="meta">一经一论 · 八目 + 四回合 · 约{chars(SEC_STARTS[1], SEC_ENDS[1])}千字</span></div>
    <p class="lead">【经】无方便行色为行相乃至「我行般若有所得」亦是行相；受念妄解为色作行则不离生死；有方便者不行色不行相——<b>色即是空空即是色</b>；<b>行亦不受、不行亦不受、不受亦不受</b>，是诸法无所受三昧。【论】<b>无相之辩四回合</b>：行道取相云何说无相（雹堕害谷）／五众云何寂灭／初自无相云何堕相（着远离寂灭亦是着）／无受不受之异（弗沙佛赞释迦超越九劫）；颇梨珠无定色。</p>''')
    emit_range(SEC_STARTS[1], SEC_ENDS[1])
    H.append('</section>')

    # —— 叁 百八三昧·三事不异 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>百八三昧 · 三事不异</h2>
    <span class="meta">一经一论 · 五目 + 二回合 · 约{chars(SEC_STARTS[2], SEC_ENDS[2])}千字</span></div>
    <p class="lead">【经】更有余三昧：须菩提自首楞严起长列<b>百八三昧</b>；行是三昧疾得佛，为过去现在诸佛授记——不见不念都无分别念；<b>般若三昧菩萨三事不异</b>，无授记无差别。【论】<b>授记之辩二回合</b>：涅槃惟一道何以更问余三昧（大城多门·众川归海）？取三昧相得授记耶（三事不异故无）？佛赞须菩提无诤第一。</p>''')
    emit_range(SEC_STARTS[2], SEC_ENDS[2])
    H.append('</section>')

    # —— 肆 毕竟净·不可得而学 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>毕竟净 · 不可得而学</h2>
    <span class="meta">一经一论 · 六目 + 二回合 · 约{chars(SEC_STARTS[3], SEC_ENDS[3])}千字</span></div>
    <p class="lead">【经】如是学为学般若——皆不可得故；我乃至佛、五阴四谛三界六度四果<b>皆不可得，毕竟净故</b>；不出不生无得无作名毕竟净；凡夫二边所缚、不信不住名为「著者」。【论】<b>不可得之辩二回合</b>：毕竟空学六度何云无法可学（空拳诳小儿）？如是学则不得萨婆若（新行菩萨两失·六十二见着般若）？——<b>指月喻</b>：愚者看指不看月；不见亦不见，入十八空故不见。</p>''')
    emit_range(SEC_STARTS[3], SEC_ENDS[3])
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    CH_BY_SEC = [CHAIN[0:11], CHAIN[11:19], CHAIN[19:24], CHAIN[24:30]]
    for sid, stitle, chs in [('sec-1', '壹 集散品(下)·般若三问', CH_BY_SEC[0]),
                             ('sec-2', '贰 行相品·无相门', CH_BY_SEC[1]),
                             ('sec-3', '叁 百八三昧·三事不异', CH_BY_SEC[2]),
                             ('sec-4', '肆 毕竟净·不可得而学', CH_BY_SEC[3])]:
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷四十三·集散品下）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 43  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷四十三</b>（集散品·下）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷四十二以「不住门」收束集散，本卷<b>集散品第九（下）</b>正面回答<b>般若三问</b>：何者是般若（诸法实相不可破）、何以名般若（诸智慧中第一）、是谁般若（世谛但属菩萨）——随后转入<b>行相品第十</b>：无相门破法，百八三昧，毕竟净不可得。本卷是罗什译本「逐品释」段落的一处高峰。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：三个关键词</h3>
    <p><b>离二边行中道</b>——常断、佛菩提、般若与非般若皆是一边，离二边即般若；<b>不受五重</b>——行亦不受、不行亦不受、行不行亦不受、非行非不行亦不受、不受亦不受；<b>三事不异</b>——般若不异三昧、三昧不异菩萨，故无授记相可得。比喻密集：水中月·雹·颇梨珠·空拳·指月。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替四组，卷中换题一次（行相品第十）；叁章有一整段<b>百八三昧</b>长列经文。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章般若之辩四回合（20 分钟）→ ② 贰章无相之辩＋不受五重（20 分钟）→ ③ 叁章百八三昧扫一遍名目即可、精读三事不异（15 分钟）→ ④ 肆章指月喻与新行菩萨两失（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">般若三问，三答一字</div><div class="sub">何者·何以名·是谁</div><div class="tap">点击展开</div></div>
    <div class="back">何者是般若——一切诸法实相，不可破不可坏，有佛无佛常住，离二边行中道；何以名般若——诸智慧中第一无上无比无等（因中说果）；是谁般若——第一义中无知者见者，世谛故但属菩萨，成佛时转名一切种智。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不受亦不受</div><div class="sub">无相门破法，五重不受</div><div class="tap">点击展开</div></div>
    <div class="back">行亦不受、不行亦不受、行不行亦不受、非行非不行亦不受、不受亦不受——般若自性不可得故。取相为初学者说，无相为住解脱门者说；着远离寂灭亦是着（于无相中生着），唯入十八空故不见，非以无智故不见。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">指月喻·毕竟净</div><div class="sub">不得实义，还于实中生着</div><div class="tap">点击展开</div></div>
    <div class="back">愚者看指不看月——凡夫着音声语言不取圣人意。毕竟净者「不出不生、无得无作」，我乃至佛皆不可得毕竟净故。新行菩萨「我舍世间乐复不得般若」两失，以六十二见九十八使着般若，不能得萨婆若——不见般若、不见行者、不见缘法，乃能得之。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="三问三答：何者是般若——一切诸法实相，不可破不可坏，有佛无佛常住；何以名般若——一切智慧中第一，无上无比无等，穷尽到边（因中说果）；是谁般若——第一义中无知者见者，为世谛故般若属菩萨，成佛时转名一切种智。"><b>问一</b>「般若三问」是哪三问？龙树如何分别作答？</div>
  <div class="qz" data-a="前说无受三昧为空故，此说不受三昧为无相故；此三昧行亦不受、不行亦不受、行不行亦不受、非行非不行亦不受、不受亦不受——般若自性不可得故，不与声闻辟支佛共。"><b>问二</b>前说「无受三昧」，此说「不受三昧」，有何差异？</div>
  <div class="qz" data-a="不见般若波罗蜜、不见行者、不见缘法、不见亦不见——与着心相违，能行般若得萨婆若。舍利弗更问不见因缘，佛答：入十八空故不见，非以无智故不见。"><b>问三</b>「不见亦不见」是什么意思？为什么说不见不是无智？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四十四</b>　释幻人无作品第十一：若诸法如幻，幻人行般若耶？——幻人无作，色幻幻空，于幻法中觅能行般若者了不可得；新发意菩萨的「幻」疑在此正面拆解。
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
<div class="credits">生成自 split/43.md 双语对勘版与 split/43.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷四十三（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d43-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d43-trans')}catch(e){}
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
<title>大智度论 · 卷四十三 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第四十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">释集散品第九(下)·行相品第十 — 般若三问 — 离二边中道 — 是谁般若 — 无相门·不受五重 — 百八三昧·三事不异 — 毕竟净·指月喻</div>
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
