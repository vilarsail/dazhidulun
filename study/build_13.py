#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十三 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_13.py split/13.md split/13.notes.md study/13.html

数据：
    split/13.md        原文＋白话逐段对照
    split/13.notes.md  ① 术语　释义……（43 条）
输出：
    study/13.html      单文件自包含教学页（一卷一页）

卷十三结构（通读 split/13.md 后手工标注）：
    章壹  尸罗义第二十一——尸罗性善、八种戒相、下中上三品持戒、
          戒为一切善法住处（大地喻）、破戒之过、持戒之利、德瓶喻、破戒人罪二十余喻
    章贰  戒相义第二十二（一）——恶止不更作；杀生五缘；戒体之辩五回合
          （或善或无记→阿毗昙异说→界系→有报有漏）；不杀之利；舍身护戒；屠家儿本生
    章叁  不与取——盗之定义、财物二种、夺外命、偷劫俱不善（毒喻）、不与取十罪
    章肆  邪淫戒——人守·法守、自妻何以亦邪、换位思惟、邪淫十罪
    章伍  妄语戒——覆隐实出异语、覆瓶喻；俱伽离谤圣堕大莲华地狱（梵天偈·地狱寿量·
          佛偈）；罗睺罗覆盆喻；妄语十罪
    章陆  不饮酒戒——三种酒、美饮杂毒、酒三十五失、死毒偈
    章柒  五戒律仪·五种优婆塞——白衣唯五戒、五种受、五戒偈
    章捌  赞天福之疑·受戒法——蜜涂苦药；一日戒（八戒）受法；五戒受法
    章玖  六斋日——恶鬼逐人、四天王经、释提桓因不应说偈、天地本起经（六斋日之辩二回合）
    章拾  居家持戒四品——下中上上上；戒为诸善法根本
    章拾壹 赞尸罗波罗蜜义第二十三——八正道初门、出家戒四种、出家之利
          （优钵罗华比丘尼本生·醉婆罗门）、沙弥受戒法、式叉摩那、具足戒

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅两处卷级适配：
    ① voice_of 中「故事区间内的多行偈颂」仍按偈声部渲染（梵天偈、佛偈等）；
    ② 术语断言按本卷实际 43 条（模板默认 ≥40）。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    HERE_DIR = os.path.dirname(os.path.abspath(__file__))
    BASE = os.path.dirname(HERE_DIR)
    SRC = os.path.join(BASE, 'split', '13.md')
    NOTES = os.path.join(BASE, 'split', '13.notes.md')
    OUT = os.path.join(BASE, 'study', '13.html')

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

# ---------------- 2. 语义标注层 ◆ 卷十三（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：尸罗义第二十一（8 目）——
CHAIN1 = [
    ('尸罗：性善，好行善道', '尸罗(秦言性善)',
     '尸罗秦言性善——好行善道、不自放逸；受戒行善、不受戒行善，皆名尸罗。'),
    ('八种戒相：身口律仪加净命', '尸罗者，略说身、口律仪',
     '不恼害、不劫盗、不邪淫、不妄语、不两舌、不恶口、不绮语、不饮酒，及净命——是名戒相；不护放舍是破戒，堕三恶道。'),
    ('下中上三品持戒', '若下持戒生人中',
     '下戒生人中、中戒生六欲天、上戒加四禅四空定生色无色界；上清净三品——罗汉、辟支佛、佛道；慈愍众生、知戒实相、心不猗着，是得无上佛道戒。'),
    ('戒为一切善法住处', '若人求大善利',
     '大地喻：万物依地而住；无戒欲得好果，如无足欲行、无翅欲飞、无船欲渡；弃戒苦行与禽兽无异——外道服水服气、祠祀苦行，以无此戒空无所得。'),
    ('破戒之过：清凉池毒蛇', '复次，破戒之人，譬如清凉池',
     '清凉池有毒蛇不中澡浴、好华果树多逆刺——贵而无智、智而憍慢、持戒毁戒，今世后世一切衰。'),
    ('持戒之利：贫贱胜富贵', '人虽贫贱而能持戒',
     '华香木香不能远闻，持戒之香周遍十方；大恶病中戒为良药、大恐怖中戒为守护、死闇冥中戒为明灯、恶道中戒为桥梁、死海中戒为大船。'),
    ('德瓶喻：憍泆立瓶上舞', '譬如有人常供养天',
     '贫人十二年供天得德瓶，所须皆出；客令出瓶见示，憍泆立瓶上舞，瓶即破坏、众物一时灭——破戒失功德亦如是。'),
    ('破戒人罪二十余喻', '复次，持戒之人，观破戒人罪',
     '家如冢、如枯树、如霜莲花、如罗刹、如枯井、如恶马在善马群、如伪珠在真珠中、如伊兰在栴檀林——着法衣是热铜铁鍱缠身，行者应当一心持戒。'),
]

# —— 章贰链：戒相义·不杀生戒（8 目）——
CHAIN2 = [
    ('戒相：恶止不更作', '答曰：恶止不更作',
     '恶止不更作——若心生、若口言、若从他受，息身口恶，是为戒相。'),
    ('杀生五缘', '云何名为“恶”',
     '实是众生、知是众生、发心欲杀、命根断、身业有作色——非自杀、非误杀、非狂痴、非但口教、非但心生；不作是罪，名为戒。'),
    ('答：得无所畏，安乐无怖', '答曰：得无所畏',
     '我无害于彼、彼亦无害我——好杀之人虽位极人王亦不自安，持戒人单行独游无所畏难。'),
    ('众生乐依附·临终安乐', '复次，好杀之人',
     '有命之属皆不喜见好杀者；持戒人命终心安无疑无悔，生天在人常得长寿，是为得道因缘。'),
    ('贾客喻：人命第一', '复次，杀为罪中之重',
     '贾客失宝而庆「几失大宝」——一切宝中人命第一；故十不善道、五戒中杀罪皆最在初。'),
    ('五大施：不杀为最大施', '复次，若有人受戒',
     '于无量众生中以所爱重物（命）施与，功德无量——不杀、不盗、不邪淫、不妄语、不饮酒，是为五大施。'),
    ('杀生十罪（难提迦）', '复次，三世十方中尊',
     '佛语难提迦优婆塞杀生十罪：心常怀毒、众生憎恶、睡时心怖、狂怖恶死、种短命业、堕泥梨中……'),
    ('学大人法，自惜昆虫命', '复次，行者心念',
     '一切有命乃至昆虫皆自惜身；佛十力具足、常行慈愍、持不杀戒自致得佛——欲学大人行，亦当不杀。'),
]

# —— 章叁链：不与取（盗戒）（7 目）——
CHAIN3 = [
    # （锚点仅 3 字：第 4 字即术语角标⑰，须截在其前）
    ('不与取：盗之定义', '不与取',
     '知他物、生盗心、取物去离本处、物属我——是名盗；不作是名不盗，方便计挍乃至手捉未离地皆助盗法。'),
    ('属他之物，盗心取得罪', '财物有二种',
     '财物有属他不属他；属他物有聚落中、空地二处——空地之物亦当捡挍知属，不应取。'),
    ('不盗之利：不夺外命', '答曰：人命有二种',
     '命有内外：夺财物是夺外命——「一切诸众生，衣食以自活；若夺若劫取，是名劫夺命」。'),
    ('有智之人不应劫夺', '以是事故，有智之人',
     '劫夺得物自供养，会亦当死，死入地狱独自受罪；已得此观应当不盗。'),
    ('盗为最重：无力胜人', '复次，是不与取有二种',
     '偷劫共名不与取，盗为最重——无力胜人、畏死盗取，是最不净；偷盗人于一切有物人中贼，诸国无不治罪。'),
    ('赞健之难：美食杂毒', '答曰：不与而盗',
     '劫盗之中虽有差降俱为不善——如美食杂毒、恶食杂毒，美恶虽殊杂毒不异；明闇蹈火，昼夜虽异烧足一也。'),
    ('不与取十罪', '如佛说：“不与取有十罪',
     '物主常瞋、重疑、朋党恶人、得罪于官、财物没入、死入地狱……财为五家共有：王、贼、火、水、不爱子用。'),
]

# —— 章肆链：邪淫戒（4 目）——
CHAIN4 = [
    ('邪淫：人守·法守', '邪淫者，若女人为父母',
     '为父母夫主王法守护者犯之是邪淫；出家女人、受一日戒者是法守——以力以财以诳诱、有娠乳儿非道皆名邪淫。'),
    ('自妻何以为邪', '答曰：既听受一日戒',
     '既受一日戒堕于法中，本虽是妇今不自在；有娠伤娠、乳儿乳竭、非道强非理——是事不作名不邪淫。'),
    ('换位思惟，恕己自制', '复次，淫妷之人',
     '我妇他妻同为女人，何为横生惑心；「若彼侵我妻我则忿恚，我若侵彼彼亦何异」——恕己自制故应不作。'),
    ('邪淫十罪', '如佛所说邪淫有十罪',
     '夫主欲危害、夫妇斗诤、财产日耗、死入地狱；若出为人——为女多人共夫，为男妇不贞洁。'),
]

# —— 章伍链：妄语戒（4 目）——
CHAIN5 = [
    ('妄语：覆隐实，出异语', '妄语者，不净心',
     '不净心欲诳他、覆隐实、出异语，生口业，是名妄语。'),
    ('罪从言声相解生', '妄语之罪，从言声相解生',
     '若不相解虽不实语无妄语罪；知言不知、见言不见、闻言不闻——是名妄语。'),
    ('覆瓶喻：虚实颠倒', '答曰：妄语之人',
     '先自诳身然后诳人，虚实颠倒不受善法——如覆瓶水不得入，闭塞天道涅槃之门。'),
    ('实语之利：稠林曳木', '复次，观知实语',
     '实语之利自从己出甚为易得；实语人心端直——如稠林曳木，直者易出。'),
]

# —— 章陆链：不饮酒戒（3 目）——
CHAIN6 = [
    ('酒有三种：谷果药草', '不饮酒者，酒有三种',
     '谷酒、果酒、药草酒；若干若湿若清若浊，能令人心动放逸是名为酒——一切不应饮。'),
    ('美饮杂毒：益少损多', '答曰：益身甚少',
     '益身甚少所损甚多——如美饮杂毒，是何等毒？'),
    ('酒三十五失', '如佛语难提迦优婆塞㉕',
     '财物虚竭、众病之门、斗诤之本、覆没智慧、不敬三宝……身坏命终堕恶道，若得为人常当狂騃。'),
]

# —— 章柒链：五戒律仪·五种优婆塞（3 目）——
CHAIN7 = [
    ('白衣唯五戒：妄语最重', '答曰：白衣居家',
     '白衣居家受世间乐兼修福德，不能尽行戒法故佛令持五戒；四种口业中妄语最重、故作事重，但说妄语已摄三事。'),
    ('五种优婆塞', '是五戒有五种受',
     '一分行、少分行、多分行、满行、断淫——受一戒至尽持五戒，断淫者师前自誓不复行淫。'),
    ('五戒偈：戒福恒随身', '是名五戒。如佛偈说',
     '不杀不盗不邪淫、实语不饮酒，正命净心——戒福恒随身、常与天人俱；长偈历数天树天衣天厨之乐，皆由施与戒。'),
]

# —— 章捌链：赞天福之疑·受戒法（5 目）——
CHAIN8 = [
    ('三事必得报果', '答曰：佛言三事必得报果',
     '布施得大富、持戒生好处、修定得解脱——三事必得报果不虚；单行尸罗生好处，与定慧慈悲和合得三乘道。'),
    ('蜜涂苦药：先赞戒福', '譬如小儿，蜜涂苦药',
     '先赞戒福令人能持戒，立大誓愿得至佛道——是名尸罗生尸罗波罗蜜；闻天上乐能受行尸罗，闻无常厌患心生，更闻佛功德依戒得至佛道。'),
    ('一日戒：六斋日持', '答曰：有一日戒',
     '居家更有余法——一日戒（八关斋），六斋日持功德无量。'),
    ('受一日戒法：三归八戒', '答曰：受一日戒法',
     '长跪三归、忏悔身口意业，随学诸佛尽寿八戒——不杀盗淫妄酒、不高床、不着香薰、不歌舞观听、不过中食，是名布萨（共住）。'),
    ('受五戒法：尽寿三归', '答曰：受五戒法',
     '三归竟自称优婆塞，戒师宣五戒——「是事若能，当言诺」；尽寿受持，供养三宝勤修福业，以求佛道。'),
]

# —— 章玖链：六斋日（5 目）——
CHAIN9 = [
    ('劫初斋法：恶鬼逐人', '答曰：是日恶鬼逐人',
     '六斋日恶鬼逐人欲夺人命，劫初圣人教人持斋修善避凶衰——时斋法不受八戒，直以一日不食为斋。'),
    ('四天王经：帝释喜惧', '后佛出世，教语之言',
     '月六斋日使者太子及四天王下察众生——善少则诸天不悦「阿修罗种多」，善多则「增益天众减损阿修罗」。'),
    ('释提桓因不应说偈', '佛告诸比丘：“释提桓因',
     '帝释三衰三毒未除，云何妄言持一日戒功德如我？——若受持此戒必应如佛，是则实说。'),
    ('天地本起经：割肉血祭', '答曰：《天地本起经》说',
     '劫初梵天王子诸鬼神父，于此六日割肉出血着火中——火中出八大黑鬼，一切鬼神皆从此八鬼生，故此六日辄有势力。'),
    ('摩醯首罗日分：六日有势', '摩醯首罗一月有四日分',
     '摩醯首罗一月四日分、余神二日分、十五三十属一切神——数其日为斋故六日有势；佛法中日无好恶，随世恶日因缘教持斋。'),
]

# —— 章拾链：居家持戒四品（3 目）——
CHAIN10 = [
    ('居家持戒四品', '是二种戒，名居家优婆塞法',
     '居家持戒凡有四种：下、中、上、上上。'),
    ('下中上三品', '下人持戒，为今世乐故',
     '下人为今世乐怖畏名闻家法避役；中人为后世福乐克己自勉——如商人远出深入得利必多；上人为涅槃故知诸法无常。'),
    ('戒为诸善法根本', '复次，持戒之人，其心不悔',
     '不悔故得喜乐、得一心、得实智、得厌心、得离欲、得解脱、得涅槃——持戒为八正道初门，入道必至涅槃。'),
]

# —— 章拾壹链：赞尸罗波罗蜜义第二十三（6 目）——
CHAIN11 = [
    ('八正道初门：以地为先', '答曰：以数言之',
     '以数言之大者为始，正见最大在初；行道以见为先，诸法次第戒在前——如作屋栋梁虽大以地为先。'),
    ('上上人持戒', '上上人持戒，怜愍众生',
     '怜愍众生为佛道故、知诸法求实相故、不畏恶道不求乐故——是四总名优婆塞戒。'),
    ('出家戒四种', '出家戒亦有四种',
     '沙弥沙弥尼戒、式叉摩那戒、比丘尼戒、比丘僧戒。'),
    ('出家修道为易：空野一心', '答曰：虽俱得度',
     '居家生业种种事务，不取不舍乃应行法是名为难；出家绝诸纷乱一向专心——如出空野无人之处一其心。'),
    ('出家第一难修·魔王惊愁', '复次，佛法中，出家法第一难修',
     '阎浮呿提三问：出家难、出家乐法难、修诸善法难；人出家时魔王惊愁「必得涅槃堕僧宝数中」。'),
    ('沙弥受戒法：二师捉足', '是出家律仪有四种',
     '求二师——和上如父阿阇梨如母；着袈裟剃须发两手捉和上两足，阿阇梨教十戒；式叉摩那受六法二岁（避怀妊讥嫌）；二部僧中受具足，第三羯磨讫得无量律仪。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)+len(CHAIN8)+len(CHAIN9)+len(CHAIN10)+len(CHAIN11)

# 嵌套辩诤回合：两组
ROUND_GROUPS = [
    ('戒体之辩', [
        ('有人言：“是不杀生戒', '或善或无记？',
         '一说：不杀生戒或善或无记——引出戒体性质之争。'),
        ('问曰：如阿毗昙', '有部：一切戒皆善',
         '难：阿毗昙说一切戒律仪皆善，何以言无记？答：迦栴延子言一切善，余阿毗昙言或善或无记——若常善应常不堕恶道，无记则无果报。'),
        ('问曰：不以戒无记故堕地狱', '堕狱为恶心，非无记？',
         '答：不杀得无量善法，作无作福常日夜生；少罪有限有量——何随有量不随无量？故知不杀戒中或有无记。'),
        ('问曰：是不杀戒何界系', '欲界系？色界系？无漏？',
         '答：迦栴延子言一切受戒律仪皆欲界系；实言三种——或欲界系、或色界系、或无漏；色界不杀、无漏不杀，远遮故是真不杀戒。'),
        ('问曰：八直道中戒', '有报有漏，何以独说？',
         '答：此中但说受戒律仪法，不说无漏戒律仪；余阿毗昙言不杀法不逐心行、或有报或无报、或有漏或无漏——是为异法余者皆同。'),
    ], '问曰：人能以力胜人'),
    ('六斋日之辩', [
        ('问曰：何以故诸恶鬼神辈', '恶鬼何以择日害人？',
         '答：《天地本起经》劫初梵天王子于此六日割肉出血着火中——故诸恶鬼神于此六日辄有势力。'),
        ('问曰：诸鬼神父', '割肉祭火，所求者何？',
         '答：求子！天王责其破善法，令生恶子啖肉饮血——火中出八大黑鬼；佛法中日无好恶，随世恶日因缘教持斋受八戒。'),
    ], '问曰：五戒、一日戒，何者为胜'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：如阿毗昙',               # 有部难：皆善何以言无记
    '问曰：不以戒无记故堕地狱',     # 堕狱为恶心非无记
    '问曰：八直道中戒',             # 有报有漏何以独说
    '问曰：不侵我者',               # 侵害逼迫，杀心可息？
    '问曰：劫夺之人',               # 劫夺有人赞美其健
    '问曰：人守人瞋',               # 自有妻何以为邪
    '问曰：若夫主不知',             # 夫主不知他有何罪
    '问曰：若八种律仪及净命',       # 五戒何以阙三律仪净命
    '问曰：今说尸罗波罗蜜',         # 何以赞天福
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('譬如有人常供养天', '亦如彼人破瓶失物'),             # 德瓶喻
    ('如一须陀洹人，生屠杀家', '是为不惜寿命，全护净戒'), # 屠家儿舍身护戒
    ('如提婆达多弟子俱伽离', '受罪如是'),                 # 俱伽离谤圣·大莲华地狱（含梵天偈·佛偈）
    ('复次，如佛子罗睺罗', '道法不入，亦复如是'),         # 罗睺罗覆盆喻
    ('如《优钵罗华比丘尼', '可得道果'),                   # 优钵罗华比丘尼本生
    ('复次，如佛在祇洹', '后当出家得道'),                 # 醉婆罗门出家
]
CUES = ()

# 卷十三无序言，无序内插注
PREF_LEADS = {}

# 手工问卡（节开篇之问；回合内「问曰」起头的回合首块自动成卡）
QCARD_ANCHORS = ['问曰：不盗有何等利', '问曰：妄语有何等罪', '问曰：若妄语有如是罪',
                 '问曰：酒能破冷益身', '问曰：如八正道，正语']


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
        rail = (f'<span class="rail" title="因缘 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has_trans}"{chain_attr}>'
            f'{rail}<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard_html(b):
    """小问卡：与大问卡同族样式的细粒度问题卡"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

    i_author   = find(blocks, '长安释僧睿')
    i_preface  = find(blocks, '夫万有本于生生')
    i_verse    = find(blocks, '智度大道佛从来')
    i_q1       = find(blocks, '问曰：佛以何因缘')
    i_coda     = find(blocks, CHAIN_CODA)
    i_lemma    = find(blocks, '摩诃般若波罗蜜初品如是我闻一时释论第二')
    i_jing_mk  = find(blocks, '【经】')
    i_jing_tx  = find(blocks, '如是我闻：一时')
    i_rushi    = find(blocks, '问曰：诸佛经何以故初称')
    i_wo       = find(blocks, '“我”者，今当说')
    i_wen      = find(blocks, '“闻”者，今当说')
    i_yi       = find(blocks, '“一”者，今当说')
    i_shi      = find(blocks, '“时”者，今当说')
    i_end5     = find(blocks, '“如是”、“我”')

    chain_idx  = [find(blocks, a) for _, a, _ in CHAIN]
    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, k + 1))
    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    # 小问卡：非回合的节开篇之问 + 每个以「问曰」起头的回合首块
    qcard_set = {find(blocks, '问曰：诸佛经何以故初称')}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    def voice_of(i, b):
        o = b['orig']
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, chain_map=None):
        chain_map = chain_map or {}
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 上一块是否为【经】标记（其后的短经文渲染为经文卡）
        open_stack = []  # 已开启回合的 lr 索引（关闭检查必须针对已开回合本身，
        # 而非队头下一个回合——否则已开回合永不关闭，后续回合嵌套其中）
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
            if o.startswith('【经】'):
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True
                continue
            if o.startswith('【论】'):
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False
                continue
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    H.append(seg_html(b, 'jing'))
                jing_next = False
                continue
            for pa, lead in PREF_LEADS.items():
                if o.startswith(pa):
                    H.append(f'<div class="leadnote">{lead}</div>')
                    break
            if i == i_author or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_lemma or o.strip() == '大智度论卷第一':
                H.append('<div class="caption">—— 卷第一 终 ——</div>' if '终' in o
                         else f'<div class="caption">{o}</div>')
                continue
            if i == i_jing_tx:
                continue
            if i in qcard_set and b['orig'].startswith('问曰：'):
                H.append(qcard_html(b))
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

    # —— 僧睿序 ——
    H.append('''<section class="chapter" id="sec-0">
    <div class="ch-head"><span class="num">壹</span><h2>僧睿序 · 这部论的使用说明</h2>
    <span class="meta">约一千七百字 · 一刻钟</span></div>
    <p class="lead">这篇序是古代读者拿到的「使用说明」：这部论从何而来、为什么只有一百卷、翻译省掉了什么。义理细节读不懂没关系，抓住三个时间点——龙树造论（约三世纪）→ 罗什东来（401 年）→ 逍遥园译场。</p>''')
    emit_range(i_preface, i_preface + 8)
    H.append('</section>')

    # —— 归敬偈 ——
    H.append('''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">贰</span><h2>归敬偈 · 开讲前的顶礼</h2></div>
    <p class="lead">印度论典的标准开场：龙树先以一偈顶礼佛、法、僧三宝，点名般若经的两位主角——舍利弗与须菩提，然后宣誓开讲。</p>''')
    for j in range(i_verse - 2, i_verse):
        if blocks[j]['orig'].startswith('龙树') or blocks[j]['orig'].startswith('后秦'):
            H.append(f'<div class="caption">{termify(html.escape(blocks[j]["orig"]), TERMS)}</div>')
    emit_range(i_verse, i_verse)
    H.append('</section>')

    # —— 大问一 ——
    n_chars = sum(len(blocks[k]['orig']) for k in range(chain_idx[0], chain_idx[-1] + 1))
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">叁</span><h2>全书第一大问</h2>
    <span class="meta">二十二重因缘 · 约{n_chars // 1000}千字</span></div>
    <p class="lead">龙树自问全书第一个问题：佛为什么要讲《摩诃般若波罗蜜经》？答案不是一条，而是二十二重「复次」——每一重都是一把进入般若的门。读到后面忘了前面时，看左侧进度轨或侧栏。</p>
    <div class="bigq"><span class="bq-tag">问</span><p>佛以何因缘故，说《摩诃般若波罗蜜经》？诸佛法不以无事及小因缘而自发言，譬如须弥山王，不以无事及小因缘而动。今有何等大因缘故，佛说《摩诃般若波罗蜜经》？</p>
    <p class="trans">问：佛是因为什么因缘，演说《摩诃般若波罗蜜经》？诸佛之法，不会因为无事或微小的因缘而亲自发言；就像须弥山王不会因为无事或微小的因缘而动。……</p></div>''')
    emit_range(chain_idx[0], chain_idx[0], chain_map)
    H.append('<div class="chain-note">以下二十一个「复次」，即二十二重因缘的展开</div>')
    emit_range(chain_idx[1], i_coda, chain_map)
    H.append('</section>')

    # —— 五字释 ——
    H.append('''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">肆</span><h2>释「如是我闻一时」· 逐字五门</h2></div>
    <p class="lead">经文正文到此只有五个字：「如是我闻一时」。龙树用近一整卷逐字拆解，每个字都牵出至少一场辩论——这是释论的看家本领：不放过经首任何一个字。</p>''')
    emit_range(i_lemma, i_jing_mk - 1)
    H.append('<div class="lemma-card"><span class="lk">经文</span>'
             '<p class="orig">如是我闻：一时。</p>'
             '<p class="trans">如是我闻（我是这样亲耳听闻的）：有一个时候。</p></div>')

    SUBS = [
        ('sub-rushi', '如是 · 信为能入', i_rushi, i_wo - 1,
         '佛经为何以「如是」开头？答案是「信」——佛法大海，信为能入，智为能度。中间穿插梵天请法与外道摩犍提的两场偈颂对话。'),
        ('sub-wo', '我 · 随俗说我', i_wo, i_wen - 1,
         '佛法讲无我，经首却说我——佛弟子随顺世俗假名说我，如以金钱买铜钱，无人笑话。'),
        ('sub-wen', '闻 · 谁在闻', i_wen, i_yi - 1,
         '耳根无知、耳识刹那、意识不触现在声——到底谁在「闻」？答案是因缘和合，无一法能闻。'),
        ('sub-yi', '一 · 一异之辩', i_yi, i_shi - 1,
         '「一」这个数实有吗？一场围绕「一与瓶是一是异」的经典攻防：说是同一个，处处皆瓶；说是异体，瓶即非一。'),
        ('sub-shi', '时 · 迦罗与三摩耶', i_shi, i_end5,
         '梵语两个「时」：迦罗（实时）与三摩耶（假名时）。佛避「以时为因」的邪见而多说三摩耶——「时」实无，随俗假名。'),
    ]
    for sid, stitle, s, e, lead in SUBS:
        H.append(f'<div class="subsec" id="{sid}"><div class="sub-head">{stitle}</div>'
                 f'<p class="lead">{lead}</p>')
        emit_range(s, e)
        H.append('</div>')
    emit_range(i_end5, len(blocks) - 2)
    H.append('</section>')

    H.append(OUTRO_HTML)
    chain_links = ''.join(
        f'<a class="ol-ch" href="#ch-{n+1}">{n+1}　{lab}</a>'
        for n, (lab, _, _) in enumerate(CHAIN))
    H.append(FOOT_HTML.replace('OL_CHAIN', chain_links))
    html_out = ''.join(H)
    open(OUT, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) >= 43, f'注释解析异常: {len(TERMS)}'   # 卷十三注释 43 条（①—㊸；模板默认 40）

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论释初品中尸罗波罗蜜')     # ①前截断
    i_t22    = find(blocks, '大智度论释初品中戒相义')         # 第二十二之一标题
    i_bigq   = find(blocks, '问曰：已知如是种种功德果报')     # 章贰大问：云何名戒相
    i_b3     = find(blocks, '不与取')                         # 章叁起点（⑰前截断）
    i_b4     = find(blocks, '邪淫者，若女人为父母')           # 章肆起点
    i_b5     = find(blocks, '妄语者，不净心')                 # 章伍起点
    i_b6     = find(blocks, '不饮酒者，酒有三种')             # 章陆起点
    i_b7     = find(blocks, '如是四罪不作')                   # 章柒起点
    i_b8     = find(blocks, '问曰：今说尸罗波罗蜜')           # 章捌起点
    i_b9     = find(blocks, '问曰：何以故六斋日受八戒')       # 章玖起点
    i_b10    = find(blocks, '是二种戒，名居家优婆塞法')       # 章拾起点
    i_t23    = find(blocks, '大智度论释初品中赞尸罗波罗蜜义') # 第二十三标题（章拾壹）
    i_volend = find(blocks, '大智度论卷第十三')

    chain_map, n = {}, 0
    for lab, anc, lead in (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6
                           +CHAIN7+CHAIN8+CHAIN9+CHAIN10+CHAIN11):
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

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'      # 故事区间内的偈颂仍按偈声部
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
        open_stack = []   # 已开启回合的 lr 索引（关闭检查针对已开回合本身）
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
            if o.startswith('【经】'):
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True
                continue
            if o.startswith('【论】'):
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False
                continue
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_next = False
                continue
            if i in (i_title, i_t22, i_t23) or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第十三':
                H.append('<div class="caption">—— 大智度论卷第十三 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b))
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

    def bigq_html(qb):
        qtxt = qb['orig'].replace('问曰：', '', 1)
        qtr = qb['trans'] or ''
        return (f'<div class="bigq"><span class="bq-tag">问</span>'
                f'<p>{termify(html.escape(qtxt), TERMS)}</p>'
                f'<p class="trans">{html.escape(qtr)}</p></div>')

    # —— 壹 尸罗义第二十一 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>尸罗义第二十一 · 戒为善法住处</h2>
    <span class="meta">八目 · 约{chars(0, i_t22 - 1)}千字</span></div>
    <p class="lead">经云「罪、不罪不可得故，应具足尸罗波罗蜜」。论先立宗：<b>尸罗秦言性善</b>，好行善道、不自放逸；八种戒相（身口七戒加净命）。下中上三品持戒；<b>戒为一切善法住处</b>（大地喻）；破戒之过与持戒之利对举，<b>德瓶喻</b>压轴——憍泆立瓶上舞，瓶破物失；末以破戒人罪二十余喻收束。</p>''')
    emit_range(0, i_t22 - 1)
    H.append('</section>')

    # —— 贰 戒相义 · 不杀生戒 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>戒相义第二十二（一）· 不杀生戒</h2>
    <span class="meta">八目 · 五回合 · 约{chars(i_t22, i_b3 - 1)}千字</span></div>
    <p class="lead">云何名<b>戒相</b>？——<b>恶止不更作</b>。以杀生为例详辨五缘（实众生·知众生·发心·命断·身业作色）。中段「戒体之辩」五回合：戒或善或无记？阿毗昙异说如何会通？末答不杀之利——无所畏、五大施、杀生十罪；「若为侵害强夺逼迫」之难下，屠家儿<b>舍身护戒</b>本生作结。</p>''')
    emit_range(i_t22, i_bigq - 1)
    H.append(bigq_html(blocks[i_bigq]))
    emit_range(i_bigq + 1, i_b3 - 1)
    H.append('</section>')

    # —— 叁 不与取 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>不与取 · 盗戒</h2>
    <span class="meta">七目 · 约{chars(i_b3, i_b4 - 1)}千字</span></div>
    <p class="lead">盗之四缘：知他物、生盗心、离本处、属我。<b>不盗之利</b>：不夺「外命」——众生衣食以自活，夺物即夺命。<b>偷劫俱为不善</b>：美食杂毒、恶食杂毒，美恶虽殊、杂毒不异；末列不与取十罪——财为五家共有（王·贼·火·水·不爱子）。</p>''')
    emit_range(i_b3, i_b4 - 1)
    H.append('</section>')

    # —— 肆 邪淫戒 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>邪淫戒</h2>
    <span class="meta">四目 · 约{chars(i_b4, i_b5 - 1)}千字</span></div>
    <p class="lead">邪淫之判在「守护」：<b>人守</b>（父母夫主王法）与<b>法守</b>（出家、受一日戒）。自妻何以亦邪？——受一日戒堕于法中，本虽是妇今不自在。论主的破法是<b>换位思惟</b>：「若彼侵我妻我则忿恚，我若侵彼彼亦何异」；末列邪淫十罪。</p>''')
    emit_range(i_b4, i_b5 - 1)
    H.append('</section>')

    # —— 伍 妄语戒 · 俱伽离 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>妄语戒 · 俱伽离之殁</h2>
    <span class="meta">四目 · 约{chars(i_b5, i_b6 - 1)}千字</span></div>
    <p class="lead">妄语：不净心欲诳他、<b>覆隐实、出异语</b>；罪从「言声相解」生。覆瓶喻——虚实颠倒不受善法。压轴是本卷最长故事：<b>俱伽离以相术谤舍利弗目犍连</b>，梵天两番劝诫不听，举身生疮堕大莲华地狱——六十斛胡麻取之不尽的地狱寿量；下接罗睺罗<b>覆盆注水</b>喻：「妄语覆心，道法不入」。</p>''')
    emit_range(i_b5, i_b6 - 1)
    H.append('</section>')

    # —— 陆 不饮酒戒 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>不饮酒戒 · 三十五失</h2>
    <span class="meta">三目 · 约{chars(i_b6, i_b7 - 1)}千字</span></div>
    <p class="lead">谷酒、果酒、药草酒——凡能令人<b>心动放逸</b>者皆名为酒。益身甚少、所损甚多：如美饮杂毒。佛语难提迦优婆塞<b>三十五失</b>历数——从财物虚竭到「常当狂騃」；末偈「如是虽名饮，实为饮死毒」。</p>''')
    emit_range(i_b6, i_b7 - 1)
    H.append('</section>')

    # —— 柒 五戒律仪 · 五种优婆塞 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>五戒律仪 · 五种优婆塞</h2>
    <span class="meta">三目 · 约{chars(i_b7, i_b8 - 1)}千字</span></div>
    <p class="lead">四罪不作是身善律仪、妄语不作是口善律仪——名为优婆塞五戒。白衣居家何以唯五戒？——<b>妄语最重</b>、但说妄语已摄三事。五戒有五种受：一分、少分、多分、满行、断淫；末以佛偈总赞——<b>戒福恒随身，常与天人俱</b>。</p>''')
    emit_range(i_b7, i_b8 - 1)
    H.append('</section>')

    # —— 捌 赞天福之疑 · 受戒法 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>赞天福之疑 · 受戒法</h2>
    <span class="meta">五目 · 约{chars(i_b8, i_b9 - 1)}千字</span></div>
    <p class="lead">既为成佛，何以赞天福？——三事必得报果：布施得大富、持戒生好处、修定得解脱；<b>如小儿蜜涂苦药</b>，先以戒福引人持戒，后闻无常厌患心生，方求解脱。下录两篇受戒仪轨全文：<b>一日戒（八关斋）</b>与<b>五戒</b>——三归、忏悔、随学诸佛、「是事若能，当言诺」。</p>''')
    emit_range(i_b8, i_b9 - 1)
    H.append('</section>')

    # —— 玖 六斋日 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>六斋日 · 恶鬼与四天王</h2>
    <span class="meta">五目 · 二回合 · 约{chars(i_b9, i_b10 - 1)}千字</span></div>
    <p class="lead">何以六斋日受八戒？——恶鬼逐人，劫初圣人教持斋避凶；《四天王经》帝释喜惧：「增益天众，减损阿修罗」。佛却纠偏：<b>释提桓因不应说如是偈</b>——三毒未除，持戒功德应如佛不应如帝释。「六斋日之辩」二回合引《天地本起经》说恶鬼得势之由；佛法中日无好恶，随世恶日教持斋。</p>''')
    emit_range(i_b9, i_b10 - 1)
    H.append('</section>')

    # —— 拾 居家持戒四品 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>居家持戒四品</h2>
    <span class="meta">三目 · 约{chars(i_b10, i_t23 - 1)}千字</span></div>
    <p class="lead">居家持戒分四品：<b>下</b>为今世乐怖畏名闻、<b>中</b>为后世福乐（如商人远出深入）、<b>上</b>为涅槃、<b>上上</b>怜愍众生为佛道故。末立修行链条：不悔→喜乐→一心→实智→厌心→离欲→解脱→涅槃——<b>持戒为诸善法根本</b>。</p>''')
    emit_range(i_b10, i_t23 - 1)
    H.append('</section>')

    # —— 拾壹 赞尸罗波罗蜜义第二十三 · 出家之胜 ——
    H.append(f'''<section class="chapter" id="sec-11">
    <div class="ch-head"><span class="num">拾壹</span><h2>赞尸罗波罗蜜义 · 出家之胜</h2>
    <span class="meta">六目 · 约{chars(i_t23, i_volend)}千字</span></div>
    <p class="lead">「戒为八正道初门」何以与八正道次第相违？——<b>如作屋，栋梁虽大，以地为先</b>。居家四品之上是出家：虽俱得度，然有难易——空野一心，行道为易。出家第一难修（出家难、乐法难、修诸善法难）；<b>优钵罗华比丘尼</b>以本生证「出家破戒犹胜在家无戒」，醉婆罗门一念出家缘种道因。末详列四众受戒法：沙弥二师捉足、式叉摩那六法二岁、二部僧中具足戒。</p>''')
    emit_range(i_t23, i_volend - 1)
    H.append('</section>')

    emit_range(i_volend, len(blocks) - 1)

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 尸罗义·戒为善法住处', CHAIN1),
                             ('sec-2', '贰 戒相·不杀生（五回合）', CHAIN2),
                             ('sec-3', '叁 不与取', CHAIN3),
                             ('sec-4', '肆 邪淫戒', CHAIN4),
                             ('sec-5', '伍 妄语·俱伽离', CHAIN5),
                             ('sec-6', '陆 不饮酒·三十五失', CHAIN6),
                             ('sec-7', '柒 五戒律仪·五种优婆塞', CHAIN7),
                             ('sec-8', '捌 赞天福之疑·受戒法', CHAIN8),
                             ('sec-9', '玖 六斋日（二回合）', CHAIN9),
                             ('sec-10', '拾 居家持戒四品', CHAIN10),
                             ('sec-11', '拾壹 出家之胜', CHAIN11)]:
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


# ---------------- 5. 页面模板（文案 ◆ 卷十三已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十三）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 13  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十三</b>（尸罗波罗蜜义 · 戒相 · 出家之胜）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷十二末「布施生六度」已开其端，本卷进入<b>六度第二度：尸罗（持戒）波罗蜜</b>三品连释——二十一义（尸罗之体）、二十二戒相（恶止不更作，以杀盗淫妄酒四戒逐一分辩）、二十三赞戒（出家之胜）。经文唯「罪、不罪不可得故，应具足尸罗波罗蜜」一句。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：戒体之辩 + 故事最密</h3>
    <p><b>戒体之辩</b>（戒或善或无记？引《迦栴延子阿毗昙》与余论对辨）是本卷义理核心。<b>德瓶</b>、屠家儿舍身护戒、<b>俱伽离谤圣堕大莲华地狱</b>、罗睺罗覆盆、<b>优钵罗华比丘尼</b>「破戒便破」——本卷故事密度全书最高。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷「缘」段极多，绿色可当故事读；紫色「偈」段有梵天偈、佛偈、五戒长偈。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹 快读（10 分钟，<b>德瓶喻</b>必读）→ ② 贰 戒体之辩精读（20 分钟）→ ③ 叁肆陆快读（10 分钟）→ ④ 伍 <b>俱伽离故事</b>精读（15 分钟）→ ⑤ 柒捌玖选读（受戒仪轨可查可跳）→ ⑥ 拾壹 出家之胜（优钵罗华比丘尼必读）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">戒为一切善法住处</div><div class="sub">大地喻 · 德瓶喻</div><div class="tap">点击展开</div></div>
    <div class="back">如大地，一切万物有形之类皆依地而住；无戒欲得好果，如无足欲行、无翅欲飞、无船欲渡。持戒之人种种妙乐无愿不得——德瓶所出；若破戒憍泆自恣，如立瓶上舞，瓶即破坏、众物一时灭。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">恶止不更作</div><div class="sub">戒相 · 杀生五缘</div><div class="tap">点击展开</div></div>
    <div class="back">戒相者，恶止不更作——若心生、若口言、若从他受，息身口恶。以杀生为例：实是众生、知是众生、发心欲杀、命根断、身业有作色，五缘具足成杀罪；不作是罪，名为戒。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">出家破戒，犹胜在家无戒</div><div class="sub">优钵罗华比丘尼本生</div><div class="tap">点击展开</div></div>
    <div class="back">比丘尼本生为戏女着尼衣戏笑，迦叶佛时出家憍慢破戒堕地狱，狱毕值释迦佛出家得六神通阿罗汉道——出家受戒虽复破戒，以戒因缘故得道果；若但作恶、无戒因缘，不得道也。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="贫人十二年供天得德瓶，所须之物皆从瓶出；后憍泆自恣立瓶上舞，瓶即破坏、众物一时灭——持戒之人所愿皆得，破戒者如破瓶失物。"><b>问一</b>「德瓶喻」喻的是什么？</div>
  <div class="qz" data-a="迦栴延子阿毗昙言一切戒皆善；余阿毗昙言或善或无记——若不杀戒常善，持戒者应常不堕恶道；不杀福常日夜生是无量，作罪有限有量，故知不杀戒中或有无记（无记无果报）。"><b>问二</b>戒体是「善」还是「无记」？论主如何会通两派阿毗昙？</div>
  <div class="qz" data-a="佛言三事必得报果不虚：布施得大富、持戒生好处、修定得解脱。如小儿蜜涂苦药——先赞戒福引人持戒，立大誓愿得至佛道；后闻天上无常厌患心生，能求解脱。"><b>问三</b>既为成佛说尸罗波罗蜜，何以赞天福？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十四</b>　「尸罗波罗蜜义之余」——已知尸罗相，云何为尸罗波罗蜜？大力毒龙受一日戒，猎者剥皮不生悔意、小虫啖身不敢动，舍身命全净戒生忉利天；以持戒诸喻铺开「宁失身命，不毁小戒」。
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
<div class="credits">生成自 split/13.md 双语对勘版与 split/13.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十三（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d13-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d13-trans')}catch(e){}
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
<title>大智度论 · 卷十三 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十三：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">尸罗性善 — 戒相·不杀生 — 不与取 — 邪淫 — 妄语·俱伽离 — 不饮酒 — 五戒受法 — 六斋日 — 持戒四品 — 出家之胜</div>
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
