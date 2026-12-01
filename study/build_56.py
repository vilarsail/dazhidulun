#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷五十六 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、PUNCT_TURN 对话守卫、
 find_from 重复标记查找（卷 23 先例）、SEC_STARTS 单调断言（卷 37 先例）、
 qcard/经声部链号轨（卷 27/33/44 先例）、jing_first 变体（卷 50 先例）、
 段尾「◎」剥除（卷 31/34/50 先例，本卷实际无◎，保留机制）；
 译文对位前将「问说/答说/回答说/回答道/回答/问曰/答曰」归一为「问：/答：」
 ——本卷译文多用「回答说：」式措辞，不归一则问答对位失败（卷 50 先例）。）

用法（在项目根目录运行）：
    python3 study/build_56.py split/56.md split/56.notes.md study/56.html

数据：
    split/56.md        原文＋白话逐段对照
    split/56.notes.md  ①—㊾ 术语注释（本卷实际 49 条）
输出：
    study/56.html      单文件自包含教学页（一卷一页）

卷五十六结构（通读 split/56.md 后手工标注；卷中实含两品——释顾视品
第三十＋释灭诤乱品第三十一，卷中换题一次；五组【经】/【论】交替）：
    章壹   顾视品·经——诸天三反称叹须菩提承佛神力说深般若；佛印可「虽
           无法可得而有三乘之教」；佛自述然灯授记本事；诸天重赞不取不舍
    章贰   顾视品·论释——三反称叹与会众名义；空不断灭三乘宛然（义理
           核心）；「即是佛」是世界中语（太子必为王喻）
    章叁   顾视品·经——佛普观四众告帝释：魔不能得便（空不受空便）、
           人非人不能得便（四无量心）、终不横死（等心供给）、诸天应
           闻般若、空舍旷野人住处三处不怖畏
    章肆   顾视品·论释——何以告帝释·普观之义；憍尸迦名义（三十三天
           因缘）；名字经卷即般若；魔义四魔与「得便」诸相；不得便之
           辩两回合（魔力甚大／三解脱门受便处难）；善男子善女人之称
           与女人五碍；空与四无量心何先后；不横死义；诸天何以不闻
           般若；内因外因三处无畏
    章伍   顾视品·经论——诸天发愿守护（以菩萨因缘故三宝出世间）；
           供养菩萨即是供佛；满中二乘不如初发意菩萨；二乘何以不如之辩
    章陆   灭诤乱品·经——帝释叹总摄五度三乘；三种人不得坏般若；长夜
           安立众生于六度；现世后世功德；摩祇药喻（般若灭诸法诤乱）
    章柒   灭诤乱品·论释——闻受持亲近读诵为他说正忆念八事逐释；以手
           障鉾喻；毒蛇虾蟆喻
    章捌   灭诤乱品·经——诸天十方佛共护、善法转增；四种正行；回向
           萨婆若与六度思惟；世间／出世间六度与高心
    章玖   灭诤乱品·论释——何以重说三种人；大威德故人皆信受；未入
           位者谏喻自心；世间六度是行者初门

语义层（CHAIN / ROUND_GROUPS / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · CHAIN 43 单元：壹章经文 4 目；论释按义理立目（答问之连续小段合并
    于问答单元）；肆章论释最密（12 目）因魔义问答层层相生；
  · 一组嵌套攻防立 ROUND_GROUPS（不得便之辩 2 回合：魔力甚大之难、
    三解脱门受便处之难）；其余十余个孤立问答（何以告帝释、憍尸迦
    名义、何者是魔、余处皆言菩萨等）非答中再起问的连环攻防，不立
    回合，以问卡／问声部承担发问（卷 47–49 先例）；
  · 他宗问难三处：魔力甚大云何不得便（现实相违之难）、菩萨住三解脱
    门则是受便处（义理之难）、二乘已证实际何以不如菩萨（二乘立场之难）；
  · STORIES 留空：本卷叙事（然灯授记）在【经】文中，经声部如实承担，
    不改标缘声部；摩伽三十三天因缘半叙半释，保守保持答声部。
"""
import re, os, html, sys

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用，卷 6/62 先例）
    SRC = os.path.join(_BASE, 'split', '56.md')
    NOTES = os.path.join(_BASE, 'split', '56.notes.md')
    OUT = os.path.join(_BASE, 'study', '56.html')

# ---------------- 1. 解析正文块 ----------------
PUNCT_TURN = '。？！；：”'   # 问曰：/答曰： 之前出现这些字符，才算对话轮换标记

def norm_trans(t):
    """译文对位前归一：本卷（及诸卷）译文措辞不一，统一为 问：/答：
    （卷 50 先例；仅改译文措辞，不动原文）。"""
    return (t.replace('回答道：', '答：').replace('回答说：', '答：')
             .replace('回答：', '答：').replace('答说：', '答：')
             .replace('问说：', '问：').replace('问曰：', '问：')
             .replace('答曰：', '答：'))

def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段。
    只在对话轮换处切——问曰：/答曰： 须居段首，或紧邻句末标点；
    「尔时，世尊以偈答曰：」式的行文标记不切（否则碎块+译文重复）。"""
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
    # 段尾「◎」（分段工具残留）统一剥除（卷 31/34/50 先例；本卷无◎，机制保留）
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
    # 译文措辞归一（须在悬挂标记搬移之前，否则「答：」对不上位）
    for m2 in merged:
        m2['trans'] = norm_trans(m2['trans'])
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
# 链条 43 单元：（标签, 锚点, 领读）——壹章经 4 + 贰章论 3 + 叁章经 5 +
# 肆章论 12 + 伍章经论 3 + 陆章灭诤乱经 5 + 柒章论 3 + 捌章经 4 + 玖章论 4
CHAIN = [
    # —— 壹 顾视品·经：诸天三反称叹 ——
    ('经·诸天三反称叹', '尔时，诸天王及诸天',
     '天叹须菩提承佛神力说深般若；行是般若不远离者，「我辈视是人如佛」。'),
    ('经·佛印可·三乘之教', '尔时，佛告诸天子',
     '佛印可：般若中虽无法可得，而有三乘之教；于六度中求佛不可得，离六度求佛亦不可得。'),
    ('经·然灯授记', '佛语诸天子：“菩萨摩诃萨',
     '佛自述本事：然灯佛时华严城四衢道头见佛闻法，即不离六度诸行，蒙授记当作释迦牟尼。'),
    ('经·诸天重赞·不取不舍', '尔时诸天子白佛言',
     '天闻广明重赞希有：般若令菩萨得萨婆若，于色乃至一切种智不取不舍。'),
    # —— 贰 顾视品·论释：空而不断 ——
    ('论·三反称叹与会众', '释曰：人以欢喜之至',
     '欢喜至极则三反称叹；逐一点出天王诸天梵天伊赊那神仙天女——叹者何人。'),
    ('论·空不断灭·三乘宛然 ★', '所以者何？诸法若毕竟空',
     '本卷义理眼目：若毕竟空则不应修三乘功德——般若空不堕断灭、分别不生着，二事不取定相。'),
    ('论·「即是佛」是世界语', '佛然其赞，更说甚深因缘',
     '诸法和合故有佛，无自性；菩萨能如是行「即是佛」——如太子未正位必当为王。'),
    # —— 叁 顾视品·经：般若现世功德 ——
    ('经·顾视四众·魔不得便', '尔时，佛观四众和合',
     '「顾视品」题眼：佛普观四众告帝释——谛了色空，空不能得空便；无事可得便，谁受恼者。'),
    ('经·人非人不能得便', '“复次，憍尸迦！是善男子',
     '人非人不能得便——一切众生中善修慈悲喜舍四无量心，以无所得故。'),
    ('经·终不横死', '“憍尸迦！是善男子、善女人终',
     '受持般若者终不横死——行檀波罗蜜，于一切众生等心供给故。'),
    ('经·诸天应闻般若', '“复次，憍尸迦！三千大千世界',
     '三千大千世界诸天有发心而未闻般若者，今应闻受持亲近读诵正忆念。'),
    ('经·三处住不怖畏', '“复次，憍尸迦！诸善男子',
     '空舍旷野人住处，三处住终不怖畏——明内空外空乃至无法有法空，以无所得故。'),
    # —— 肆 顾视品·论释：魔义与不得便之辩 ——
    ('何以告帝释·普观之义', '问曰：此中佛观四部众已',
     '答：先示好宝后赞宝所能；普观令众生知佛顾念则不自轻，不自轻故堪任听法。'),
    ('释·憍尸迦名义', '问曰：先言“释”是字',
     '答：帝释本憍尸迦婆罗门，与三十二友共修福生忉利天——大人唤之，故称其本姓。'),
    ('释·名字经卷即般若', '此中所说“般若波罗蜜”者',
     '般若无语言相，而因语言经卷能得——故以名字经卷名为般若波罗蜜。'),
    ('释·魔何故恼菩萨', '问曰：何者是魔？何故恼菩萨',
     '答：魔名自在天主，佛菩萨度其民、空其境界，故起恨仇嫉；四魔之中以般若力坏烦恼魔与天魔。'),
    ('魔力甚大云何不得便', '问曰：魔力甚大',
     '答：为诸佛菩萨所护；善修诸法空而不住空——如无疮则不受毒。'),
    ('住三解脱门岂非受便处', '问曰：菩萨住三解脱门',
     '答：三解脱门无有自性，于空无相无作亦不着——魔及魔民不得其便。'),
    ('释·善男子善女人之称', '问曰：余处皆言“菩萨摩诃萨”',
     '答：先说实相智慧难受，能受者是菩萨摩诃萨；今说供养受持读诵等杂说，故称善男子善女人。'),
    ('复次·女人五碍亦得作佛', '复次，《经》中说女人有五碍',
     '五碍是就一身事说；佛说「善男子、善女人」，正为开女人作佛之门。'),
    ('空与四无量心何先后', '问曰：先说不得便因缘',
     '答：魔作恐怖多不现本形，故说诸法空；人来骂詈刀杖，故用四无量心——二法前后无在。'),
    ('释·不横死', '“不横死”者，所谓无罪而死',
     '横死者错投药、不顺药法、无看病人、饥寒夭命；菩萨等心供给一切众生故不横死。'),
    ('诸天何以不闻般若', '问曰：此天发心',
     '答：人中发心生天，五欲覆心；色界味着禅定——故说不闻者应闻受持。'),
    ('内因外因·三处无畏', '复次，先说魔及魔民不能得',
     '空三昧四无量心是内因缘，佛嘱诸天守护是外因缘；空舍多鬼魅、旷野多虎狼、人住处众难少。'),
    # —— 伍 顾视品·经论：诸天守护与供佛 ——
    ('经·诸天发愿守护', '尔时，三千大千世界中诸四天王天',
     '诸天白佛愿守护受持般若者：以菩萨因缘故断三恶道、有三乘圣果、三宝出现于世。'),
    ('经·供养菩萨即是供佛', '佛语释提桓因：“如是',
     '佛印可：供养菩萨即是供养我；满中二乘不如初发意菩萨——以有菩萨因缘故有三乘诸佛。'),
    ('论·二乘何以不如菩萨', '问曰：二乘已证实际',
     '答：三事不如——用萨婆若心行般若、常不离六度诸功德、能断三恶道出生三乘。'),
    # —— 陆 灭诤乱品·经：受持今世功德 ——
    ('经·帝释叹总摄诸法', '尔时释提桓因白佛言：“世尊',
     '帝释叹：受般若总摄五度三乘，得今世功德——变身如佛游诸佛界，以三乘法度脱众生。'),
    ('经·三种人不得坏般若', '佛告释提桓因：“憍尸迦！若',
     '外道梵志、魔魔民、增上慢人欲坏菩萨般若心——适生此心即时灭去，终不从愿。'),
    ('经·长夜安立众生于六度', '“以众生长夜贪诤故',
     '众生长夜贪诤破戒斗诤懈怠乱心愚痴——菩萨悉舍内外法，安立众生于六度三乘。'),
    ('经·现世后世功德', '“憍尸迦！是为菩萨摩诃萨行',
     '现世功德如上；后世功德：得阿耨菩提转法轮，所愿满足入无余涅槃。'),
    ('经·摩祇药喻', '“譬如，憍尸迦！有药名摩祇',
     '蛇欲食虫，虫趣药所，蛇闻药气即还去——般若威力，斗诤随起随灭；并能灭着五众乃至着涅槃。'),
    # —— 柒 灭诤乱品·论释：八事与二喻 ——
    ('论·闻受持读诵八事', '释曰：“闻”者，若从佛',
     '闻→受→持→亲近→读→诵→为他说→正忆念，逐字释；正忆念是一切善法之根本。'),
    ('论·以手障鉾喻', '是般若波罗蜜神力故',
     '恶心即时灭去终不成愿——如人以手障鉾，但自伤其手，鉾无所损。'),
    ('论·毒蛇虾蟆喻', '譬如毒蛇欲食虾蟆',
     '坏法恶人随逐行般若者，般若力故瞋恚邪见之毒即时消灭——或降伏得道，或作弟子，或复道还去。'),
    # —— 捌 灭诤乱品·经：善法转增与六度思惟 ——
    ('经·诸天共护·善法转增', '“复次，憍尸迦！三千大千世界中',
     '诸天与十方诸佛共护受持般若者；不善法灭善法转增——六度诸三昧陀罗尼以无所得故转增。'),
    ('经·四种正行', '“是人自不杀生，教人不杀生',
     '自不行·教人行·赞行法·赞行人——四种正行贯穿十善六度三昧，直至一切种智。'),
    ('经·回向萨婆若·六度思惟', '“是菩萨摩诃萨行六波罗蜜时',
     '布施与众生共已回向阿耨菩提；自念不施则贫、不戒堕恶、不忍根毁——以思惟策进不堕六蔽。'),
    ('经·世间与出世间六度', '释提桓因白佛言：“世尊！希有',
     '着吾我故行世间六度则生高心；三轮体空行出世间六度不生高心——回向萨婆若故。'),
    # —— 玖 灭诤乱品·论释：重说之问与世间初门 ——
    ('论·何以重说三种人', '问曰：先已说魔若魔民等三种',
     '答：先说求便恐怖，中说不随其愿，后说恶心即时灭去——三番各有一义。'),
    ('论·大威德故人皆信受', '“所语人皆信受”者',
     '福德智慧成大威德，设使妄语人皆信受；结使虽起，智慧思惟不令覆心——今世功德。'),
    ('论·未入位者谏喻自心', '是菩萨未入正位',
     '或时起悭等烦恼，当谏喻其心：不施则贫、贫则不能利他、不能成就众生净佛世界。'),
    ('论·世间六度是初门', '问曰：若世间波罗蜜等',
     '答：与正道相似，是行者初门——先行相似法，后得真道。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
ROUND_GROUPS = [
    ('不得便之辩', [
        ('问曰：魔力甚大', '魔力大，云何不得便？',
         '答：为诸佛菩萨所护；善修诸法空而不住空——如无疮则不受毒。'),
        ('问曰：菩萨住三解脱门', '住三解脱门，岂非受便处？',
         '答：三解脱门无有自性，于空无相无作亦不着——魔终无所乘。'),
    ], '问曰：余处皆言“菩萨摩诃萨”'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：魔力甚大',           # 现实相违之难：现见道力尚少
    '问曰：菩萨住三解脱门',     # 义理之难：与一切法相违
    '问曰：二乘已证实际',       # 二乘立场之难：福田何以不如初发意菩萨
}

# 故事/对话区间：本卷叙事（然灯授记）在【经】文中，经声部如实承担；
# 摩伽三十三天因缘半叙半释，保守保持答声部——故 STORIES 留空。
STORIES = []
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
    （问卡若是某链条单元，补链号锚点与进度轨——卷 27/33 先例）"""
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

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 49 条

    # ---- 卷内定位（五组【经】/【论】交替＋卷中换题） ----
    i_title = find(blocks, '大智度论释顾视品第三十')          # 块0 卷首标题
    i_author = find(blocks, '圣者龙树造')
    i_lun1   = find(blocks, '【论】')                          # 顾视品论释一
    i_jing2  = find_from(blocks, '【经】', i_lun1 + 1)
    i_lun2   = find_from(blocks, '【论】', i_jing2 + 1)
    i_jing3  = find_from(blocks, '【经】', i_lun2 + 1)
    i_pin2   = find(blocks, '大智度论释灭诤乱品第三十一')      # 品题（卷中换题）
    i_lun4   = find_from(blocks, '【论】', i_pin2 + 1)
    i_jing5  = find_from(blocks, '【经】', i_lun4 + 1)
    i_lun5   = find_from(blocks, '【论】', i_jing5 + 1)
    i_volend = find(blocks, '大智度论卷第五十六')

    SEC_STARTS = [i_lun1, i_jing2, i_lun2, i_jing3, i_pin2, i_lun4, i_jing5, i_lun5]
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

    # 小问卡：回合首块＋手工节开篇之问（肆章开篇、玖章开篇）
    qcard_set = {find(blocks, '问曰：此中佛观四部众已'),
                 find(blocks, '问曰：先已说魔若魔民等三种')}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    caption_set = {i_title, i_author, i_pin2}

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
        jing_next = False   # 上一块是否为【经】标记（持续到【论】复位，卷 32/46/50 先例）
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
                jing_next = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            if jing_next and not (o.startswith('圣者龙树') or o.startswith('后秦龟兹国')):
                no, lab, note = chain_map.get(i, (None, None, ''))
                H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if i in caption_set or o.startswith('圣者龙树') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第五十六 终 ——</div>')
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

    # —— 壹 顾视品·经：诸天三反称叹 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>顾视品 · 经——诸天三反称叹</h2>
    <span class="meta">四目 · 约{chars(0, i_lun1)}千字</span></div>
    <p class="lead">【经】须菩提说般若毕，诸天三反称叹「快哉」，愿视行般若者如佛；佛印可「虽无法可得，而有三乘之教」，并自述然灯佛时受记本事——以已证之行，为「视菩萨如佛」作证。</p>''')
    emit_range(0, i_lun1 - 1)
    H.append('</section>')

    # —— 贰 顾视品·论释：空而不断 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>论释 · 空不断灭，三乘宛然</h2>
    <span class="meta">三目 · 约{chars(i_lun1, i_jing2)}千字</span></div>
    <p class="lead">【论】为什么值得三反称叹？若一切法毕竟空，就不应修三乘功德——而般若「虽毕竟空而不堕断灭，虽分别三乘亦不生着心」；行般若的菩萨「即是佛」，是世界中语：太子虽未正位，必当为王。</p>''')
    emit_range(i_lun1, i_jing2 - 1)
    H.append('</section>')

    # —— 叁 顾视品·经：般若现世功德 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>顾视品 · 经——般若现世功德</h2>
    <span class="meta">五目 · 约{chars(i_jing2, i_lun2)}千字</span></div>
    <p class="lead">【经】佛普观四众（「顾视」由此得名），告帝释：受持般若者魔不能得便——空不受空便；人非人不能得便——四无量心；终不横死——等心供给；诸天应闻；三处住不怖畏。五重功德，下章论释逐一追问。</p>''')
    emit_range(i_jing2, i_lun2 - 1)
    H.append('</section>')

    # —— 肆 顾视品·论释：魔义与不得便之辩 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>论释 · 魔义与不得便之辩</h2>
    <span class="meta">十二目 · 两回合攻防 · 约{chars(i_lun2, i_jing3)}千字</span></div>
    <p class="lead">【论】本卷问答最密一章：何以普观后独告帝释？憍尸迦是谁？名字经卷何以即是般若？魔为何偏恨佛菩萨、四魔何由得坏？——「魔力甚大云何不得便」「住三解脱门岂非受便处」两难连环，收于「无疮不受毒」与「三解脱门无自性」。</p>''')
    emit_range(i_lun2, i_jing3 - 1)
    H.append('</section>')

    # —— 伍 顾视品·经论：诸天守护与供佛 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>顾视品 · 经论——诸天守护，供菩萨如供佛</h2>
    <span class="meta">三目 · 约{chars(i_jing3, i_pin2)}千字</span></div>
    <p class="lead">【经】三千大千世界诸天发愿守护受持般若者——因菩萨因缘故断三恶道、有三乘圣果、三宝出现于世；供养菩萨即是供佛，满阎浮提声闻辟支佛不如一初发心菩萨。【论】二乘已证实际，何以反不如？三事答之。</p>''')
    emit_range(i_jing3, i_pin2 - 1)
    H.append('</section>')

    # —— 陆 灭诤乱品·经：受持今世功德 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>灭诤乱品 · 经——受持的今世功德</h2>
    <span class="meta">五目 · 约{chars(i_pin2, i_lun4)}千字</span></div>
    <p class="lead">【经】换题灭诤乱品。帝释叹受般若总摄五度三乘；佛说外道、魔民、增上慢人欲坏般若，恶心适生即灭；菩萨以六度安立长夜诤乱众生；末以摩祇药为喻——般若威力，斗诤随起随灭。</p>''')
    emit_range(i_pin2, i_lun4 - 1)
    H.append('</section>')

    # —— 柒 灭诤乱品·论释：八事与二喻 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>论释 · 闻受持八事与神力二喻</h2>
    <span class="meta">三目 · 约{chars(i_lun4, i_jing5)}千字</span></div>
    <p class="lead">【论】闻、受、持、亲近、读、诵、为他说、正忆念——八事逐字拆解，正忆念是一切善法根本。两喻收神力之义：以手障鉾，但自伤其手；毒蛇逐虾蟆，闻药气毒即消歇。</p>''')
    emit_range(i_lun4, i_jing5 - 1)
    H.append('</section>')

    # —— 捌 灭诤乱品·经：善法转增与六度思惟 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>灭诤乱品 · 经——善法转增与六度思惟</h2>
    <span class="meta">四目 · 约{chars(i_jing5, i_lun5)}千字</span></div>
    <p class="lead">【经】诸天与十方诸佛共护，善法转增；「自不行·教人行·赞法·赞人」四种正行遍历诸法；菩萨自念不施则贫、不戒堕恶，以思惟策进六度；末明世间六度着吾我生高心、出世间六度三轮体空——回向萨婆若故。</p>''')
    emit_range(i_jing5, i_lun5 - 1)
    H.append('</section>')

    # —— 玖 灭诤乱品·论释：重说之问与世间初门 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>论释 · 重说之问与世间初门</h2>
    <span class="meta">四目 · 约{chars(i_lun5, len(blocks))}千字</span></div>
    <p class="lead">【论】三种坏般若之人前已说过，何以重说？——三番各有一义。末答关键一问：世间波罗蜜非是正道，佛何以说？——与正道相似，是行者初门；先行相似法，后得真道。</p>''')
    emit_range(i_lun5, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(offs):
        return ''.join(f'<a class="ol-ch" href="#ch-{n}">{n}　{CHAIN[n-1][0]}</a>'
                       for n in offs)
    CH_SEC = [(1, range(1, 5)), (2, range(5, 8)), (3, range(8, 13)), (4, range(13, 25)),
              (5, range(25, 28)), (6, range(28, 33)), (7, range(33, 36)),
              (8, range(36, 40)), (9, range(40, 44))]
    ol = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, num, title in [('sec-1', '壹', '顾视品·经：诸天三反称叹'), ('sec-2', '贰', '论释·空不断灭三乘宛然'),
                            ('sec-3', '叁', '顾视品·经：般若现世功德'), ('sec-4', '肆', '论释·魔义与不得便之辩'),
                            ('sec-5', '伍', '顾视品·诸天守护供佛'), ('sec-6', '陆', '灭诤乱品·经：今世功德'),
                            ('sec-7', '柒', '论释·八事与二喻'), ('sec-8', '捌', '灭诤乱品·经：善法转增'),
                            ('sec-9', '玖', '论释·重说之问与初门')]:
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
HERE = 56  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五十六</b>（顾视品·灭诤乱品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这是一部什么书？</h3>
    <p>《大智度论》是<b>龙树</b>（约二三世纪）为《摩诃般若波罗蜜经》（大品般若经，90 品）所写的<b>注释</b>，后秦时由<b>鸠摩罗什</b>在长安逍遥园译出。梵本十万偈，罗什「三分除二」译为一百卷——本页为卷五十六，释「顾视品」并「灭诤乱品」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>是发问——多数是龙树<b>自设</b>的引导性问题，标注为「问」；少数是代外道、二乘发出的<b>问难</b>，标注为「问·难」。<b>答曰</b>是论主的回答。<span class="fu-demo">复次</span>表示「再补充一条理由」。本卷【经】/【论】交替五组：经文出「经」声部，论释出「论」「问」「答」声部，左侧的<b>单元进度轨</b>为你防迷路。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-jing"></i>经 · 经文</span>
      <span><i class="sw sw-verse"></i>偈 · 诗体颂文</span><span><i class="sw sw-story"></i>缘 · 故事叙事</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（50–80 分钟）</h3>
    <p>① 壹贰章读诸天之赞与「空不断灭」义（10 分钟）→ ② 叁肆章精读<b>魔不得便之辩</b>——本卷义理核心（15 分钟）→ ③ 伍章诸天守护（5 分钟）→ ④ 陆玖章扫读灭诤乱品功德与二喻（15 分钟）→ ⑤ 读毕自测。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">空，而三乘宛然</div><div class="sub">毕竟空不堕断灭 · 分别不生着</div><div class="tap">点击展开</div></div>
    <div class="back">若毕竟空，岂不应废三乘功德？般若于此二事不取定相：空不断灭、分别不执着——诸天「快哉」之叹，叹的正是这个甚深。读般若遇「空」与「有」相违处，回到这里。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">空不受空便</div><div class="sub">无疮则不受毒</div><div class="tap">点击展开</div></div>
    <div class="back">魔以「得便」坏人：恐怖、五欲、供养、骂打。受持般若者谛了诸法空，空不能得空便；善修四无量心，人非人亦不能得便——内因缘空与无量，外因缘诸天守护。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">世间六度是初门</div><div class="sub">无方便生高心 · 三轮体空不生高</div><div class="tap">点击展开</div></div>
    <div class="back">无方便者行六度，内不离我心、外取诸法相，不能到佛道；出世间六度不得施者受者施物，回向萨婆若而不生高心。世间行是相似初门——先行相似法，后得真道。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="普观令会中众生知佛顾念则不自轻，不自轻故堪任听法；说功德应以白衣作证，白衣中帝释最大——如王顾眄群下，群下欣然自庆。"><b>问一</b>佛为什么普观四众之后，独告帝释？</div>
  <div class="qz" data-a="欲界众生是魔的「人民」，佛菩萨度其民、拔生死根、入无余涅槃，「空我境界」；又人皆趣佛、失其供养——邪正相违，故名怨家。四魔之中，般若力坏烦恼魔、天魔。"><b>问二</b>魔为什么独恨佛与菩萨？</div>
  <div class="qz" data-a="先说实相智慧难受，能受者即是菩萨摩诃萨；今说供养受持读诵等杂行，故称善男子善女人——佛并借此开女人作佛之门（五碍是一身事说）。"><b>问三</b>此处何以说「善男子、善女人」而不说菩萨摩诃萨？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五十七</b>　宝塔校量品：书写供养般若与起塔供养舍利，何者福多？——「一切种智从般若中生」；并及述诚品「般若在世，三宝不灭」的深井之喻。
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
<div class="credits">生成自 split/56.md 双语对勘版与 split/56.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五十六</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d56-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d56-trans')}catch(e){}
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
<title>大智度论 · 卷五十六 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第五十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">顾视品——诸天三反称叹 · 魔不得便之辩 — 灭诤乱品——受持今世功德 · 摩祇药喻</div>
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
