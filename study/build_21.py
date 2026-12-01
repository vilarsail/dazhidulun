#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十一 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_21.py split/21.md split/21.notes.md study/21.html

数据：
    split/21.md        原文＋白话逐段对照
    split/21.notes.md  ① 术语　释义……（41 条）
输出：
    study/21.html      单文件自包含教学页（一卷一页）

卷二十一结构（通读 split/21.md 后手工标注）：
    章壹   八背舍——背是净洁五欲、离是着心；初三背舍观色（不净观/净观、
           爱行见行配方、白骨流光初门、幻主喻）；四无色与灭受想；
           「背舍→胜处→一切处」三事一义转变三名
    章贰   八胜处——观少如鹿游未调；好丑二色（净色生淫、不净生瞋）；
           骨人遍阎浮提少与多；健人乘马击贼喻；转轮王与阎浮提王之别
    章叁   十一切处·九次第定——遍满缘得名；无所有非想何以不立；
           有漏无漏与所缘；九次第定心心相次；「声闻法中略说」收束
    章肆   九相——【经】九相十七字；先说果报令心乐；念死二偈；
           胀坏血涂脓烂青啖散骨烧九相连观；九相十想之辩（缚贼/斩杀、
           因/果、外门/内门、甘露二门）；七种染着对治配伍；
           菩萨行九相不堕二乘（空中无无常何况不净；味·过罪·出相）
    章伍   八念——【经】八念八字；冢间修九相生怖、恶魔恐怖故次第说八念；
           帝释七宝幢喻；后五念自念己事易；念佛如来十号逐个销解；
           佛出生三十二相（缘）；雷电霹雳不闻（缘）；日出三昧（缘）；
           戒定慧解脱解脱知见五众具足；收于念佛一切智大慈悲

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅 voice_of 中把多行偈颂仍按
偈声部渲染（念死二偈不入「缘」）。
标注取舍（宁保守）：九相观法叙述（行者到尸林一段）保持「论」声部不整段
转「缘」；佛出生段从「生时光明遍照」起标「缘」，种姓导语留「论」；
问难判定见 NANnan 注（他宗立场或真实疑难标「问难」，其余为论主设问）。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '21'
SRC   = os.path.join(BASE, 'split', '21.md')
NOTES = os.path.join(BASE, 'split', '21.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '21.html')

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

# ---------------- 2. 语义标注层 ◆ 卷二十一（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：八背舍（13 目）——
CHAIN1 = [
    ('总说八背舍', '八背舍者，内有色',
     '八种背舍立名：背是净洁五欲，离是着心——初三背舍观色，四无色定与灭受想定合为八。'),
    ('初二背舍：不净观内外', '不坏内、外色',
     '初背舍不坏内外色、第二背舍坏内不坏外——皆以不净心观色，只内外先后之别。'),
    ('爱行见行：配方不同', '爱多者着乐',
     '对治因人而异：爱多者着乐缚在外，观外色不净；见多者着身见缚在内，观自身坏败。'),
    ('净背舍：不净中净观', '“净背舍身作证”者',
     '答前问：但内坏色相、外色不能坏——取未来死相况今身易观，外四大不见灭相难可观无。由此转出第三背舍：不净中作净观。'),
    ('观青黄赤白净色', '观青色如青莲华',
     '净观所缘：青如青莲华、金精山，黄赤白各随色亦尔——总名净背舍。'),
    ('为调心故净观', '复次，为调心故净观',
     '久习不净观心厌，故转习净观调心——非颠倒，亦中不着。'),
    ('白骨流光：净背舍初门', '复次，行者先观身不净',
     '一段完整修习次第：观身不净→白骨系心→骨人流光如珂如贝，照内外诸物——净背舍初门。'),
    ('取净相系心净观', '复次，若金刚、真珠',
     '金刚净水、无烟净火、清风无尘——取净相系心，各各有清净光曜，受喜乐遍满身中。'),
    ('身证：遍身受乐', '缘净故，名为“净背舍”',
     '缘净故名净背舍，遍身受乐故名身证——得此心乐，背舍五欲不复喜乐。'),
    ('背舍变胜处：幻主喻', '未漏尽故，中间或结使心生',
     '未漏尽故结使偶生、随着净色——勤精进断着，如幻主观所幻物心不生着：背舍转名胜处。'),
    ('胜处变一切处', '于净观虽胜',
     '净观虽胜未广大——取净相渐遍满十方虚空：胜处复变一切处。三事一义，转变三名。'),
    ('四无色背舍', '四无色背舍，如四无色定中观',
     '答前问：三背舍、八胜处、十一切处有实观亦有得解观——身实不净是实观，以少许净遍观一切是得解观。承此入后五背舍：先入无色定，无色定是背舍之初门。'),
    ('灭受想背舍', '背灭受想诸心心数法',
     '答前问：无色定与无色背舍之异——凡夫得定名无色，圣人深心一向不回是名背舍。承此立第八背舍：背灭受想诸心心数法，似涅槃法着身中得，故名身证。'),
]

# —— 章贰链：八胜处（9 目）——
CHAIN2 = [
    ('总说八胜处', '“八胜处”者：内有色相',
     '前四胜处内有色相、外观色少多若好若丑；后四内无色相观青黄赤白——「胜知胜观」是关键词。'),
    ('观少：鹿游未调', '“内有色相，外观色”者',
     '观道未增长故观少——如鹿游未调不中远放；「若好若丑」：善业报名好，不善业报名丑。'),
    ('师受丑色，忘念好色', '复次，行者如从师所受',
     '从师所受观外缘种种不净名丑色；或时忆念忘故生净相，观净色名好色。'),
    ('净色生淫，不净生瞋', '复次，行者自身中系心',
     '欲界色二种：能生淫欲者净色名好，能生瞋恚者不净色名丑——见好不生淫、见丑不生瞋，于缘自在。'),
    ('胜处：胜烦恼贼', '“胜处”者，行者住是',
     '住不净门中，淫欲瞋恚等结使来能不随——胜是不净中净颠倒等诸烦恼贼，故名胜处。'),
    ('一骨人遍阎浮提', '行者如教受观身是骨人',
     '初习观一骨人是「少」；观道转深，遍阎浮提皆是骨人是「多」——收放自如，名胜知胜见。'),
    ('健人乘马击贼喻', '复次，随意五欲中男女',
     '如健人乘马击贼：能破贼名胜，制御其马亦名胜——少能多多能少，能破五欲贼，二俱名胜处。'),
    ('初二胜处', '内未能坏身，外观色',
     '内未能坏身，外观色若多若少若好若丑——初第二胜处。'),
    ('后四胜处', '内坏身无色相，观外色',
     '内坏身无色相，摄心深入定中，观外净缘青黄赤白——第三第四胜处及后四胜处。'),
]

# —— 章叁链：十一切处·九次第定（4 目）——
CHAIN3 = [
    ('十一切处：遍满缘', '“十一切处”者，背舍',
     '背舍、胜处已说——此以「遍满缘」故名一切处：前八种已是旧识。'),
    ('行得·有漏无漏·禅摄', '是三种法，皆行得',
     '答前问：无所有处无物可广亦不得乐、非有想非无想处心钝难得取相，故二处不立一切处。承此辨三法行得与有漏无漏、禅地归属。'),
    ('所缘：欲界/无色界', '前三背舍、八胜处',
     '前三背舍八胜处八一切处皆缘欲界；后四背舍缘无色界及无漏法；灭受想定非心心数法故无缘。'),
    # 该段首术语角标⑪紧贴第 5 字后，锚点只能截 5 字（已尽规则上限）
    ('九次第定：心心相次', '“九次第定',
     '从初禅心起次第入二禅，不令余心得入，若善若垢皆不容间杂——乃至灭受想定。'),
]

# —— 章肆链：九相（22 目）——
CHAIN4 = [
    ('念死：当求甘露不死法', '死法名为永离恩爱',
     '死是永离恩爱之处，一切有生所恶而无得脱者——我身不久必当如是；得人身当求甘露不死之法。'),
    ('胀相：韦囊盛风', '行者到死尸边',
     '死尸膀胀如韦囊盛风：生前主识役御此身自视高贵，今但见空舍——细腰姝媚好在何处？'),
    ('坏相：裂坏在地', '死尸风热转大',
     '裂坏在地、脓血流出——我亦如是皆有着是物；如灯蛾投火但贪明色，为薄皮所诳。'),
    ('血涂·青相', '死尸已坏，肉血涂漫',
     '血涂漫地、青瘀黄赤日曝瘀黑——具取是相观所著者：赤白净洁端正，与此何异？'),
    ('脓烂相', '既见青瘀黄赤',
     '好香涂身、衣以上服，今但臭坏脓烂——此是其实分，先所饰彩皆是假借。'),
    ('啖相：鸟兽所食', '若不烧不埋',
     '乌挑其眼、狗分手脚、虎狼刳腹——本是人所著处，今成鸟兽食处，甚可恶畏。'),
    ('散相：筋断骨离', '鸟兽已去，风日飘曝',
     '筋断骨离各各异处——和合法灭、身相亦无：所可爱着，今在何处？'),
    ('骨相：二种骨人', '身既离散，处处白骨',
     '骨相二种：筋骨相连破男女长短好色细滑相；骨节分离破众生根本实相。'),
    ('烧相：须臾成灰', '行者到尸林中',
     '腹破眼出、皮色燋黑，须臾灰烬——一切有身皆归无常，我亦如是。'),
    ('九相灭淫欲最胜', '是九相，断诸烦恼',
     '九相断诸烦恼，于灭淫欲最胜——为灭淫欲故，说是九相。'),
    ('不净想摄九相', '复次，是十想中',
     '十想中不净想摄九相——或说三想合摄：不净想、食不净想、世间不可乐想。'),
    ('同归涅槃：无常苦无我', '复有人言',
     '复有人言：九相十想同归涅槃——死相即无常，着之即苦，无自在即无我，不净苦无我则不可乐。'),
    ('食不净想·死想', '食虽在口',
     '咽与吐无异即是食不净想；九相观身念念皆灭即死想——断想、离想、尽想由此安立。'),
    ('九相为因，十想为果', '复次，九相为因',
     '九相是基础、十想是提升——是故先九相后十想。'),
    ('外门内门：甘露二门', '复次，九相为外门',
     '九相外门、十想内门——经言「二为甘露门」：不净门与安那般那门。'),
    ('九相除七种染着', '是九相，除人七种染着',
     '九相的对治病历：色、形容、威仪、言语、细滑、五事俱着、人相——七种染着。'),
    ('各相对治配伍', '死相多除威仪',
     '配伍表：死相除威仪语言爱，膀胀等除形容爱，血涂等除色爱，骨烧除细滑爱；啖散骨偏除人爱。'),
    ('三毒薄则结山动', '以是九相观离爱心',
     '痴薄则贪薄、贪薄则瞋薄——九十八使山皆动，金刚三昧摧碎结山：如海中臭尸，溺人依以得渡。'),
    ('连环门径至涅槃', '是九相，是开身念处门',
     '答前问：九相取相性、缘欲界身、色阴摄、身念处少分——三禅多乐故无是相。承此连环开门：身念处门→三念处门→三十七品门→涅槃城门。'),
    ('菩萨行九相：慈悲为本', '复次，菩萨以大慈悲心',
     '「我未具足一切佛法，不应住此一门，当学一切法门」——菩萨行九相无所妨。'),
    ('厌患自警：空故无净秽', '菩萨行是九相，或时厌患',
     '厌患心起时自念：一切法相空，空中无无常，何况不净——不应取无自性不净法疾入涅槃。'),
    ('味·过罪·出相', '经中亦有是说',
     '色有味故众生着、有过罪故观则厌、有出相故得解脱——菩萨不于不净中没、早取涅槃。'),
]

# —— 章伍链：八念·念佛（25 目）——
CHAIN5 = [
    ('七宝幢喻', '“佛告诸比丘：释提桓因',
     '帝释与阿修罗大战，教诸天怖时念我七宝幢即灭——念他功德以除怖，佛说八念亦如是。'),
    ('自念己事易除怖', '念上诸天皆是布施',
     '念天是持戒布施果报、我亦有福德；念息细觉尚灭何况粗怖；念死常与死俱何足畏——念他功德难，自念己事易。'),
    ('应供·正遍知', '有如是功德故',
     '有如是功德应受最上供养名阿罗呵；正名诸法不动不坏相、遍名悉知无余——三藐三佛陀。'),
    ('明行足·善逝', '是正遍智慧，不从无因',
     '智慧与持戒如车两轮，行是二行得善去、如先佛所去处——鞞阇遮罗那三般那、修伽陀。'),
    ('世间解·无上士', '若有言佛自修其法',
     '知世间、世间因、世间尽、世间尽道——世间解；调御众生、种种师中最无上——无上士调御丈夫。'),
    ('天人师·佛陀·婆伽婆', '能以三种道灭三毒',
     '三道灭三毒令行三乘道名天人师；一切世间了了悉知名佛陀；九种名号遍满十方名婆伽婆。'),
    ('种姓：转轮圣王种', '复次，一切种种功德',
     '一切种种功德尽在于佛——佛是劫初转轮圣王种、释子中生，以下展开身相功德。'),
    ('见者忘欲', '佛身功德如是，应当念佛',
     '三十二相具足、不久出家成佛——见佛身者忘世五欲，一处爱乐无厌不能移观。'),
    ('身力胜香象', '复次，佛身功德',
     '身力胜十万白香象宝尚是父母遗体之力；神通功德力无量无限——视之无厌，应当念佛。'),
    ('戒众具足', '复次，佛持戒具足清净',
     '从初发心增积无量、与怜愍俱、不求果报、不杂结使——得佛道时戒得具足。'),
    ('定众：莲华大池必深', '答曰：大智慧具足故',
     '大智慧具足故当知禅定必具足——如见莲华大知池深、灯明大知苏油多、见果大知因大。'),
    ('三昧王三昧', '如余经中，佛告诸比丘',
     '佛入出诸定，舍利弗目揵连尚不闻其名——三昧王三昧、师子游戏三昧，令十方震动、化佛遍满。'),
    ('慧众：不惜身命求慧', '复次，佛慧众具足',
     '从初发心于阿僧祇劫无法不行、世世集功德、不惜身命以求智慧——如萨陀波仑菩萨。'),
    ('大悲故慧具足', '复次，以善修大悲智慧',
     '余人无大悲、虽有智慧不得具足——断法爱、灭六十二邪见、不堕二边。'),
    ('慧无上：从深定生', '复次，佛慧无上',
     '从甚深禅定生、粗细烦恼不能动——故有十力、四无所畏、四无碍智、十八不共法。'),
    ('降伏大论议师', '复次，能降伏外道',
     '忧楼频䗍迦叶、舍利弗目揵连、萨遮尼揵子、长爪等大论议师皆降伏——知佛慧众具足。'),
    ('雨大法雨：雨龙喻', '复次，佛三藏、十二部',
     '八万四千法聚语言多故智慧大——如见地湿山崩知雨龙力大；雨大法雨，释梵皆降伏。'),
    ('无碍解脱', '复次，诸佛得无碍解脱',
     '诸佛得无碍解脱故，于一切法中智慧无碍。'),
    ('智慧清净出诸观上', '复次，佛此智慧皆清净',
     '不观常无常、有无、生灭等诸相——常清净无量如虚空；观生灭者不得观不生灭，佛悉离之。'),
    ('解脱众：真不可坏', '复次，念佛解脱众具足',
     '烦恼及习根本拔故、解脱真不可坏——无碍解脱；成就八解脱甚深遍得，名具足解脱。'),
    ('共解脱', '复次，离“时解脱”',
     '离时解脱及慧解脱故，具足成就共解脱。'),
    ('见谛十六·思惟十八', '复次，菩萨于见谛道中',
     '见谛道得深十六解脱，思惟道得十八解脱——如是诸解脱和合，名解脱众具足。'),
    ('解脱知见：尽智无生智', '复次，念佛解脱知见众',
     '尽智：知苦已断集已尽证已修道已；无生智：不复更知、不复更修——二种解脱知见。'),
    ('知人根缘：种种方便', '二者、佛知是人入空门',
     '佛知人人从何门解脱：空、无相、无作；软语苦教杂语；见神通闻说法——乃至增淫增瞋而得解脱。'),
    ('念佛总结', '复次，念佛一切智',
     '念佛一切智一切知见、大慈大悲、十力四无所畏四无碍智十八不共法——是名念佛。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)

# 嵌套辩诤回合：背舍之辩、胜处之辩、一切处之辩、九相十想之辩、八念之辩
ROUND_GROUPS = [
    ('背舍之辩', [
        ('问曰：若无内色相', '内无色相，谁当观外？',
         '答：得解道非实道——念未来死相火烧虫啖皆磨灭；观身乃至微尘皆无。'),
        ('问曰：二胜处', '内坏外不坏，何故？',
         '答：取未来死相以况今身易观；外四大不见灭相、难可观无——离色界时亦不见外色。'),
        ('问曰：若总是净背舍', '净背舍与一切处何须并立？',
         '答：背舍是初行者、胜处是中行、一切处是久行——三事一义，深浅三名。'),
        ('问曰：行者以不净为净', '净观岂非颠倒？',
         '答：女色不净妄见为净才是颠倒；净背舍观一切实青色广大，故不颠倒。'),
        ('问曰：是三背舍、八胜处', '实观还是得解观？',
         '答：有实亦有得解——身实不净、外法实有净相是实观；以少许净遍观一切是得解观。'),
        ('问曰：无色定亦尔', '无色定与无色背舍何异？',
         '答：凡夫得定名无色；圣人深心一向不回，是名背舍。'),
        ('问曰：无想定何以不名背舍', '无想定为何排除在外？',
         '答：邪见者直入定中谓是涅槃，起已生悔堕邪见；灭受想是厌散乱心入定休息，似涅槃法身中得。'),
    ], '“八胜处”者：内有色相'),
    ('胜处之辩', [
        ('问曰：行者云何内色相', '内有色相，云何外观色？',
         '答：深入定心调柔者可得——不净观二种：三十六物观名丑，白骨如珂雪观名好。'),
        ('问曰：是后四胜处', '后四胜处与一切处何异？',
         '答：一切处普缘一切令青；胜处若多若少随意观、不令异心夺——转轮王遍胜四天下，阎浮提王胜一天下而已。'),
    ], '“十一切处”者，背舍'),
    ('一切处之辩', [
        ('问曰：何以无所有处', '无所有、非想何以不立一切处？',
         '答：无所有无物可广亦不得乐；非想心钝难得取相——虚空处近色界、识处能超四禅，故二处立。'),
        ('问曰：余者亦有次第', '余功德亦有次第，何以独称九次第定？',
         '答：余功德皆有异心间生故非次第；此中深心智慧利、心心相次，二有漏、七通无漏。'),
    ], '八背舍、八胜处、十一切处'),
    ('九相十想之辩', [
        ('问曰：应当先习九相离欲', '何故禅定之后才说九相？',
         '答：先说果报令行者心乐——人贪其果报，故必习行。'),
        ('问曰：行者云何观是胀相', '九相具体怎么观？',
         '答：先持戒清净令心不悔——观人初死：辞诀言语息出不反，如劫尽火烧无有遗脱。'),
        ('问曰：无常等十想', '十想为灭何事？',
         '答：亦为灭淫欲等三毒。'),
        ('问曰：若尔者', '九相十想有何别？',
         '答：九相遮未得禅定为淫欲所覆；十想除灭三毒——九相如缚贼，十想如斩杀。'),
        ('问曰：是九相有何性', '九相何性？何所缘？何处摄？',
         '答：取相性、缘欲界身、色阴摄、身念处少分——三禅多乐故无是相。'),
        ('问曰：声闻人如是观', '菩萨行九相，云何不堕二乘证？',
         '答：三毒不自灭、唯观所著身相可除——如怜愍病者合和诸药；为着色众生随其所著分别诸相。'),
    ], '九相义，分别竟'),
    ('八念之辩', [
        ('问曰：何以故九相次第', '九相之后何以有八念？',
         '答：阿兰若冢间修九相，厌患其身自随懎然惊怖，恶魔复作恶事来恐怖——佛次第说八念。'),
        ('问曰：经中说三念因缘', '经只说三念除怖，后五念云何？',
         '答：念戒施不畏恶道、念天我亦有福德、念息细觉尚灭、念死常与死俱——自念己事易，故佛不说。'),
        ('问曰：云何是念佛', '具体云何念佛？',
         '答：一心念佛如实智慧大慈大悲成就——以下逐个销解如来十号。'),
        ('问曰：持戒以身', '佛定深浅，云何得知？',
         '答：大智慧具足故当知禅定必具足——莲华大知池深、灯明大知苏油多、果大知因大。'),
    ], '大智度论卷第二十一'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：行者以不净为净',     # 外人难：净观即颠倒——攻净背舍法门本身
    '问曰：余者亦有次第',       # 难：凭何独称九次第定
    '问曰：应当先习九相离欲',   # 难：法门次第 arrangement 不合道理
    '问曰：声闻人如是观',       # 难：菩萨行九相岂不堕二乘证
    '问曰：经中说三念因缘',     # 难：经文只说三念，五念何据
    '问曰：持戒以身',           # 真实疑难：佛定深浅不可知
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('生时光明遍照三千大千世界', '得一切智成佛'),        # 佛出生·三十二相
    ('复次，有时佛自为人说', '如是大声觉而不闻'),        # 雷电霹雳：有心想在定而不闻
    ('如阿难一时心生念', '诸佛法无量不可思议'),          # 日出三昧：光中出花华中坐佛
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
    i_title  = find(blocks, '大智度论释初品中八背舍')       # 卷首标题
    i_t35    = find(blocks, '大智度论释初品中九相')         # 九相小节标题
    i_t36    = find(blocks, '大智度论释初品中八念')         # 八念小节标题
    i_body   = find(blocks, '八背舍者，内有色')             # 壹章起
    i_s8     = find(blocks, '“八胜处”者：内有色相')         # 贰章起
    i_s10    = find(blocks, '“十一切处”者，背舍')           # 叁章起
    i_volend = find(blocks, '大智度论卷第二十一')

    chain_map, n = {}, 0
    for lab, anc, lead in (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5):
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

    caption_set = {i_title, i_t35, i_t36}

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
                H.append('<div class="caption">—— 大智度论卷第二十一 终 ——</div>')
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

    # —— 壹 八背舍 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>八背舍 · 背弃五欲，离着心</h2>
    <span class="meta">十三目 + 七回合 · 约{chars(i_body, i_s8)}千字</span></div>
    <p class="lead">开篇立名：<b>背是净洁五欲，离是着心</b>。初三背舍观色——前二观不净（爱行观外、见行观内），第三净背舍于不净中作净观（白骨流光、遍身受乐）。随后一条进阶线：<b>背舍（初行）→ 胜处（中行）→ 一切处（久行）</b>，三事一义、随功力深浅转名。实观还是得解观？七问七答层层剥笋。</p>''')
    emit_range(i_title, i_s8 - 1)
    H.append('</section>')

    # —— 贰 八胜处 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>八胜处 · 胜诸烦恼贼</h2>
    <span class="meta">九目 + 二回合 · 约{chars(i_s8, i_s10)}千字</span></div>
    <p class="lead">八胜处在不净门中练一个「胜」字：观少不观多——如<b>鹿游未调，不中远放</b>；净色生淫名好、不净生瞋名丑，见好不生淫、见丑不生瞋即胜。如<b>健人乘马击贼</b>：破贼是胜，制御其马亦是胜。后四胜处与一切处之别：转轮王遍胜四天下，阎浮提王胜一天下而已。</p>''')
    emit_range(i_s8, i_s10 - 1)
    H.append('</section>')

    # —— 叁 十一切处·九次第定 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>十一切处 · 九次第定</h2>
    <span class="meta">四目 + 二回合 · 约{chars(i_s10, i_t35)}千字</span></div>
    <p class="lead">一切处以<b>遍满缘</b>得名；无所有无物可广、非想心钝难取相，故二处不立。九次第定：从初禅心起次第入二禅，<b>不令余心得入，若善若垢</b>——圣人深心智慧利故能心心相次。本段末收束一句：「声闻法中略说」。</p>''')
    emit_range(i_s10, i_t35 - 1)
    H.append('</section>')

    # —— 肆 九相 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>九相 · 不净观的九连拍</h2>
    <span class="meta">二十二目 + 六回合 · 约{chars(i_t35, i_t36)}千字</span></div>
    <p class="lead">【经】九相十七字，【论】先答「为何禅定后才说九相」（<b>先说果报，令行者心乐</b>），再以行者入尸林为主线连观<b>胀、坏、血涂、脓烂、青、啖、散、骨、烧</b>九相；继以九相十想之辩（<b>九相如缚贼，十想如斩杀</b>；因与果、外门与内门、甘露二门）、七种染着的对治配伍，终归菩萨行九相不堕二乘——「空中无无常，何况不净」。</p>''')
    emit_range(i_t35, i_t36 - 1)
    H.append('</section>')

    # —— 伍 八念 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>八念 · 冢间怖畏的急救包</h2>
    <span class="meta">二十五目 + 四回合 · 约{chars(i_t36, i_volend + 1)}千字</span></div>
    <p class="lead">【经】八念八字，【论】先答「为何九相后次第说八念」：冢间修不净观生怖、恶魔来恐——佛举<b>帝释阵中念七宝幢</b>为喻；再答后五念云何除怖（<b>念他功德难，自念己事易</b>）。继而广释念佛：如来十号逐个销解，佛出生三十二相、雷电霹雳不闻、日出三昧三则故事，戒定慧解脱解脱知见<b>五众具足</b>，收于「念佛一切智大慈悲」。</p>''')
    emit_range(i_t36, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 八背舍', CHAIN1), ('sec-2', '贰 八胜处', CHAIN2),
                             ('sec-3', '叁 十一切处·九次第定', CHAIN3), ('sec-4', '肆 九相', CHAIN4),
                             ('sec-5', '伍 八念·念佛', CHAIN5)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷二十一已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十一）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 21  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十一</b>（八背舍·九相·八念）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷十七讲了禅波罗蜜的原理与次第，本卷回到初品名相段，给出一组具体的禅定「工具清单」：<b>八背舍、八胜处、十一切处、九次第定</b>（自注「声闻法中略说」），随后是实修担纲的两大法门——<b>九相</b>（不净观）与<b>八念</b>（除怖）。下一卷续讲八念之余。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：一条进阶线 + 一套急救包</h3>
    <p>背舍→胜处→一切处，是<b>初行、中行、久行</b>的进阶线（幻主喻、健人乘马喻、转轮王喻）。九相是尸林九连拍，对治七种染着各有配伍；八念是冢间修行的<b>心理急救包</b>——怖畏起时念佛念法念僧，乃至自念己事。念佛一节逐个销解如来十号，兼及佛出生故事。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替处有分隔条，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹八背舍（15 分钟，抓「三事一义」进阶线与实观/得解观之辩）→ ② 贰叁速读（10 分钟）→ ③ 肆九相精读（25 分钟，九相连观 + 缚贼斩杀之辩）→ ④ 伍八念（20 分钟，念佛十号与三则佛传故事）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">背舍→胜处→一切处</div><div class="sub">三事一义，转变有三名</div><div class="tap">点击展开</div></div>
    <div class="back">同一套观法，功力深浅三名：背舍是初行者、胜处是中行、一切处是久行。背舍背五欲离着心；胜处能胜烦恼贼（少能多多能少）；一切处遍满十方虚空——幻主喻、健人乘马喻、转轮王喻层层递进。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">九相如缚贼，十想如斩杀</div><div class="sub">因与果 · 外门与内门</div><div class="tap">点击展开</div></div>
    <div class="back">九相遮未得禅定时被淫欲覆盖的心，十想能除灭三毒；九相为因、十想为果；九相外门、十想内门——经言「二为甘露门：不净门，安那般那门」。九相终开身念处门，连环至涅槃城门。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">念他功德难，自念己事易</div><div class="sub">八念除怖的要诀</div><div class="tap">点击展开</div></div>
    <div class="back">冢间修不净观，自见屎尿囊生惊怖、恶魔来恐——佛次第说八念。如帝释阵中教诸天念七宝幢；后五念（戒施天息死）自念己事：我有净戒布施，命终不畏恶道。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="无想定是邪见人直入定中谓是涅槃，从定起时还生悔心、堕在邪见，故非背舍；灭受想背舍是圣人厌患散乱心入定休息，似涅槃法着身中得，故名身证。"><b>问一</b>外道无想定何以不名背舍？灭受想定却名「身证」？</div>
  <div class="qz" data-a="九相为遮未得禅定、为淫欲所覆故；十想能除灭淫欲等三毒。九相如缚贼，十想如斩杀；九相为初学，十想为成就；九相为因，十想为果。"><b>问二</b>九相与十想有何区别？「缚贼」与「斩杀」之喻怎么讲？</div>
  <div class="qz" data-a="阿兰若冢间修九相、内外不净观，厌患其身自随懎然惊怖，恶魔复作恶事来恐怖——佛次第说八念；如帝释与阿修罗大战时教诸天念七宝幢，恐怖即灭。"><b>问三</b>修不净观的比丘在冢间害怕了，佛开的「药方」是什么？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十二</b>　八念之余：念法（巧出·二谛不相违·离二边）、念僧、念戒、念舍、念天、念息、念死——后七念逐一广释，念佛名号的功德义理在本卷继续展开。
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
<div class="credits">生成自 split/21.md 双语对勘版与 split/21.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十一（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d21-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d21-trans')}catch(e){}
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
<title>大智度论 · 卷二十一 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十一：纸面排印风 ============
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
/* 经→论交替（本卷【经】/【论】交替型） */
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
  <h1>大智度论<span class="vol">卷第二十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">八背舍 — 八胜处 — 十一切处·九次第定 — 九相不净观 — 八念除怖 — 念佛十号</div>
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
