#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十二 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_22.py split/22.md split/22.notes.md study/22.html

数据：
    split/22.md        原文＋白话逐段对照
    split/22.notes.md  ① 术语　释义……（50 条）
输出：
    study/22.html      单文件自包含教学页（一卷一页）

卷二十二结构（通读 split/22.md 后手工标注）：
    章壹   念法——六义总纲（巧出·得今世果·无热恼·不待时·能到善处·
           通达无碍）；三法印（无常·无我·寂灭）；「观无常即观空因缘」
           会通摩诃衍不生不灭；三实会通四实一实；念佛/念法/念僧三昧
           所缘：迦旃延尼子与摩诃衍人之辩
    章贰   念僧——五众赞僧（名具足/实具足）；无上福田（贫富施主、
           薄拘罗一果九十一劫、沙门二十亿）；四双八辈摄二十七圣；
           僧是真伴（医王·良药·瞻病人）；沙弥现老化度施主大故事
           （圣众不可量；佛宝僧宝福无多少；婆罗埵逝喷火之饭）
    章叁   念戒——三种戒（律仪·定共·无漏）；戒如服药禁忌；清净戒
           七相（不缺不破不穿不杂自在不着智赞）；八圣道次第之辩
           （慧前戒中定后如行路）；四善根；有漏戒似无漏（贼中归者）
    章肆   念舍——财施·法施·舍烦恼；兄弟担金弃水故事；法施第一
           （果报无量、随病服药、对机说法目录）；念法与念舍之异
    章伍   念天·念息·念死——五善法生天；四种天；念安那般那一句
           （如禅经中说）；二种死；身如毒蛇箧；出息不保入息真修死相
    章陆   八念次第·菩萨八念——雪山宝山大梯喻（念佛在前）；次第
           销解；恃七念懈怠当念死（阿那律偈）；声闻八念与菩萨八念
           差别（不住·不可得二印）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅 voice_of 中把多行偈颂仍按
偈声部渲染（沙弥诸偈、念死诸偈不入「缘」）。
标注取舍（宁保守）：婆罗埵逝故事嵌于沙弥大故事内不另标；念天末「如国王
子敷厚褥」喻在段内不整段转「缘」；问难判定见 NANnan 注。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '22'
SRC   = os.path.join(BASE, 'split', '22.md')
NOTES = os.path.join(BASE, 'split', '22.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '22.html')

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

# ---------------- 2. 语义标注层 ◆ 卷二十二（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：念法（21 目）——
CHAIN1 = [
    ('念法六义总纲', '念法者，如佛演说',
     '念法六义：巧出、得今世果、无热恼、不待时、能到善处、通达无碍——以下逐一销解。'),
    ('巧出：二谛不相违', '“巧出”者，二谛',
     '二谛不相违、离二边不着——智者不能坏、愚者不起诤；外道自贵毁他故不能巧出。'),
    ('得今世果：持戒者安乐', '“得今世果”者',
     '离爱离邪见，身心得安乐——「持戒者安乐，身心不热恼，卧安觉亦安，名声亦远闻」。'),
    ('展转生果：十支连环', '复次，此佛法中因缘',
     '持戒清净→心不悔→法欢喜→身心快乐→摄心→如实知→厌→离欲→解脱→涅槃——环环相扣，现世即得。'),
    ('外道空行苦：罗汉自述', '外道法空行苦',
     '阎浮阿罗汉自述：五十五年食干牛屎裸形卧棘竟无所得——见佛闻法出家三日所作事办。'),
    ('无热恼：身恼心恼', '“无热恼”者，热恼有二种',
     '答前问：次第修行如病人随良医，无不得报；不随佛教、破戒乱心，非法不良也。承此说无热恼：身恼（系缚拷掠刑戮）心恼（淫欲瞋恚悭贪嫉妒）——持戒离欲得实道故无恼，如入清凉池。'),
    ('不待时：火得薪便然', '“不待时”者，佛法不待时',
     '外道法待日时昼夜；佛法随修八圣道便得涅槃——如火得薪便然，无漏智慧生即烧诸烦恼。'),
    ('能到善处：恒河必至海', '“能到善处”者，是三十七',
     '答前问：结时戒随世俗法、为佛法久住；修道得涅槃不待时——如好染一入便成。承此说能到善处：三十七无漏道法能将人到涅槃，如入恒河必得至大海。'),
    ('通达无碍：如得王印', '“通达无碍”者，得佛法印',
     '答前问：无有将去者——诸法能将诸法去，无漏善五众强名众生，将去入涅槃，如风吹尘、水漂草。承此说通达无碍：得佛法印故通达无碍，如得王印则无所留难——以下正说三法印。'),
    ('无常印：流水灯焰之喻', '行者知三界皆是',
     '三界有为念念生灭，相续相似生故人以为一——如流水灯焰长风；众生于无常中常颠倒。'),
    ('寂灭印：三毒三衰火灭', '寂灭者是涅槃',
     '答前问：不作法不生不灭故不名无常；有人说神是常、遍知相，故说一切法中无我。承此说寂灭印：三毒三衰火灭故名寂灭——前二印之果，故但一法。'),
    ('无我印：观主不可得', '行者观作法无常',
     '观无常生厌，存着观主故立无我印——于五众十二入十八界十二因缘中推求观主不可得。'),
    ('法有二种：演说与法义', '复次，法有二种',
     '答前问：现在色亦无住——生灭相常随作法无有住时，如人着屐初日新不应常新。承此念法义：法有二种——演说与法义，先念演说，次念法义。'),
    ('佛语四处四答', '念佛所演说者',
     '佛所演说亦深亦浅，住四处（慧谛舍灭）有四种答（定答解答反问答置答）故不可坏。'),
    ('佛语希有：一言各得解', '佛语如是有种种',
     '佛语能令人衣毛为竖、声满十方；多会众中一言答，各各得解，各各自见佛独为我说。'),
    ('法义即三法印', '何等是法义？信、戒、舍',
     '信戒舍闻定慧等为道诸善法，及三法印——一切有为法无常、一切法无我、寂灭涅槃。'),
    ('三印不可坏：笑群盲', '是三印，一切论议师',
     '三印一切论议师所不能坏——如冷相无能转令热；圣人如有目人见群盲诤色，愍而笑之不与共诤。'),
    ('三实会通四实一实', '答曰：佛说三种实法印',
     '广说则四（四谛）、略说则一（一实相）、中说则三——无常摄苦集道，无我摄一切法，寂灭即尽谛。'),
    ('无相即寂灭涅槃', '复次，有为法无常',
     '无常故属因缘、无自在故无我；无相不着故即寂灭涅槃——摩诃衍说无相即摄寂灭。'),
    # 该段首术语角标㉑紧贴第 5 字后，锚点只能截 5 字（已尽规则上限）
    ('念法三昧所缘', '是念法三昧',
     '念法三昧缘智缘尽、诸菩萨辟支佛功德——由此引出三昧所缘之辩。'),
    ('摩诃衍人说：所缘广', '摩诃衍人说：“三世十方诸佛',
     '三世十方诸佛从初发意乃至法尽所作功德神力皆念佛三昧所缘；一句一偈乃至八万四千法聚皆念法所缘；除佛余残一切圣众皆念僧所缘。'),
]

# —— 章贰链：念僧（9 目）——
CHAIN2 = [
    ('五众具足：世间福田', '念僧者，是佛弟子众',
     '戒众、禅定众、智慧众、解脱众、解脱知见众具足——四双八辈，世间无上福田。'),
    ('名具足与实具足', '答曰：随弟子所得五众',
     '随弟子所得而赞是名具足，如佛所得而赞是实具足——同赞五众，浅深有别。'),
    ('异于外道之赞', '复次，为欲异于外道',
     '外道在家赞富贵豪尊、出家赞邪见苦行——佛赞弟子众一切功德根本住处，为异于外道。'),
    ('引禅定弓，放智慧箭', '念僧众中，或有持戒',
     '住戒众中不倾动，引禅定弓、放智慧箭、破诸烦恼贼——如健人安足挽弓破怨敌，得出王怖阵怖。'),
    ('应供养：精神财富', '应供养者，五众功德',
     '如富贵豪势人所宗敬——佛弟子众有净戒禅定智慧财富、解脱势力故应供养恭敬。'),
    ('无上福田：贫富皆得果', '世间无上福田者',
     '贫者礼敬得果、富者财物供养得果——如良田耕治调柔以时下种；智慧犁耕、四无量心磨治。'),
    ('薄拘罗：一果九十一劫', '如薄拘罗比丘',
     '一呵梨勒果施僧，九十一劫天上人中受福常无病，今得阿罗汉；沙门二十亿作房舍施僧，足不蹈地精进第一。'),
    ('四双八辈摄二十七圣', '答曰：彼广说故十八及九',
     '彼经广说学人十八无学九，此略说故八——二十七圣人此八皆摄。'),
    ('僧是真伴：医王良药瞻病', '复次，行者应念僧',
     '佛如医王、法如良药、僧如瞻病人——我当清净持戒顺从法药；僧是我断结病中一因缘。'),
]

# —— 章叁链：念戒（12 目）——
CHAIN3 = [
    ('三种戒：律仪·定共·无漏', '念戒者，戒有二种',
     '戒分有漏（律仪戒、定共戒）与无漏——初学念三种戒，学成但念无漏戒。'),
    ('戒如服药禁忌', '答曰：如先说念僧中',
     '佛如医王、法如良药、僧如瞻病人、戒如服药禁忌——不随禁忌，三宝于我为无所益。'),
    ('戒是善法住处', '复次，是戒，一切善法',
     '戒如大地，百谷药木依地而生——持戒清净能生深禅定实相智慧，是到涅槃之初因缘。'),
    ('清净戒七相', '行者念清净戒',
     '不缺、不破、不穿、不杂、自在、不着、智所赞——七相无诸瑕隙名清净戒。'),
    ('缺破之别', '云何名不缺戒',
     '除四重外犯余重名缺、犯余罪名破；身罪为缺口罪为破；大罪为缺小罪为破。'),
    ('不着戒：金锁之喻', '于戒不生爱慢',
     '于戒不生爱慢、知戒实相亦不取——若取着戒，如出囹圄复为金锁所系。'),
    ('智所赞戒：外道唐苦', '诸佛、菩萨、辟支佛',
     '牛戒狗戒罗刹戒等外道戒智所不赞、唐苦无善报；无漏戒不破不坏依之得实智慧，是圣所赞。'),
    ('无漏戒：正语正业正命', '无漏戒有三种',
     '如佛说正语、正业、正命——三业义如八圣道中说。'),
    ('慧前戒中定后：行路之喻', '答曰：行路之法',
     '先以眼见道而后行、行时精勤、常念导师所教、一心进路——正见→正思惟→正语正业正命→正方便→正念→正定。'),
    ('暖顶忍：四善根', '是初，得善有漏',
     '善有漏名暖法顶法忍法——次第增进初中后心；入无漏心疾，一心中具无有前后。'),
    ('七分相随：无风房中灯', '正见相应，正思惟',
     '正见分别、正思惟发动、正语等持守、正方便驱策、正念不忘、正定令心清净——如无风房中灯照明了了。'),
    ('有漏戒似无漏：贼中归者', '答曰：有漏戒似无漏',
     '有漏戒随无漏同行故智者合赞——如贼中有人叛来归我，可以破贼何可不念；暖顶忍世第一法与余有漏法异。'),
]

# —— 章肆链：念舍（10 目）——
CHAIN4 = [
    ('三种舍：施与舍烦恼', '“念舍”者，有二种舍',
     '舍有二种：施（财施法施）与舍诸烦恼——三种舍和合名为舍。'),
    ('财施是善法根本', '三种舍和合，名为舍',
     '上四念得差烦恼病，皆由先世今世三宝中布施因缘——众生不知三宝中布施故福皆尽灭。'),
    ('诸佛初发心皆由布施', '复次，过去诸佛初发心',
     '过去诸佛初发心时皆以少多布施为因缘——「布施是初助道因缘」。'),
    ('财物如电：尚应自弃', '复次，人命无常',
     '命无常财物如电，不乞犹尚应与——财物是烦恼罪业因缘，持戒禅定智慧是涅槃因缘。'),
    ('法施第一：果报无量', '复次，佛说：“二种施中',
     '财施果报有量唯欲界报；法施果报无量亦出三界——施多法更增益，能除九十八烦恼病；为名利说则如市易法。'),
    ('随病服药：观根说法', '是法施应观众生心性',
     '应观众生烦恼多少智慧利钝——淫重说不净观、瞋重说慈心、痴重说深因缘；错投药者病则为增。'),
    ('对机说法目录', '若着众生相者',
     '着众生相说五众无我、执无相说相续不堕断灭；求富乐说布施、欲生天说持戒、厌世说三法印。'),
    ('舍烦恼：如舍毒蛇桎梏', '舍烦恼者，三结乃至',
     '三结乃至九十八使皆断除名舍——念舍如舍毒蛇、如舍桎梏，得安隐欢喜。'),
    ('念法与念舍之异', '答曰：舍诸烦恼',
     '念法念佛法微妙诸法中第一；念舍念诸烦恼罪恶舍之为快——行相别，是为异。'),
    ('念舍防增上慢', '念舍者，是初学禅智中',
     '念舍特为初学禅智之人——畏生增上慢。'),
]

# —— 章伍链：念天·念息·念死（7 目）——
CHAIN5 = [
    ('念天五法：信戒闻施慧', '复次，是八念，佛自说因缘',
     '天以五善法生彼（信罪福、持戒、闻善法、布施、学智慧）——我亦有是五法故欢喜；以天福无常故不受。'),
    ('四种天：名生净生净', '复次，有四种天',
     '名天（如国王名天子）、生天（四天王乃至非想非非想）、净天（人中生诸圣人）、生净天（天中生诸圣人）。'),
    ('生净天：五种阿那含', '生净天者，三界天中',
     '色界五种阿那含不还即于彼得阿罗汉；无色界一种阿那含——修无漏道得阿罗汉入涅槃。'),
    ('念息：如禅经中说', '“念安那般那',
     '念安那般那（观呼吸）如《禅经》中说——本卷一句带过，与卷十七禅波罗蜜相呼应。'),
    ('二种死：自死他死', '“念死”者，有二种死',
     '自死与他因缘死——是身若他不杀必当自死，不应弹指顷生信不死心。'),
    ('身如毒蛇箧', '是二种死，行者常念',
     '身中四大各各相害，如人持毒蛇箧——出气不保还入，睡眠不保还觉，身内外多怨故。'),
    ('出息不保入息：真修死相', '如佛为比丘说死相义',
     '比丘言不望七岁七月七日活，佛皆言放逸——「我于出气不望入，于入气不望出」，佛言是真修死相。'),
]

# —— 章陆链：八念次第·菩萨八念（6 目）——
CHAIN6 = [
    ('雪山宝山：佛作大梯', '譬如雪山中有宝山',
     '实相宝山九十六种异道乃至梵天王不能得——佛以大慈悲具足六波罗蜜，说八万四千法聚梯，乃至七岁小儿皆得随意取宝。'),
    ('僧能解法故第三为宝', '次第念法，次第念僧',
     '余人不能解、僧能得解故称为宝——人中宝是佛，道法中宝是佛法，众中宝是僧。'),
    ('念舍破悭·念天·念息', '欲除心恶，破悭贪故',
     '破悭贪念舍、破瞋恚令他得乐、信福破邪见——住十善道故次第念天；灭诸恶觉摄心一处故念安那般那；由息知身危脆故念死。'),
    ('恃七念懈怠当念死', '复次，行者，或时恃有七念',
     '恃七念功德懈怠心生时当念死——如阿那律偈：「有为法如云，智者不应信，无常金刚来，破圣主山王」。'),
    ('菩萨八念：不住不可得', '答曰：声闻为身故',
     '声闻为自身脱老病死；菩萨为一切众生遍具一切智功德——「以不住法住般若波罗蜜中，应具足八念，不可得故」。'),
    ('二印收束：八念竟', '初有不住，后有不可得',
     '初有不住、后有不可得，以此二印故菩萨八念异于声闻——八念义至此究竟。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)

# 嵌套辩诤回合：念法之辩、念僧之辩、念戒之辩、念舍之辩、念天之辩、次第与菩萨之辩
ROUND_GROUPS = [
    ('念法之辩', [
        ('问曰：若佛法得今世果', '佛法得今世果，何故弟子有无所得？',
         '答：次第修行无不得报，如病人随良医——不随佛教破戒乱心故无所得，非法不良也。'),
        ('问曰：如佛说，有时药', '经说时药时衣时食，何以言无时？',
         '答：结时戒随世俗法为佛法久住；修道得涅槃不待时——佛法但待因缘具足，如好染一入便成。'),
        ('问曰：无有将去者', '无有将去者，云何将至善处？',
         '答：诸法能将诸法去，如风吹尘水漂草——无漏善五众强名众生，将去入涅槃。'),
        ('问曰：何等是佛法印', '什么是佛法印？',
         '答：三种——一切有为法念念生灭皆无常；一切法无我；寂灭涅槃。'),
        ('问曰：何以故但作法无常', '何故作法无常、一切法无我？',
         '答：不作法不生不灭故不名无常；不作法中不生心着颠倒——有人说神是常遍知相，故说一切法中无我。'),
        ('问曰：寂灭印中', '寂灭印何以但一法？',
         '答：第三印说前二印之果——无常破我所、无我破内我，我我所破故是名寂灭涅槃。'),
        ('问曰：摩诃衍中说', '大乘说不生不灭，何故说法印无常？',
         '答：观无常即观空因缘——过去色灭坏、未来色不生、现在色无住，无色相即是空；无生无灭及生灭其实是一，说有广略。'),
        ('问曰：过去、未来色', '现在色住时可见，云何无色相？',
         '答：现在色亦无住——如人着屐，初日新则应常新；生灭相常随作法无有住时。'),
        ('问曰：佛说声闻法有四种实', '四实、一实，何故说三实？',
         '答：广说则四、略说则一——无常摄苦集道谛，无我摄一切法，寂灭即尽谛。'),
        ('问曰：何以故念佛', '三昧所缘如何划分？',
         '答：迦栴延尼子如是说；摩诃衍人说三世十方诸佛功德神力皆念佛三昧所缘——所缘广大无有限量。'),
    ], '念僧者，是佛弟子众'),
    ('念僧之辩', [
        ('问曰：先已以五众赞佛', '五众已赞佛，何以复赞僧？',
         '答：随弟子所得五众而赞具足——名具足与实具足有别；亦为异于外道之赞。'),
        ('问曰：如佛告给孤独居士', '学人十八无学九，何故但说八？',
         '答：彼广说故十八及九，今略说故八——二十七圣人此八皆摄。'),
    ], '念戒者，戒有二种'),
    ('念戒之辩', [
        ('问曰：云何念戒', '云何念戒？',
         '答：佛如医王、法如良药、僧如瞻病人、戒如服药禁忌——不随禁忌三宝无益。'),
        ('问曰：若持戒是禅定因缘', '八圣道何以慧前戒中定后？',
         '答：行路之法先以眼见道而后行——正见观四谛、正思惟发动、次正语正业正命、正方便正念正定。'),
        ('问曰：无漏戒应为智者所赞', '有漏戒何以亦赞？',
         '答：有漏戒似无漏、随无漏同行——如贼中有人叛来归我，可以破贼何可不念。'),
    ], '“念舍”者，有二种舍'),
    ('念舍之辩', [
        ('问曰：何等是法施', '何等是法施？',
         '答：清净心为福德与他说十二部经是名法施；以神通力令人得道亦名法施。'),
        ('问曰：若入念法中', '舍烦恼已入念法，何以更说？',
         '答：舍诸烦恼微妙难得无上无量故更别说——念法念其宝、念舍舍其秽，行相别。'),
    ], '“念天”者，有四天王天'),
    ('念天之辩', [
        ('问曰：佛弟子应一心念佛', '佛弟子应念佛及法，何以念天？',
         '答：知布施业因缘果报故——天以五善法生彼，我亦有是五法故欢喜；以天福无常故不受。'),
        ('问曰：三界中清净天多', '三界天多，何以但念欲天？',
         '答：声闻法念欲界天、摩诃衍念一切三界天——为心着五欲者立标杆，如王子高处敷厚褥。'),
    ], '“念安那般那'),
    ('次第与菩萨之辩', [
        ('问曰：法是三世诸佛师', '法是佛师，何以念佛在前？',
         '答：法虽是佛师，佛能演出是法其功大故——如雪山宝山佛作大梯，乃至七岁小儿皆得上山取宝。'),
        ('问曰：是说声闻八念', '菩萨八念有何差别？',
         '答：声闻为身故、菩萨为一切众生故——以不住法住般若波罗蜜中，应具足八念不可得故。'),
    ], '大智度论卷第二十二'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：如佛说，有时药',       # 举经文时药时衣时食难「不待时」
    '问曰：摩诃衍中说',           # 难：大乘不生不灭与法印无常相违
    '问曰：佛说声闻法有四种实',   # 难：四实一实与三实经说相违
    '问曰：何以故念佛',           # 难：三昧所缘划分（迦旃延尼子所立）
    '问曰：如佛告给孤独居士',     # 举经文学十八无学九难「但说八」
    '问曰：佛弟子应一心念佛',     # 难：佛弟子何以念天
    '问曰：法是三世诸佛师',       # 难：法为佛师何以念佛在前
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如一富贵长者信乐僧', '皆见四谛'),        # 沙弥现老化度施主（含婆罗埵逝喷火之饭）
    ('譬如有兄弟二人', '常应自舍'),            # 兄弟担金弃水
    ('如佛为比丘说死相义', '欺诳无智'),        # 比丘修死相：出息不保入息
]
CUES = ()

PREF_LEADS = {}

QCARD_ANCHORS = []

# ---------------- 3. 定位（与模板一致） ----------------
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

# ---------------- 4. 渲染（与模板一致） ----------------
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

def qcard_html(b):
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位 ----
    i_title  = find(blocks, '大智度论释初品中八念')          # 卷首标题
    i_fa     = find(blocks, '念法者，如佛演说')              # 壹章起：念法
    i_seng   = find(blocks, '念僧者，是佛弟子众')            # 贰章起：念僧
    i_jie    = find(blocks, '念戒者，戒有二种')              # 叁章起：念戒
    i_she    = find(blocks, '“念舍”者，有二种舍')            # 肆章起：念舍
    i_tian   = find(blocks, '“念天”者，有四天王天')          # 伍章起：念天
    i_cida   = find(blocks, '问曰：法是三世诸佛师')          # 陆章起：八念次第
    i_volend = find(blocks, '大智度论卷第二十二')

    chain_map, n = {}, 0
    for lab, anc, lead in (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6):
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

    caption_set = {i_title}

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
            if (i in caption_set or o.startswith('龙树菩萨造')
                    or o.startswith('圣者龙树造') or o.startswith('后秦龟兹国')):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第二十二 终 ——</div>')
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

    # —— 壹 念法 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>念法 · 六义与三法印</h2>
    <span class="meta">二十一目 + 十回合 · 约{chars(i_fa, i_seng)}千字</span></div>
    <p class="lead">念法六义——<b>巧出、得今世果、无热恼、不待时、能到善处、通达无碍</b>——「通达无碍」直通<b>三法印</b>：诸行无常、诸法无我、寂灭涅槃。本卷义理重镇在此：<b>观无常即是观空因缘</b>，无生无灭及生灭其实是一，说有广略——大乘「不生不灭」与法印「无常」由此不相违。末以三昧所缘之辩收束（迦旃延尼子与摩诃衍人）。</p>''')
    emit_range(i_title, i_seng - 1)
    H.append('</section>')

    # —— 贰 念僧 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>念僧 · 无上福田</h2>
    <span class="meta">九目 + 二回合 + 大故事 · 约{chars(i_seng, i_jie)}千字</span></div>
    <p class="lead">五众赞僧（名具足/实具足）、无上福田（贫富施主皆得果，薄拘罗一果九十一劫）。全卷最长的叙事压阵：<b>沙弥现老年相</b>折服以貌取人的施主——「大小生于智，不在于老少」；佛宝僧宝福无多少；那碗「喷火的饭」。</p>''')
    emit_range(i_seng, i_jie - 1)
    H.append('</section>')

    # —— 叁 念戒 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>念戒 · 清净戒七相</h2>
    <span class="meta">十二目 + 三回合 · 约{chars(i_jie, i_she)}千字</span></div>
    <p class="lead">三种戒（律仪、定共、无漏）——戒如服药禁忌，是善法住处。清净戒七相：<b>不缺、不破、不穿、不杂、自在、不着、智所赞</b>。中途杀出<b>八圣道次第之辩</b>：慧前戒中定后，如行路先以眼见道而后行；有漏戒何以亦赞？如贼中有人叛来归我。</p>''')
    emit_range(i_jie, i_she - 1)
    H.append('</section>')

    # —— 肆 念舍 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>念舍 · 财施法施舍烦恼</h2>
    <span class="meta">十目 + 二回合 · 约{chars(i_she, i_tian)}千字</span></div>
    <p class="lead">三种舍：财施、法施、舍烦恼。<b>兄弟担金弃水</b>故事压阵——财物是恶心因缘，常应自舍。法施第一：果报无量、越施越增益；说法应<b>随病服药</b>——错投药者病则为增。念法与念舍之异：一个夸「宝」，一个夸「放下」。</p>''')
    emit_range(i_she, i_tian - 1)
    H.append('</section>')

    # —— 伍 念天·念息·念死 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>念天 · 念息 · 念死</h2>
    <span class="meta">七目 + 二回合 · 约{chars(i_tian, i_cida)}千字</span></div>
    <p class="lead">念天非求升天：天以<b>信戒闻施慧</b>五法生彼，我亦有是五法故欢喜、以天福无常故不受；四种天中净天生净天是圣人所生。念安那般那一句带过（如《禅经》中说）。念死收尾：身如毒蛇箧，<b>出息不保入息</b>才是真修死相。</p>''')
    emit_range(i_tian, i_cida - 1)
    H.append('</section>')

    # —— 陆 八念次第·菩萨八念 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>八念次第 · 菩萨八念</h2>
    <span class="meta">六目 + 二回合 · 约{chars(i_cida, i_volend + 1)}千字</span></div>
    <p class="lead">法是佛师，何以念佛在前？——<b>雪山宝山喻</b>：佛作大梯，乃至七岁小儿皆得上山取宝。八念次第环环相扣；恃七念懈怠时当念死。声闻八念与菩萨八念之别：以<b>不住</b>法住般若波罗蜜中、八念<b>不可得</b>故——二印收束。</p>''')
    emit_range(i_cida, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 念法·六义与三法印', CHAIN1), ('sec-2', '贰 念僧·无上福田', CHAIN2),
                             ('sec-3', '叁 念戒·清净戒七相', CHAIN3), ('sec-4', '肆 念舍·财施法施', CHAIN4),
                             ('sec-5', '伍 念天·念息·念死', CHAIN5), ('sec-6', '陆 八念次第·菩萨八念', CHAIN6)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷二十二已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十二）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 22  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十二</b>（八念之余）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷二十一讲了九相（不净观）与八念总纲（念佛、除怖），本卷续讲<b>八念之余</b>：念法、念僧、念戒、念舍、念天、念安那般那、念死，末尾交代<b>八念次第</b>与<b>菩萨八念</b>的差别。下一卷释「十想」——卷二十一预告的「十想如斩杀」将在那里展开。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：义理与故事双峰</h3>
    <p>义理峰：念法六义与<b>三法印</b>，「观无常即观空因缘」是全书会通阿含与大乘的关键一环。故事峰：<b>沙弥现老年相</b>度化以貌取人的施主——「大小生于智，不在于老少」，内嵌「佛宝僧宝福无多少」之辩与那碗喷火的饭。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷偈颂多（沙弥诸偈、念死诸偈），紫色「偈」段宜慢读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹念法精读（25 分钟，六义速览 + 三法印与「观无常即观空」细读）→ ② 贰念僧（20 分钟，直奔沙弥大故事）→ ③ 叁肆速读（15 分钟，抓「不着戒」与「法施第一」）→ ⑤ 伍陆收束（15 分钟，八念次第与大梯喻）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">观无常即观空因缘</div><div class="sub">会通「无常」与「不生不灭」</div><div class="tap">点击展开</div></div>
    <div class="back">过去色灭坏不可见、未来色不生无作无用、现在色亦无住——无色相即是空，空即无生无灭。「无生无灭及生灭，其实是一，说有广略」：大乘一实相与三法印由此不相违。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">圣众不可量</div><div class="sub">大小生于智，不在于老少</div><div class="tap">点击展开</div></div>
    <div class="back">沙弥皆是大阿罗汉，现老年相度化以貌取人的施主：僧以功德贵，圣众不自分别，汝何得以年岁称量？四事不可轻（太子、蛇子、小火、沙弥）；佛宝僧宝福无多少——那碗喷火的饭为显僧大力。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">雪山宝山，佛作大梯</div><div class="sub">八念次第何以念佛在前</div><div class="tap">点击展开</div></div>
    <div class="back">实相宝山九十六种异道乃至梵天王不能得；佛以大慈悲具足六波罗蜜，说八万四千法聚梯——乃至七岁沙弥皆得诸无漏法。众生皆蒙佛恩，故念佛在前。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="观无常即是观空因缘：观色念念无常即知为空——过去灭坏、未来不生、现在无住，无色相即是空，空即无生无灭；生灭与不生灭其实是一，说有广略。"><b>问一</b>大乘说「诸法不生不灭」，法印说「有为法无常」，如何会通？</div>
  <div class="qz" data-a="佛宝僧宝福无多少（佛转憍昙弥金衣施僧为证）；佛不受婆罗埵逝之食，因「为说偈故得此食我不食也」，饭置无虫水中即大沸——为显僧大力故令僧不受，如药师试毒先与鸡。"><b>问二</b>佛宝僧宝福何者胜？婆罗埵逝的饭佛为何不吃、也不让僧吃？</div>
  <div class="qz" data-a="法虽是十方三世诸佛师，佛能演出是法其功大故——如雪山宝山顶如意宝珠，九十六种异道乃至梵天王不能得，佛作大梯令乃至七岁小儿皆得上山取宝。"><b>问三</b>法是诸佛之师，八念何以把「念佛」排在第一？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十三</b>　十想释论——无常想、苦想、无我想、食不净想、一切世间不可乐想、死想、不净想、断想、离想、尽想。卷二十一说过「九相如缚贼，十想如斩杀」；十想如何「斩杀」三毒，下一卷逐一销解。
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
<div class="credits">生成自 split/22.md 双语对勘版与 split/22.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十二（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d22-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d22-trans')}catch(e){}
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
<title>大智度论 · 卷二十二 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十二：纸面排印风 ============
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
/* 经→论交替（模板机制，本卷无【经】/【论】块时自然不出现） */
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
  <h1>大智度论<span class="vol">卷第二十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">念法六义与三法印 — 念僧·无上福田 — 念戒 — 念舍 — 念天念死 — 八念次第</div>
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
