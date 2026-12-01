#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十九 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_29.py split/29.md split/29.notes.md study/29.html

数据：
    split/29.md        原文＋白话逐段对照
    split/29.notes.md  ① 术语　释义……（41 条，本卷实际 41 条）
输出：
    study/29.html      单文件自包含教学页（一卷一页）

卷二十九结构（通读 split/29.md 后手工标注；两个释论小节：
布施随喜心过上之余（第四十四之余）＋回向释论第四十五；
卷首【经】与「◎」同块，须特判渲染为分隔条＋经文卡）：
    章壹   随喜余义——释禅定解脱三昧名；二种三昧（慧解脱分／共解脱
           分）；禅慧二翼；禅定不可见闻云何随喜（以知他心智随喜）；
           未成佛云何知无漏心之难（无生忍不失六通、初心随喜）
    章贰   回向·少施得大福——六度在心不在事多少；败坏菩萨与成就菩
           萨；本生三例少施大报（薄拘罗·二十亿耳·须蔓耳，缘）；何等
           是方便回向（回向菩提·为度众生·大慈悲·三轮体净·念实相）；
           知实相云何更作福（大悲发起·火遇风薪）；少忍大忍·少进大
           进·少禅大禅·少慧大慧；口气入角声则远喻
    章叁   五波罗蜜与般若——五度与般若亦同亦异（种谷芸除喻）；檀二
           种净与不净（憍慢施·嫉妒施·贪报施·为名施·摄人施）；净施
           三重；五度无般若不得波罗蜜名字（轮宝·群盲·大军·无眼·
           命根五喻）
    章肆   三十二相——百劫种相之难（迦旃延子非三藏说；难陀·弥勒）；
           菩萨现种种身（首楞严经文殊现佛身；十四日月喻）；相二种具
           足不具足；声闻法三十二相业因缘逐相列举；摩诃衍：世谛说相、
           第一义说无相（福道慧道·生身法身）；阿私陀仙人相太子（缘）；
           何以三十二不多不少；相粗好细；不净器盛美食喻；身庄严心
           庄严二利
    章伍   菩萨家·鸠摩罗伽地·不离诸佛——发大悲心为生菩萨家（退转
           家不退转家）；鸠摩罗伽地（童真·法王子·文殊）；新学菩萨
           不应离佛（坏船济人·少汤投冰·象没泥·婴儿不离母六喻）；
           生忍法忍二行和合；念佛三昧（净水镜喻）；三界皆心所作、
           心即是佛；金翅鸟二翅喻

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；重复【经】/【论】标记用
find_from「自某块起向后」查找；卷首「◎【经】＋经文」同块特判为分隔条
＋经文卡。
标注取舍（宁保守）：
  · 薄拘罗·二十亿耳·须蔓耳三本生同段，整段标「缘」；阿私陀仙人相
    太子两段标「缘」；
  · 他宗问难判定：毘昙师「未成佛云何知无漏心」、声闻经「百劫种相」、
    三则以空难相（般若无所有云何得相／功德有别相云何法身无相／既断
    我相何以相庄严）标「问难」；其余多为论主设问；
  · 「少施之辩」二回合（六度何以复说／少施与六度义似不同）与「随喜
    之辩」一回合（答中再起问：未成佛云何知无漏心）为嵌套攻防。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '29'
SRC   = os.path.join(BASE, 'split', '29.md')
NOTES = os.path.join(BASE, 'split', '29.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '29.html')

# ---------------- 1. 解析正文块（与模板一致） ----------------
PUNCT_TURN = '。？！；：”'

def split_qa_pairs(orig, trans):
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
    lines = open(SRC, encoding='utf-8').read().split('\n')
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

# ---------------- 2. 语义标注层 ◆ 卷二十九（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：随喜余义（11 目）——
CHAIN1 = [
    ('释禅定解脱三昧名', '禅定者，四禅、九次第定',
     '禅定是四禅九次第定；解脱三昧含八背舍、三解脱门、慧共二解脱等。'),
    ('问：三昧已说，何以复说', '问曰：上六事中，三昧即是',
     '上六事中三昧已摄禅定解脱，何以复说？——彼略此广、彼名此义，凡四复次。'),
    ('答：二种三昧·略广之别', '答曰：有二种三昧',
     '慧解脱分但说未到地三昧；共解脱分具禅定解脱三昧——离欲得与求而得有别。'),
    ('问：彼亦难得，何以此独难得', '问曰：彼中三昧、智慧、解脱',
     '二乘三昧智慧解脱亦难得，何以独说此难得？'),
    ('答：共解脱阿罗汉难得·现世禅乐', '答曰：先以说是慧解脱分',
     '慧解脱分未尽甚深义；共解脱三明阿罗汉难得，且现世禅定乐（灭尽定·顶际禅·愿智·无诤）非直为涅槃。'),
    ('问：智慧最难，何以不重说', '问曰：若以禅、定、解脱、三昧',
     '智慧于一切法中最难微妙，何以不重说？'),
    ('答：禅慧二翼·施戒粗行不重', '答曰：上言“欲过声闻、辟支佛',
     '般若已说；禅慧二法如鸟两翼，所愿皆得；施戒身口粗行易得故不重说。'),
    ('问：禅定不可见闻，云何随喜', '问曰：菩萨以随喜心胜于声闻',
     '布施持戒眼见耳闻可随喜；禅定解脱是内心法，外人何从随喜？'),
    ('答：以知他心智随喜', '答曰：菩萨以知他心智',
     '菩萨以他心智照见二乘内心境界而起随喜。'),
    ('难：未成佛云何知无漏心', '问曰：知他心智法，有漏知',
     '毘昙义：有漏他心智只知有漏心——菩萨未成佛，云何知二乘无漏心？'),
    ('答：无生忍不失六通·初心随喜', '答曰：汝声闻法中尔',
     '摩诃衍中得无生忍断结使、世世不失六通，有漏他心智能知无漏心；初心菩萨见二乘得脱随喜——「我所欲度者，彼已得脱」。'),
]

# —— 章贰链：回向·少施得大福（25 目）——
CHAIN2 = [
    ('问：六度已说，何以复说', '问曰：前已说六波罗蜜',
     '六波罗蜜前已详说，何以复说？——彼总相说因缘，此别相说果报。'),
    ('答：彼说因缘，此说果报', '答曰：上总相说',
     '前说修行之因，此说少因感大果报之运作模式。'),
    ('难：少施与六度义似不同', '问曰：不尔！彼中说六',
     '难：彼说广普具足的六度，此言「少施乃至少智」，似与波罗蜜义不同。'),
    ('答：六度在心不在事多少', '答曰：不然！即是六波罗蜜',
     '六度义在心不在事多少——菩萨行若多若少皆是波罗蜜；引《贤劫经》八万四千波罗蜜。'),
    ('问：菩萨何以故少施', '问曰：菩萨何以故少施',
     '发大心的菩萨，为何经文偏偏说「少施」？'),
    ('答：种种因缘故少施', '答曰：有种种因缘故少施',
     '或福德未集贫故少施；或闻「功德在心」不求多物；或惧集财破戒恼众生。'),
    ('败坏菩萨与成就菩萨', '复次，菩萨有二种：一者、败坏',
     '败坏菩萨五盖覆心转身受富贵、劫夺取财作福；成就菩萨不失菩提心，在家财施、出家法施。'),
    ('在家出家皆随所有而施', '在家菩萨，虽行业成就',
     '在家随所有物而施（佛不赞多财布施但美心清净施）；出家护戒不畜财物——戒功德胜布施。'),
    ('缘：薄拘罗·二十亿耳·须蔓耳', '复次，菩萨闻佛法中本生因缘',
     '一诃梨勒果九十一劫不堕恶道；一房舍一羊皮九十一劫足不蹈地；耳上须蔓花布施香满一室——少施得大报三例。'),
    ('菩萨随多少而施·佛赞般若', '菩萨如是等本生因缘，少施得',
     '菩萨随所有多少而施；佛欲赞般若功德大故言「少施得大果」。'),
    ('难：薄拘罗亦得大报，何用般若', '问曰：如薄拘罗阿罗汉等',
     '薄拘罗等不修般若也得大报，何用般若波罗蜜？'),
    ('答：二乘有量，般若回向无量', '答曰：薄拘罗等虽得果报',
     '二乘果报有劫数限量、得小道入涅槃；菩萨般若方便回向故少施福德无量无边阿僧祇。'),
    ('问：何等是方便回向', '问曰：何等是“方便回向”',
     '这种化少为多的「方便回向」，究竟是什么？'),
    ('答：回向菩提·为度众生·大慈悲', '答曰：虽少布施，皆回向',
     '回向无上菩提故如菩提无量；为度一切众生故如众生无量；用大慈悲故如慈悲无量。'),
    ('三轮体净：实相和合故清净', '复次，菩萨福德诸法实相和合',
     '与者、受者、财物不可得故三分清净——如般若初品为舍利弗说。'),
    ('念福德如法性实际相', '复次，菩萨皆念所有福德',
     '念所有福德如相、法性相、实际相——如法性实际无量无边故福德亦无量。'),
    ('问：知实相无为，云何更作福', '问曰：若菩萨摩诃萨观诸法',
     '既观实相知如法性实际是无为灭相，云何更生心而作福德？'),
    ('答：大悲发起·火遇风薪·十方佛劝', '答曰：菩萨久习大悲心故',
     '大悲心发起还行福德业因缘——如火欲灭遇风薪则炽然；念本愿、十方佛来劝；如《渐备经》七地说。'),
    ('问：余四度多少云何知', '问曰：施多少可尔',
     '施戒多少可衡量，忍进禅智四度如何知多少？'),
    ('答：是皆可知', '答曰：是皆可知',
     '四度皆可分别多少；如忍有二种：身忍与心忍。'),
    ('身忍心忍·少忍大忍·众生忍法忍', '身忍者，虽身、口不动',
     '身口不动心不能制是少忍；身心俱忍如枯木是大忍；不分别骂者忍者忍法为大忍；众生忍少、法忍大。'),
    ('少进大进：意业大力', '“少进”者。有二：身进，心进',
     '身口进少、意进大——如大仙人瞋令大国磨灭；三业寂灭不动是大精进。'),
    ('少禅大禅：金刚三昧为大', '“少禅”者，欲界定、未到地',
     '不离欲名少；有漏少无漏大；未得无生忍禅少、得之为大；十六解脱相应定少、金刚三昧为大。'),
    ('少慧大慧：方便慧为大', '慧有二种：一者、世间',
     '世间慧少出世间慧大；闻思修展转增；发心慧少六度慧大；方便慧展转至十地。'),
    ('佛叹奇特：口气入角声则远', '佛叹菩萨奇特，于少事中得',
     '余人多舍财得福少；菩萨少而报大——如口气出声不远、入角中则能远。'),
]

# —— 章叁链：五波罗蜜与般若（8 目）——
CHAIN3 = [
    ('诸波罗蜜义如先说', '诸波罗蜜义，如先说',
     '诸波罗蜜详细内涵前文已释——本节专论五度与般若之关系。'),
    ('问：五度相即是般若相不', '问曰：五波罗蜜相即是般若',
     '五波罗蜜之相就是般若相吗？若是，不应五名差别；若异，何以欲行檀当学般若？'),
    ('答：亦同亦异·种谷芸除喻', '答曰：亦同、亦异：异者',
     '般若观实相不受不着；檀舍内外所有——以般若心行施，檀方名波罗蜜；五度种谷、般若芸除。'),
    ('问：今云何欲行檀当学般若', '问曰：今云何“欲行檀波罗蜜',
     '具体如何操作？'),
    ('答：檀二种：净与不净', '答曰：檀有二种',
     '不净施五种：憍慢施、嫉妒施、贪报施、为名施、摄人施——杂结行施名不净。'),
    ('净施三重：信果报·修心·大悲', '净施者，无是杂事',
     '净心信因缘果报不求今利为一重；不求后世但为涅槃为二重；大悲为众生求菩提为三重——般若心故能净施。'),
    ('般若舍着心：身妻子视如草土', '复次，般若波罗蜜力故',
     '般若舍诸法着心何况我心——舍吾我心故身及妻子视如草土尽以布施。'),
    ('五度无般若不得名字·五喻', '复次，诸余波罗蜜，不得般若',
     '如轮王无轮宝不名转轮圣王；群盲无导、大军无将、人身无眼、无命根余根灭——五度得般若则增益具足。'),
]

# —— 章肆链：三十二相（29 目）——
CHAIN4 = [
    ('难：百劫种相与世世相似', '问曰：声闻经中说：菩萨过三',
     '难：声闻经说三阿僧祇劫后百劫种相——今云何世世身体相似？'),
    ('答：非三藏说·难陀弥勒皆有相', '答曰：迦栴延子《阿毗昙鞞婆沙',
     '迦旃延子阿毗昙说非三藏说；三十二相余人亦有——难陀一浴众僧世世端政、弥勒白衣已有三相。'),
    ('摩诃衍：初发心不生恶心报似佛', '复次，是摩诃衍中，有菩萨',
     '摩诃衍中有菩萨从初发心乃至菩提初不生恶心——世世报得五通、身体似佛。'),
    ('问：未得佛道何得身相如佛', '问曰：菩萨未得佛道',
     '菩萨未得佛道，何得身相如佛？'),
    ('答：为度众生现种种身', '答曰：菩萨为度众生故',
     '为度众生或作转轮圣王、帝释、梵王乃至声闻辟支佛菩萨佛身。'),
    ('引《首楞严经》：文殊现佛身', '如《首楞严经》中，文殊师利',
     '文殊七十二亿反作缘觉般涅槃、现作佛号龙种尊——时世未应有佛而众生见佛身受化。'),
    ('问：作佛身与佛何差别', '问曰：菩萨若能作佛身',
     '菩萨既能现佛身说法度生，与真佛有何差别？'),
    ('答：有量有限·十四日月喻', '答曰：菩萨有大神力',
     '如幻师变化非真佛身；所度有量有限、不能遍满十方——如十四日月有光不如十五。'),
    ('无生忍法性身在七住地变似佛', '或有菩萨得无生法忍',
     '得无生法忍法性生身在七住地住五神通变身如佛；或初发意菩萨行业因缘得身相似佛。'),
    ('问：般若无所有，云何得相好', '问曰：三十二相，布施等果报',
     '三十二相是布施等果报；般若无所有如虚空——云何说欲得相好当学般若？'),
    ('答：相二种：具足如佛·不具足', '答曰：三十二相有二种',
     '具足如佛、不具足如转轮圣王难陀等——般若与布施和合故能具足相好如佛。'),
    ('问：云何布施得三十二相', '问曰：云何布施等得三十二相',
     '布施如何具体转化成身相？'),
    ('答：受者得五事益身故施者具轮相', '答曰：如檀越布施时',
     '受者得色力等五事益身故，施者具手足轮相——戒忍等亦如是各具三十二相。'),
    ('声闻法：三十二相业因缘', '何等是三十二相？一者、足下',
     '足下安立相由世世坚固持戒得——初相者自于法中无能动者。'),
    ('相因缘续：千辐轮至梵声相', '以如法养护人民及出家沙门',
     '千辐轮、长指、足跟满、缦网、柔软、金色、师子相……一相一业因缘。'),
    ('相因缘收束：声闻法三十二相业', '恭敬尊长、迎逆侍送故',
     '四十齿、齿齐密、白牙、广长舌、梵声、肉髻、眉间白毛——是为声闻法三十二相业因缘。'),
    ('摩诃衍：世谛说相·第一义说无相', '摩诃衍中三十二相业因缘者',
     '世谛故说三十二相、第一义谛故说无相；福道说相、慧道说无相；生身说相、法身说无相。'),
    ('问：功德有别相，云何法身无相', '问曰：是十力、四无所畏功德',
     '难：十力四无畏亦各有别相，云何说法身无相？'),
    ('答：无漏法三三昧相应皆名无相', '答曰：一切无漏法，十六行',
     '无漏法十六行三三昧相应皆名无相；为见色欢喜发道心者现三十二相而不破无相法。'),
    ('缘：阿私陀仙人相太子', '如菩萨初生七日之中',
     '相师占之：在家转轮圣王、出家必当作佛；阿私陀仙人抱太子上下相之涕零——自悲老暮不得见佛。'),
    ('收束：无相不破，现相无咎', '以是故，知三十二相于一切',
     '无相法为破常净乐我相；现三十二相令知佛第一生净信——无相不破，说相无咎。'),
    ('问：何以三十二不多不少', '问曰：何以故说三十二相',
     '为什么偏偏是三十二相，不多不少？'),
    ('答：璎珞不重着·留八十好处', '答曰：若说多、若说少',
     '说少则不周遍、过则杂乱——如璎珞不可重着；少则留八十随形好处。'),
    ('问：何不皆名为相而别为好', '问曰：若须八十随形好',
     '八十随形好为何不皆称「相」，而别立「好」名？'),
    ('答：相粗好细·或共或不共', '答曰：相大严身',
     '相粗好细：众生见佛则见相、好难见；相余人共得、好或共或不共。'),
    ('问：既断我相，何以相庄严', '问曰：佛毕竟断众生相、吾我',
     '佛毕竟断众生相吾我相，何以还以相庄严，如取相者法？'),
    ('答：不净器盛美食喻·内外庄严', '答曰：若佛但以妙法庄严其心',
     '身无相好则可度众生生轻慢——如不净器盛美食人所不喜；佛以相好庄严其身。'),
    ('复次：师子吼·音声光明庄严', '复次，佛常于大众中作师子吼',
     '佛法甚深狂愚不信——故现广长舌梵音声身放大光，种种因缘譬喻说上妙法。'),
    ('收束：身庄严开人天乐门', '复次，佛愍念一切众生',
     '心庄严开涅槃门、身庄严开人天乐门；身庄严拔三恶道、心庄严拔三界狱。'),
]

# —— 章伍链：菩萨家·鸠摩罗伽地·不离诸佛（19 目）——
CHAIN5 = [
    ('菩萨家：发大悲心如生王家', '“菩萨家”者，若于众生中发',
     '于众生中发甚深大悲心是为生菩萨家——如生王家无敢轻者、不畏恶道贱处。'),
    ('初发心作愿·持心经无生忍·恒河沙劫', '复次，菩萨初发意，一心作愿',
     '初发意作愿不随恶心；知实相得无生忍常住菩萨道；恒河沙劫供养诸佛受记作佛，心不懈怠不没不厌。'),
    ('十复次：邪定生悲·念佛色·梦不妄语', '复次，菩萨于诸邪定五逆众生',
     '于邪定五逆断善根人生慈悲；见色皆是佛色；见生死苦不着但作愿「我及众生何时当度」。'),
    ('十复次续：口常实言·一切法悉为佛法', '复次，菩萨常断淫欲',
     '常断淫欲乃至不生念想；众生眼见即得慈三昧；一切法悉为佛法——无量因缘名生菩萨家。'),
    ('问：发心已生家，云何更欲生', '问曰：从发心已来，已生菩萨',
     '从发心以来已生菩萨家，今云何复说欲生菩萨家？'),
    ('答：退转家·名字家·杂家', '答曰：有二种菩萨家',
     '退转家与不退转家、名字家与实家、净家与杂家、信坚固与不坚固——为得后四种故当学般若。'),
    ('鸠摩罗伽地：童真·法王子', '“欲得鸠摩罗伽地”者',
     '从初发心断淫欲常行菩萨道；或世世童男出家；佛为法王、菩萨入法正位悉名王子——如文殊住鸠摩罗伽地。'),
    ('复次：童子四岁至二十', '复次，又如童子过四岁以上',
     '如世童子四岁以上未满二十名鸠摩罗伽；得无生忍乃至十住地离诸恶事名鸠摩罗伽地。'),
    ('问：当化众生，何故常欲值佛', '问曰：菩萨当化众生',
     '菩萨使命是教化众生，为什么反而常欲不离诸佛？'),
    ('答：坏船济人·少汤投冰', '答曰：有菩萨未入菩萨位',
     '未入位未受记别，远离诸佛便坏善根没在烦恼——如乘坏船欲度人反自没、少汤投大冰池反更成冰。'),
    ('问：何以不说不离声闻', '问曰：若尔者，何以不说不离',
     '声闻辟支佛亦能利益菩萨，何不说不离二乘？'),
    ('答：象没泥非象不能出', '答曰：菩萨大心，声闻、辟支',
     '二乘无一切智不能教导菩萨；如象没泥非象不能出——唯佛能救同大道故。'),
    ('六喻：婴儿不离母', '譬如婴儿不应离母',
     '婴儿不离母、行道不离粮、热不离凉、寒不离火、渡水不离船、病不离良医——菩萨不离佛过于上事。'),
    ('问：有为诳不真，云何如愿', '问曰：有为之法，欺诳不真',
     '有为法欺诳不可信，云何得如愿生生不离诸佛？'),
    ('答：生忍法忍二行和合', '答曰：福德、智慧具足故',
     '行生忍灭无量劫罪得无量福德、行法忍破无明得无量智慧——二行和合何愿不得。'),
    ('念佛受身·般舟三昧见佛', '以是故，菩萨世世常不离诸佛',
     '常爱乐念佛随心所重而受身；如《般舟三昧》所说入是三昧即见阿弥陀佛。'),
    ('问：何者是念佛三昧', '问曰：何者是念佛三昧得生',
     '究竟怎样修念佛三昧，才能生到佛国？'),
    ('答：念佛相好·净水镜喻', '答曰：念佛者，念佛三十二相',
     '念佛金色身光明遍满十方，都无余色想；如不净观但见骨人、如净水镜以明净故见像——以摄心故心清净。'),
    ('金翅鸟二翅喻：三昧智慧具足', '得如是三昧、智慧已',
     '从三昧起知「诸佛无所从来，我亦无所去」；三界所有皆心所作、心即是佛——三昧智慧二行力故如金翅鸟二翅自在所至。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：贰「少施之辩」二回合、壹「随喜之辩」一回合（答中再起问）
ROUND_GROUPS = [
    ('少施之辩', [
        ('问曰：前已说六波罗蜜', '六度已说，何以复说？',
         '答：彼总相说因缘，此别相说果报——少因如何感大果。'),
        ('问曰：不尔！彼中说六', '少施与六度义似不同？',
         '答：六度义在心不在事多少——菩萨行若多若少皆是波罗蜜。'),
    ], '问曰：菩萨何以故少施'),
    ('随喜之辩', [
        ('问曰：知他心智法，有漏知', '未成佛，云何知无漏心？',
         '答中再起问：有漏他心智只知有漏心——答：摩诃衍中无生忍菩萨世世不失六通，有漏他心智能知无漏心。'),
    ], '◎大智度论初品中回向'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：知他心智法，有漏知',       # 毘昙师难：有漏知有漏心，未成佛云何知无漏
    '问曰：声闻经中说：菩萨过三',     # 声闻经难：百劫种相与世世相似相违
    '问曰：三十二相，布施等果报',     # 以空难相：般若无所有云何得相好
    '问曰：是十力、四无所畏功德',     # 再难：功德有别相，云何法身无相
    '问曰：佛毕竟断众生相、吾我',     # 再难：既断我相何以相庄严如取相者法
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('复次，菩萨闻佛法中本生因缘', '得阿罗汉道'),   # 薄拘罗·二十亿耳·须蔓耳三本生
    ('如菩萨初生七日之中', '非转轮王也'),           # 阿私陀仙人相太子
]
CUES = ()

PREF_LEADS = {}

QCARD_ANCHORS = [
    '问曰：上六事中，三昧即是',     # 壹章开篇之问
    '问曰：菩萨以随喜心胜于声闻',   # 壹章转折之问
    '问曰：何等是“方便回向”',       # 贰章眼目之问
    '问曰：何者是念佛三昧得生',     # 伍章收束之问
]

# ---------------- 3. 定位（与模板一致，另加 find_from 处理重复标记） ----------------
def find(blocks, anchor):
    for i, b in enumerate(blocks):
        o = b['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit('锚点未找到: ' + anchor)

def find_from(blocks, anchor, start):
    """重复标记（【经】/【论】等）「自某块起向后」查找"""
    for i in range(start, len(blocks)):
        if blocks[i]['orig'].strip() == anchor:
            return i
    raise SystemExit('锚点未找到(自后查找): ' + anchor)

def find_sub(blocks, anchor):
    for i, b in enumerate(blocks):
        if anchor in b['orig']:
            return i
    raise SystemExit('止点未找到: ' + anchor)

# ---------------- 4. 渲染（与模板一致；qcard 补链号轨；◎【经】同块特判） ----------------
def mark_inline(t):
    t = re.sub(r'^(复次，|又如|更有人言，?)', r'<span class="fu">\1</span>', t, count=1)
    def _mk(m):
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
    kind = ' nan' if is_nan else ''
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
    inner = termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 30, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 41 条

    # ---- 卷内定位 ----
    i_title   = find(blocks, '大智度论初品中布施随喜心')      # 卷首标题
    i_jing0   = find(blocks, '◎【经】')                       # 卷首经文（与◎同块）
    i_tract45 = find(blocks, '◎大智度论初品中回向')           # 回向释论第四十五小节标题
    J = []
    st = 0
    for _ in range(4):                                        # 四段独立【经】
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_volend = find(blocks, '大智度论卷第二十九')

    chain_map, n = {}, 0
    for lab, anc, lead in ALL_CHAINS:
        n += 1
        chain_map[find(blocks, anc)] = (n, lab, lead)
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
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

    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    caption_set = {i_title, i_tract45}

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'      # 偈颂仍按偈声部
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or chain_map
        lr = [r for r in round_spans if s <= r[0] <= e]
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False
        open_stack = []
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
            if o.startswith('◎【经】'):
                # 本卷卷首「◎」与【经】标记同块：出分隔条＋经文卡
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                H.append(lemma_card_html({'orig': o[len('◎【经】'):].strip(), 'trans': b['trans']}))
                continue
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True; continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False; continue
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_next = False; continue
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                tr = (f'<p class="trans">{html.escape(b["trans"])}</p>'
                      if b['trans'] else '')
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}{tr}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第二十九 终 ——</div>')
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

    # —— 壹 随喜余义 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>随喜余义 · 云何随喜不可见功德</h2>
    <span class="meta">十一目 + 一回合 · 约{chars(i_jing0, i_tract45)}千字</span></div>
    <p class="lead">接卷二十八「六事」末三事（禅定解脱三昧）。【论】辨二种三昧（慧解脱分／共解脱分）、<b>禅慧二翼</b>；眼目在末：<b>禅定不可见闻，云何随喜？</b>——以知他心智随喜；未成佛云何知无漏心之难收于定论：<b>得无生忍者世世不失六通，有漏他心智能知无漏心</b>。</p>''')
    emit_range(i_title, i_tract45 - 1)
    H.append('</section>')

    # —— 贰 回向·少施得大福 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>回向 · 少施得大福（第四十五）</h2>
    <span class="meta">二十五目 + 二回合 · 约{chars(i_tract45, J[1])}千字</span></div>
    <p class="lead">新起小节释「回向」。<b>六度在心不在事多少</b>；败坏菩萨与成就菩萨；本生三例少施大报（薄拘罗·二十亿耳·须蔓耳）。眼目在<b>方便回向四义</b>：回向菩提、为度众生、大慈悲、三轮体净；末以<b>少忍大忍、少进大进、少禅大禅、少慧大慧</b>四层分别，口气入角声则远喻收束。</p>''')
    emit_range(i_tract45, J[1] - 1)
    H.append('</section>')

    # —— 叁 五波罗蜜与般若 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>五波罗蜜与般若</h2>
    <span class="meta">八目 · 约{chars(J[1], J[2])}千字</span></div>
    <p class="lead">【经】欲行五波罗蜜当学般若。【论】五度与般若<b>亦同亦异</b>（种谷芸除喻）；檀分净与不净（憍慢施·嫉妒施·贪报施·为名施·摄人施），净施三重。<b>五度无般若不得波罗蜜名字</b>——轮宝、群盲、大军、无眼、命根五喻连发。</p>''')
    emit_range(J[1], J[2] - 1)
    H.append('</section>')

    # —— 肆 三十二相 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>三十二相 · 无相与庄严</h2>
    <span class="meta">二十九目 · 约{chars(J[2], J[3])}千字</span></div>
    <p class="lead">【经】欲世世身体与佛相似。【论】破「百劫种相」之执（难陀·弥勒皆有相）；菩萨现种种身（文殊现佛身、<b>十四日月喻</b>）；逐相列业因缘；本卷义理眼目：<b>世谛故说三十二相，第一义谛故说无相</b>——福道慧道、生身法身。阿私陀仙人相太子（缘）；<b>不净器盛美食</b>喻收束。</p>''')
    emit_range(J[2], J[3] - 1)
    H.append('</section>')

    # —— 伍 菩萨家·鸠摩罗伽地·不离诸佛 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>菩萨家 · 鸠摩罗伽地 · 不离诸佛</h2>
    <span class="meta">十九目 · 约{chars(J[3], i_volend + 1)}千字</span></div>
    <p class="lead">【经】三愿合一。【论】发大悲心为生菩萨家；鸠摩罗伽地即法王子位（如文殊）；<b>新学菩萨不应离佛</b>——坏船济人、少汤投冰、象没泥、婴儿不离母六喻连发；生忍法忍二行和合；<b>念佛三昧净水镜喻</b>——三界所有皆心所作，<b>心即是佛</b>；金翅鸟二翅喻收卷。</p>''')
    emit_range(J[3], i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 随喜余义', CHAIN1),
                             ('sec-2', '贰 回向·少施大福', CHAIN2),
                             ('sec-3', '叁 五度与般若', CHAIN3),
                             ('sec-4', '肆 三十二相', CHAIN4),
                             ('sec-5', '伍 菩萨家·不离诸佛', CHAIN5)]:
        sec_links += f'<a class="ol-sec" href="#{sid}">{stitle}</a>'
        if chs:
            sec_links += chain_links(chs, off)
            off += len(chs)
    sec_links += '<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>'
    H.append(FOOT_HTML.replace('OL_SECS', sec_links))
    html_out = ''.join(H)
    open(OUT_PATH, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT_PATH}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

# ---------------- 5. 页面模板（文案 ◆ 卷二十九已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十九）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 29  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十九</b>（布施随喜·回向）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>本卷两段：前段收完卷二十八的<b>布施随喜心过上</b>（禅定解脱三昧之随喜），自「回向释论第四十五」起进入新主题——<b>回向</b>：少施何以得大福？随后<b>五度与般若</b>、<b>三十二相</b>、<b>菩萨家·鸠摩罗伽地·不离诸佛</b>三题连讲，是初品义理大厦后段的收束地带。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：一串「多少之辨」与一串身喻</h3>
    <p>「少忍大忍、少进大进、少禅大禅、少慧大慧」四层分别是本卷名目学精华；<b>五度无般若不得波罗蜜名字</b>连发轮宝·群盲·大军·无眼·命根五喻。「世谛说相、第一义说无相」与「三界所有皆心所作、心即是佛」是两个义理高点。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替四组，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章随喜余义（10 分钟）→ ② 贰章回向：直奔「方便回向四义」与四层多少之辨（25 分钟）→ ③ 叁章五喻连发（10 分钟）→ ④ 肆章抓「世谛/第一义」与阿私陀相太子（20 分钟）→ ⑤ 伍章直奔「不应离佛」六喻与「心即是佛」（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">方便回向，化少为多</div><div class="sub">回向菩提·为度众生·大慈悲·三轮体净</div><div class="tap">点击展开</div></div>
    <div class="back">虽少布施皆回向阿耨多罗三藐三菩提：菩提无量故福德无量，众生无量故福德无量，大慈悲无量故福德无量；受者与者财物不可得故三分清净——薄拘罗一果报九十一劫是有量，般若回向则无量无边。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">五度如盲，般若为导</div><div class="sub">无般若不得波罗蜜名字</div><div class="tap">点击展开</div></div>
    <div class="back">五度种谷、般若芸除；以般若心行施，檀方名波罗蜜。如轮王无轮宝不名转轮圣王、群盲无导不能有所至、大军无健将、人身无眼不能至、无命根余根灭——得般若故余波罗蜜增益具足。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">世谛说相，心即是佛</div><div class="sub">本卷两个义理高点</div><div class="tap">点击展开</div></div>
    <div class="back">世谛故说三十二相（福道·生身），第一义谛故说无相（慧道·法身）——现相而不破无相法。念佛三昧如净水镜，以明净故见像；从三昧起知「诸佛无所从来，我亦无所去」——三界所有皆心所作，心即是佛。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="败坏菩萨：本发菩提心不遇善缘、五盖覆心行杂行，转身受大富贵（国王鬼神王龙王），劫夺取财作福；成就菩萨：不失菩提心慈愍众生——在家多应财施、出家多应法施，随所有物而施，戒功德胜布施。"><b>问一</b>何谓「败坏菩萨」与「成就菩萨」？佛何以不赞多财布施？</div>
  <div class="qz" data-a="少忍：身口不动而心不能制；大忍：身心俱忍如枯木、不分别骂者忍者忍法；众生忍少、法忍大。少进：身口进；大进：意进（意业大力）——三业寂灭不动是大精进。少禅：不离欲、有漏、未得无生忍；大禅：金刚三昧、观一切法常定无散乱。"><b>问二</b>「少忍大忍」「少进大进」「少禅大禅」如何分别？</div>
  <div class="qz" data-a="未入位未受记别，远离诸佛便坏善根没在烦恼——如乘坏船欲度人反自没、少汤投大冰池反更成冰、象没泥非象不能出。声闻辟支佛无一切智不能教导菩萨，唯佛一切种智故——所以新学菩萨不应远离诸佛。"><b>问三</b>菩萨使命是度众生，为何反而「常欲不离诸佛」？何不说不离声闻辟支佛？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十</b>　释「善根供养」诸义——随喜回向之后，功德如何供养一切佛；初品义理大厦在此前后转向般若正说。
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
<div class="credits">生成自 split/29.md 双语对勘版与 split/29.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十九（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d29-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d29-trans')}catch(e){}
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
<title>大智度论 · 卷二十九 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十九：纸面排印风 ============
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
/* 经→论交替（本卷【经】/【论】四组，卷首经文与◎同块） */
.divider{display:flex;align-items:center;gap:12px;margin:26px 0 12px;font-size:.76rem;letter-spacing:.28em}
.divider::before,.divider::after{content:"";flex:1;height:1px;background:var(--line)}
.divider span{padding:1px 10px 1px 14px;border-radius:999px;border:1px solid}
.divider.d-jing span{color:var(--bronze);border-color:var(--bronze)}
.divider.d-lun span{color:var(--cinnabar);border-color:var(--cinnabar)}
.v-jing .who{background:var(--bronze);color:#fdfaf2}
.v-jing{background:#f6f1df;border-left:2px solid var(--bronze);padding-left:13px}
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
.qcard.nan{border-top-style:dashed}
.qcard.nan .qk{letter-spacing:.12em}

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
  <h1>大智度论<span class="vol">卷第二十九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">随喜余义 — 回向·少施大福 — 五度与般若 — 三十二相 — 菩萨家·不离诸佛</div>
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
