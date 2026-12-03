#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 问答体古文教学页（《大智度论》卷四）

用法（无参可跑，路径固定）：
    python3 study/build_4.py

数据：
    split/4.md        古文/白话逐段对照（730 行）
    split/4.notes.md  ①—㊸ 词语注释（43 条）
输出：
    study/4.html      单文件自包含教学页

卷四 · 大智度初品中菩萨释论第八：经文只有一句「复有菩萨摩诃萨」，
本卷为其展开近万字的论释——
  壹 列众六问（菩萨为何殿后）→ 贰 释名「菩提萨埵」→
  叁 声闻论义（三阿僧祇劫·种相业）→ 肆 六度满相本生（尸毗王等）→
  伍 下生人间（兜率·四观·正慧入胎）→ 陆 三十二相谱 →
  柒 大破执（摩诃衍人驳迦旃延尼子弟子辈）。
48 问曰（全书最密），31 复次，14 譬如；结构为「先立（叁—陆）后破（柒）」。
"""
import re, os, html

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '4'
SRC = os.path.join(BASE, 'split', f'{VOL}.md')
NOTES = os.path.join(BASE, 'split', f'{VOL}.notes.md')
OUT = os.path.join(BASE, 'study', f'{VOL}.html')

# ---------------- 1. 解析正文块 ----------------
def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段"""
    pieces = [p for p in re.split(r'(?=(?:问曰：|答曰：))', orig) if p]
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
#
# —— 链一（章贰）：「菩提萨埵」八重名义 ——
CHAIN_MING = [
    ('菩提·萨埵初释', '答曰：“菩提”名诸佛道',
     '菩提＝诸佛道，萨埵＝众生或大心——求佛道功德之心不可断破，如金刚山。'),
    ('萨·埵字源再释', '复次，称赞好法名为',
     '萨＝称赞好法，埵＝好法体相；自利利他、度一切众生，故为贤圣所赞。'),
    ('为众生脱老死', '复次，如是人为一切众生',
     '为一切众生脱生老死故索佛道；三道皆名菩提，唯佛功德中之菩提称「菩提」。'),
    ('三事立名', '答曰：有大誓愿',
     '大誓愿、心不可动、精进不退——三事具足，名菩提萨埵。'),
    ('初发心即菩萨', '复次，有人言：“初发心作愿',
     '自发愿「我当作佛度一切众生」起即名菩萨——偈云「已过诸世间，应受世供养」。'),
    ('退与不退两种', '是菩提萨埵有两种',
     '鞞跋致（退）与阿鞞跋致（不退）；不退者是实菩萨，如得道者名实僧。'),
    ('不退相：佛自说', '问曰：云何知是菩萨鞞跋致',
     '《般若·阿鞞跋致品》中佛自说退与不退之相。'),
    ('一法·二法·三法', '复次，若菩萨一法得好修',
     '一法：常一心集诸善法；二法：知空而念不舍众生；三法：金刚愿、彻骨悲、般舟三昧。'),
]

# —— 链二（章叁·种相业）：三十二相业的六重限定 ——
CHAIN_ZHONG = [
    ('种处', '答曰：欲界中',
     '欲界非色无色界；五道中人道；四洲中阎浮提；男子身；佛出世时；缘佛身——六重收窄。'),
    ('种业', '答曰：意业种',
     '身口意三业中唯意业种——意业利故。'),
    ('种识', '答曰：是意识',
     '六识中意识种非五识——五识不能分别。'),
    ('初相', '答曰：有人言：“足安立相先种',
     '足安立先种？绀青眼先种？——论主断之：相因缘和合时便是初种。'),
    ('思数', '答曰：三十二思种三十二相',
     '三十二思各一种一相——一一相百福德庄严。'),
    ('福量·六家异说', '答曰：有人言：“有业报转轮圣王',
     '一福几何？转轮王四天下自在／帝释／他化自在王／除补处菩萨之福／劫尽世界立／治盲救死——乃至唯佛能知。'),
]

# —— 链三（章肆）：六度各有满相 ——
CHAIN_DU = [
    ('檀满·割肉贸鸽', '问曰：檀波罗蜜云何满',
     '一切能施乃至身施心无所惜——尸毗王本生：鹰逐鸽入腋，割肉对鸽，肉尽身复。'),
    ('尸罗满·宁死不妄语', '问曰：尸罗波罗蜜云何满',
     '不惜身命护持净戒——须陀须摩王本生：七日放还，布施讫赴死，实语偈感鬼王。'),
    ('羼提满·截体不动', '问曰：羼提波罗蜜云何满',
     '骂捶割剥支解夺命心不起瞋——羼提仙人为迦梨王截手足耳鼻，心坚不动。'),
    ('毗梨耶满·誓抒大海', '问曰：毗梨耶波罗蜜云何满',
     '大施菩萨以一身誓抒大海令尽；亦如赞弗沙佛七日七夜翘一脚不眴。'),
    ('禅满·鸟髻不动', '问曰：禅波罗蜜云何满',
     '一切外道禅定中得自在；尚阇梨仙人无出入息，鸟于螺髻生子，不动至鸟去。'),
    ('般若满·分地为七', '问曰：般若波罗蜜云何满',
     '劬嫔陀大臣分阎浮提大地城郭聚落作七分——般若分别如是。'),
]

# —— 链四（章柒·逐条破）：摩诃衍人一条对一条 ——
CHAIN_PO = [
    ('破「种处限定」', '复次，说是三十二相业因缘',
     '色界梵王常请转法轮、娑伽度龙王十住、罗睺阿修罗亦大菩萨——余道余洲何故不种？'),
    ('破「一思种一相」', '复次，汝言：“一思种一相',
     '心一弹指六十生灭，一心中不住——如重物须多人担，百大心思和合方种一相。'),
    ('破「弥勒弟子说」', '何以故言“释迦文尼菩萨心未纯淑',
     '是语何处说？三藏摩诃衍中皆无——但阿波陀那经不说、汝所不知耳，此言自出汝心。'),
    ('破「割肉即檀满」', '汝言菩萨一切物能施',
     '财施为下、身施为中、心不着为上——赞中施为满已失；进而答三轮体空方名具足。'),
    ('破「分地即般若满」', '如是乃至般若波罗蜜',
     '分地为七是算数法，如大海一二渧；实般若三世诸佛母，无来去，如幻如响如水中月。'),
    ('破「八种时」', '汝言四种观',
     '佛法不待时，如好药服时便差；师子鼓音王佛时人寿十万岁——过八万岁佛不出世？'),
]

ALL_CHAINS = CHAIN_MING + CHAIN_ZHONG + CHAIN_DU + CHAIN_PO

# —— 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), …]；组终于 end 锚点 ——
ROUND_GROUPS = [
    ('列众之辩', [
        ('问曰：若从上数', '何以殿后？',
         '答：菩萨虽应次佛，以烦恼未尽故先说阿罗汉；更开现示／秘密二法——秘密中菩萨得无生法忍，烦恼已断。'),
        ('问曰：在阿罗汉后可尔', '何以在白衣后？',
         '答：四众虽漏未尽而「尽在不久」，通名声闻众；如比丘尼应次比丘，而以仪法不便居沙弥后。'),
        ('问曰：声闻经中但说四众', '声闻经何故无菩萨众？',
         '答：有二种道——声闻道与菩提萨埵道；故声闻经首唯列比丘，不说与菩萨俱。'),
        ('问曰：诸菩萨二种', '已摄四众，何须别说？',
         '答：菩萨必堕四众中，有四众不堕菩萨中——无「我当作佛」心者不堕；《波罗延》偈证菩萨已出众生数。'),
        ('问曰：何以故大乘经初', '大乘经首何故两众并说？',
         '答：欲辩二乘义——狭小／广大、自利／益一切、唯众生空／二空；末以二十二行赞偈颂大乘。'),
        ('问曰：如声闻经初但说比丘众', '何以不唯说菩萨众？',
         '答：摩诃衍广大，诸乘诸道皆入其中；譬如大海受众流、恒河不受大海——牛迹水岂容大海。'),
    ], '问曰：何等名'),
    ('三劫之辩', [
        ('问曰：云何失', '错在哪里？',
         '答：三劫中头目髓脑布施心无有悔，阿罗汉辟支佛所不能及；大萨陀婆渡海自沉、燃灯佛所已受记——岂非大失！'),
        ('迦旃延尼子弟子辈言：“三阿僧祇劫中未有佛相', '无佛相，云何知菩萨？',
         '摩诃衍人：受记为佛、上升虚空、见十方佛即是大相；三十二相转轮圣王亦有、天魔亦能化——难陀三十相，何足重？'),
        ('迦旃延尼子弟子辈言：“虽佛口三藏中不说', '「义理应尔」？',
         '答：阿遮罗菩萨初发心即知作佛；《首楞严三昧》明四种受记；佛言「无量阿僧祇劫作功德」——三劫有量有限。'),
        ('问曰：摩诃衍中虽有此语', '「不能都信」',
         '答：是为大失！是佛真法、佛口所说；汝从摩诃衍中出生，云何言不能都信？'),
    ], '复次，摩诃衍论议'),
    ('十方佛之辩', [
        ('问曰：摩诃衍经有此事', '我法中无十方佛',
         '答：十方世界有老病死诸苦恼，佛应出其国；多病人应有多药师——《长阿含》毗沙门偈先礼三世佛、别归命释迦，即证现在有余佛。'),
        ('问曰：佛口说“一世间无一时二佛出', '一世界无二佛？',
         '答：佛说一「三千大千世界」无二佛出，非谓十方无佛；且一佛不能度尽一切——如烛尽火灭，应有余佛。'),
        ('问曰：如经中说：无量岁中佛时时出', '佛如昙花难值？',
         '答：为一「大千世界」中佛难值，非十方皆难；罪人堕恶道、无量劫不闻佛名，故说「佛出世难」。'),
        ('问曰：若现在十方多有诸佛菩萨', '何不来度众生？',
         '答：非佛不来度——众生罪垢深厚，无「见佛功德」故不见；如龙王随愿雨众雨，罪福各如本行所受。'),
        ('问曰：若自有福德、自有智慧', '自有福智，何须佛度？',
         '答：福智从佛因缘出——如虽有目、日不出则不见；二因二缘生于正见，终从佛得度。'),
    ], '如是等种种'),
]

# 他宗问难（末章为迦旃延尼子弟子辈所发，虚线边标出）
NANnan = {
    '问曰：摩诃衍中虽有此语',
    '问曰：菩萨为一切众生为父母',
    '问曰：虽菩萨怜愍众生诸佛不待时',
    '问曰：摩诃衍经有此事',
    '问曰：佛口说“一世间无一时二佛出',
    '问曰：如经中说：无量岁中佛时时出',
    '问曰：若现在十方多有诸佛菩萨',
    '问曰：若自有福德、自有智慧',
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）——「缘」声部
STORIES = [
    ('如经中言：“过去久远，有佛名弗沙', '超越九劫'),          # 弗沙佛一偈赞，超九劫
    ('答曰：一切能施', '各还天上'),                            # 尸毗王割肉贸鸽
    ('答曰：不惜身命', '如是等种种本生中相'),                  # 须陀须摩王宁死不妄语
]

CUES = ()

# 手工升级为问卡的节内之问（回合首块以问曰起头者自动成卡，不在此列）
QCARD_ANCHORS = [
    '问曰：何时种三十二相业因缘',
    '问曰：几时名',
    '问曰：菩萨几时能种三十二相',
    '问曰：若释迦牟尼菩萨聪明多识',
    '问曰：释迦牟尼菩萨，何以心未纯淑',
    '问曰：菩萨何以生兜率天上',
    '问曰：何以故，一切菩萨末后身从天上来',
    '问曰：一切人以垢心有相续入母胎',
    '问曰：何以故不能',
    '问曰：若菩萨得阿耨多罗三藐三菩提时',
    '问曰：转轮圣王有三十二相',
    '问曰：菩萨何以故以相严身',
    '问曰：得何功德故名为佛',
    '问曰：何以故未得佛道名为菩萨',
]

# 逐段领读注（锚点 → 一句形状/结论预告）；链条块的领写在各链 lead 中
LEADS = {
    '佛法有二种':
        '现示／秘密二法：现示中阿罗汉烦恼尽无余、是福田故先列；秘密中菩萨得无生法忍、烦恼已断、具六神通。',
    '以是故声闻法中':
        '举证：声闻经首唯列比丘——波罗柰五比丘、伽耶千比丘、舍婆提五百比丘，皆不说「与菩萨俱」。',
    '“得此大乘人':
        '二十二行赞偈：得此大乘人，头目可施如草木、护戒如牦牛爱尾、割身视如断草、精进如抒海——「大慈悲为轴，智慧为两轮」的大车。',
    '“必当作佛':
        '迦旃延尼子系的菩萨定义一束：必当作佛；从智慧生；发阿鞞跋致心已来；离五法得五法；种三十二相业已来。',
    '答曰：天人中能知算数者':
        '数阶：一二→四→九→百→千→万→亿→那由他→频婆→迦他——数到数不动，过迦他即名阿僧祇。',
    '如是数三阿僧祇':
        '三劫渐知作佛：初一劫不自知，第二劫知而不称，第三劫了了自知、口自宣说——如算数至百还从一起。',
    '释迦文佛从过去释迦文佛':
        '释迦菩萨三劫履历：初劫释迦文佛至剌那尸弃佛（永离女身）；二劫燃灯佛（布发掩泥、授记释迦牟尼）；三劫至毗婆尸佛。',
    '如经中言：“过去久远，有佛名弗沙':
        '本生：弗沙佛观释迦心未熟而弟子熟，上雪山入火定宝窟；释迦菩萨作外道仙人采药见之，翘一脚、七日一偈——超九劫。',
    '从鞞婆尸佛至迦叶佛':
        '九十一劫种相业竟、六波罗蜜亦满——以下六问六答，每度配一则本生为「满相」。',
    '答曰：一切能施':
        '全卷最长本生「割肉贸鸽」开场：帝释寿尽求一切智人不得，与毗首羯磨化鹰鸽往试尸毗王。',
    '如是思惟已，呼人持刀':
        '割股对鸽，鸽重肉轻；两股、两腓、两臗、两乳、项脊俱尽——秤杆始终压不平。',
    '以手攀称，尔时，菩萨肉尽筋断':
        '肉尽筋断、欲上而堕——菩萨自责：「此苦于十六分犹不及地狱之一」。',
    '帝释语人王言':
        '「谁当信汝？」——菩萨以实誓答：割肉血流、不瞋不恼、一心不闷者，身即平复；言讫身复如本。',
    '答曰：不惜身命':
        '本生「宁死不妄语」：鹿足王掳王置九十九王间，放还七日；王布施婆罗门讫，辞国赴死。',
    '如是思惟已，王即发去':
        '赴死践约；鹿足叹「汝是大人」，闻实语之赞信心清净——九十九王并皆放还。',
    '是菩萨六波罗蜜满':
        '六度满竟，于迦叶佛所作弟子、持净戒——上生兜率天，转入「下生人间」。',
    '复次，下地中结使厚浊':
        '兜率居中之义：下地结使厚浊、上地结使利，兜率不厚不利；寿与佛出时会；佛常居中道。',
    '以四种观人间':
        '下生前四观：观时（八种人寿）、观土地（中国）、观种姓（刹利／婆罗门）、观生处（唯摩耶夫人能怀）。',
    '中阴中住则知中阴住':
        '正慧入胎：中阴→歌罗罗（七日）→頞浮陀（二七）→伽那（三七）→五疱——五位忆念不失。',
    '复次，余人在中阴住时':
        '凡人入胎，男则于母染、于父瞋；菩萨了知父母长养我身、依之得菩提——净心相续入胎。',
    '是菩萨满十月':
        '满十月出胎行七步：「是我末后身」——示相师，三十二相长卷由此展开。',
    '诸相师言':
        '相师开列三十二大人相，从足安平立到眉间白毫——谱中穿插三问：轮相何以非天工能作、阴藏相何缘得见、金色较量至何极。',
    '三者、长指相':
        '第三至第十相：长指、足跟广平、缦网、柔软、趺高满、伊泥延膊、手摩膝、阴藏。',
    '十一者、身广长等相':
        '第十一至第十四相：身广长等、毛上向、一孔一毛、金色——金色下接一场十二级较量。',
    '答曰：若铁在金边则不现':
        '金色较量链：铁→今金→佛世金→阎浮那金→金沙→金山→须弥→三十三天→焰摩→兜率→化乐→他化自在——皆不现于菩萨身色。',
    '十五者、丈光相':
        '第十五至第二十相：丈光、细薄皮、七处隆满、腋下满、上身如师子、大直身。',
    '二十一者、肩圆好相':
        '第二十一至第二十六相：肩圆好、四十齿、齿齐、牙白、师子颊、味中得上味。',
    '有人言：佛以食着口中':
        '上味二解：一切食中本有最上味之因；或咽喉两处流注甘露、和合诸味。',
    '二十七者、大舌相':
        '第二十七至第三十二相：大舌、梵声五种、真青眼、牛眼睫、顶髻、白毛——相谱收束。',
    '复次，有人言：“阿耨多罗三藐三菩提住是身中':
        '娶豪贵女喻：欲娶其女，先庄严房室；菩提亦遣智慧使告菩萨——「先修相好自庄严，然后我当住汝身中」。',
    '是时菩萨渐渐长大':
        '一句浓缩佛传：见老病死→夜半出家→六年苦行→食乳糜→菩提树下破万八千亿魔→成等正觉。',
    '声闻法中，摩诃迦旃延尼子弟子辈':
        '转捩点：以上是声闻论师的一家菩萨义——下一章，摩诃衍人全面破斥。',
    '摩诃衍人言：是迦旃延尼子弟子辈':
        '总斥开场：不诵不读摩诃衍经、非大菩萨，自以利根智于佛法中作论议——如少力人跳小沟尚不能，何况大河。',
    '复次，摩诃衍论议':
        '转入逐条破：种处、一思、弥勒说、檀满、般若满、四观——左侧六轨，一条对一条。',
    '汝等声闻法':
        '以子之矛：你们自家的《长阿含》里，毗沙门王先稽首「去、来、现在诸佛」，又别归命释迦文佛——现在有余佛。',
    '如是等种种':
        '结归本论：违错众多、不遑广破——「欲作般若波罗蜜论议故，不能复广论余事」。',
}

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
    t = re.sub(r'(问曰：)', r'<span class="mk mk-q">\1</span>', t)
    t = re.sub(r'(答曰：)', r'<span class="mk mk-a">\1</span>', t)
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
    vtag = '问难' if is_nan else VOICE[voice]   # 他宗问难：章作「问难」（design-system §2）
    kind = ' nan' if is_nan else ''
    chain_attr, rail = '', ''
    if chain_no:
        chain_attr = f' id="ch-{chain_no}"'
        rail = (f'<span class="rail" title="因缘 {chain_no}/{len(ALL_CHAINS)} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has_trans}"{chain_attr}>'
            f'{rail}<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard_html(b):
    """小问卡：与大问卡同族样式的细粒度问题卡（他宗问难按 NANnan 标「问难」）"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    # 「问曰：……？答曰：」独立成行的残留：切分后产生的孤立「答曰：」块并回下一段首，
    # 免得答案正文脱去「答」声部（卷四有八处：两处并回偈颂，六处并回答案正文）。
    fixed, k = [], 0
    while k < len(blocks):
        b = blocks[k]
        if b['orig'].strip() == '答曰：' and k + 1 < len(blocks) \
                and not blocks[k + 1]['orig'].startswith('问曰：'):
            nx = blocks[k + 1]
            fixed.append({'orig': '答曰：' + nx['orig'],
                          'trans': (b['trans'] + nx['trans']).strip()})
            k += 2
        else:
            fixed.append(b); k += 1
    blocks = fixed

    TERMS = parse_notes()
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'

    i_lemma_title = find(blocks, '大智度初品中菩萨释论第八')
    i_jing_tx     = find(blocks, '复有菩萨摩诃萨')
    i_bigq2       = find(blocks, '问曰：何等名')

    chain_map, n = {}, 0
    for lab, anc, lead in ALL_CHAINS:
        n += 1
        chain_map[find(blocks, anc)] = (n, lab, lead)

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for kk, (a, lab, lead) in enumerate(rounds):
            s = starts[kk]
            en = starts[kk + 1] if kk + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, kk + 1))

    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    lead_map = {find(blocks, a): t for a, t in LEADS.items()}

    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    def voice_of(i, b):
        o = b['orig']
        if i in story_set: return 'story'
        if o == '佛': return 'cue'   # 「佛答曰：」切分残留的说话人短块，作对话引文居中
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    def wc(s, e):
        return sum(len(blocks[j]['orig']) for j in range(s, e + 1))

    H = []

    def emit_range(s, e):
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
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
            if o.startswith('【经】') or o.startswith('【论】'):
                continue
            if o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_lemma_title:
                H.append(f'<div class="caption">{o}</div>')
                continue
            if i == i_jing_tx:
                continue
            if o.strip() == '大智度论卷第四':
                H.append('<div class="caption">—— 大智度论卷第四 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b))
                continue
            v = voice_of(i, b)
            no, lab, note = chain_map.get(i, (None, None, ''))
            if not note:
                note = lead_map.get(i, '')
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    # —— 壹 菩萨为何殿后 · 列众六问 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>菩萨为何殿后 · 列众六问</h2>
    <span class="meta">六问连环 · 约{wc(6, 29) // 100 * 100}字</span></div>
    <p class="lead">经文至此只念了六个字「复有菩萨摩诃萨」，而在这句之前，比丘四众已经列队完毕。菩萨智慧超胜阿罗汉，为什么名单上反而垫底？六个问题首尾相咬——从排序一路问到「大乘经为什么两众并说」，这是本卷的开幕式。</p>''')
    emit_range(0, 5)
    H.append('<div class="lemma-card"><span class="lk">经文</span>'
             '<p class="orig">' + termify('复有菩萨摩诃萨①。', TERMS) + '</p>'
             '<p class="trans">还有诸位大菩萨（菩萨摩诃萨）。</p></div>')
    emit_range(6, 29)
    H.append('</section>')

    # —— 贰 释名「菩提萨埵」 ——
    q2 = blocks[i_bigq2]
    q2txt = q2['orig'].replace('问曰：', '', 1)
    q2tr = q2['trans'].replace('问：', '', 1) if q2['trans'] else ''
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>释名「菩提萨埵」</h2>
    <span class="meta">八重名义 · 约{wc(31, 43) // 100 * 100}字</span></div>
    <p class="lead">「菩萨」是「菩提萨埵」的缩称：菩提是诸佛之道，萨埵是众生、是大心。得名要具三事——大誓愿、心不可动、精进不退；从初发心到金刚三昧，皆名菩萨。八重名义铺开一张「菩萨」的名片。</p>
    <div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(q2txt), TERMS)}</p>
    <p class="trans">{html.escape(q2tr)}</p></div>''')
    H.append('<div class="chain-note">以下八重名义，即「菩提萨埵」的展开</div>')
    emit_range(31, 43)
    H.append('</section>')

    # —— 叁 声闻论义：三大阿僧祇劫与三十二相业 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>声闻论义 · 三大阿僧祇劫与三十二相业</h2>
    <span class="meta">先立 · 约{wc(44, 73) // 100 * 100}字</span></div>
    <p class="lead">从本节起，龙树转述迦旃延尼子弟子辈（说一切有部论师）的菩萨观：过三阿僧祇劫才能种三十二相业；种处、种业、种识层层限定；一福之量有六家异说——请注意，这是「先立」，卷末第七章将全面「后破」。</p>''')
    H.append('<div class="subsec" id="sub-31"><div class="sub-head">阿毗昙师的菩萨定义</div>'
             '<p class="lead">论主先摆出对方的定义表：自觉觉他、必当作佛、从智慧生、离五法得五法、种三十二相业已来——这是后文一切争论的靶子。</p>')
    emit_range(44, 45)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-32"><div class="sub-head">阿僧祇数法 · 三劫渐知</div>'
             '<p class="lead">阿僧祇是多大的数？三劫之中菩萨自知作佛之相如何渐次显了？释迦菩萨的三劫履历——燃灯佛授记正在第二劫之末。</p>')
    emit_range(46, 51)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-33"><div class="sub-head">种相业的六重限定</div>'
             '<p class="lead">三十二相之业怎么种？一问一答的教理问答：种处、种业、种识、初相、思数、福量——福量一问引出六家异说。</p>')
    H.append('<div class="chain-note">六重限定，一问一轨</div>')
    emit_range(52, 64)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-34"><div class="sub-head">九十一劫 · 弗沙佛缘</div>'
             '<p class="lead">极迟百劫、极疾九十一劫——释迦菩萨以九十一劫办三十二相，关键一跃在弗沙佛前一偈赞：超九劫。</p>')
    emit_range(65, 73)
    H.append('</div>')
    H.append('</section>')

    # —— 肆 六波罗蜜满 · 本生群 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>六波罗蜜满 · 本生群</h2>
    <span class="meta">六度 · 两则长本生 · 约{wc(74, 122) // 100 * 100}字</span></div>
    <p class="lead">声闻论师为六度各配一则「满相」本生：尸毗王割肉贸鸽（檀）、须陀须摩王宁死不妄语（尸罗）、羼提仙人截体不动（羼提）、大施菩萨誓抒大海（毗梨耶）、尚阇梨鸟髻不动（禅）、劬嫔陀分地为七（般若）。前两则是全卷叙事的高潮。</p>''')
    emit_range(74, 74)
    H.append('<div class="chain-note">六问六答，六度各有满相</div>')
    emit_range(75, 122)
    H.append('</section>')

    # —— 伍 下生人间 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>下生人间 · 兜率天与正慧入胎</h2>
    <span class="meta">兜率 · 四观 · 入胎 · 约{wc(123, 133) // 100 * 100}字</span></div>
    <p class="lead">六度既满，菩萨上生兜率天；观时、观土、观种姓、观生处，而后正慧入胎——中阴、歌罗罗、頞浮陀、伽那、五疱，五位忆念不失。本节是佛传的「前传」。</p>''')
    H.append('<div class="subsec" id="sub-51"><div class="sub-head">何以生兜率天</div>'
             '<p class="lead">不在上生、不在下生——兜率居中：结使不厚不利、寿与佛出时会、佛常居中道。</p>')
    emit_range(123, 125)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-52"><div class="sub-head">四种观人间</div>'
             '<p class="lead">下生前四观：时、土地、种姓、生处——人寿百岁佛出时到，唯迦毗罗卫净饭王后能怀菩萨。</p>')
    emit_range(126, 126)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-53"><div class="sub-head">从天上来 · 正慧入胎</div>'
             '<p class="lead">末后身何以从天上来？凡人垢心入胎，菩萨云何正慧入胎——五位忆念不失、无染无瞋。</p>')
    emit_range(127, 133)
    H.append('</div>')
    H.append('</section>')

    # —— 陆 三十二相 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>三十二相 · 佛身的庄严</h2>
    <span class="meta">相谱 · 约{wc(134, 163) // 100 * 100}字</span></div>
    <p class="lead">从足下安平立到眉间白毫，三十二大人相逐一列谱，谱中穿插三问；相与转轮圣王之别有七事；何以不多不少、何以以相严身——最后收束于「得尽智无生智故名为佛」。读相谱不必强记，看领读即可。</p>''')
    H.append('<div class="subsec" id="sub-61"><div class="sub-head">相谱：三十二相</div>'
             '<p class="lead">相师开列三十二大人相；谱中三问：轮相何以非天工能作、阴藏相何缘得见、金色较量至何极。</p>')
    emit_range(134, 147)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-62"><div class="sub-head">相之四问</div>'
             '<p class="lead">相与转轮圣王何别（七事胜）？何名「相」（易知故）？何故不多不少（端正不乱）？何以以相严身（娶豪贵女喻）？</p>')
    emit_range(148, 156)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-63"><div class="sub-head">成佛得名</div>'
             '<p class="lead">得尽智、无生智故名为佛；已作王不复名王子——菩萨得佛道更名佛。收束一句「声闻法中说菩萨相义如是」，正是转捩点。</p>')
    emit_range(157, 163)
    H.append('</div>')
    H.append('</section>')

    # —— 柒 大破执 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>大破执 · 摩诃衍 vs 迦旃延尼子</h2>
    <span class="meta">后破 · 三幕 · 约{wc(164, 207) // 100 * 100}字</span></div>
    <p class="lead">压轴大戏：摩诃衍人登台，斥声闻论师如「少力人跳小渠」。三幕连环——三劫之辩、逐条破、十方佛之辩：燃灯授记岂非菩萨？初发心即知作佛；分地为七如海一滴；十方世界皆应有佛。破到尽处，收归般若。</p>''')
    emit_range(164, 164)
    H.append('<div class="subsec" id="sub-71"><div class="sub-head">第一幕 · 三劫之辩</div>'
             '<p class="lead">摩诃衍人先立靶再放箭：大萨陀婆施身、燃灯授记——「尔时未是菩萨」岂非大失？四轮攻防。</p>')
    emit_range(165, 177)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-72"><div class="sub-head">第二幕 · 逐条破</div>'
             '<p class="lead">不再对话，改为清单式驳斥：种处、一思、弥勒说、檀满、般若满、八种时——六条对六条，条条指着前文所立。</p>')
    emit_range(178, 178)
    H.append('<div class="chain-note">以下六条，一条对一条</div>')
    emit_range(179, 189)
    H.append('</div>')
    H.append('<div class="subsec" id="sub-73"><div class="sub-head">第三幕 · 十方佛之辩</div>'
             '<p class="lead">我法中无十方佛？一世界无二佛？佛如昙花难值？何以来度我？自有福智何须佛度？——五问五答，收归于「从佛得度」。</p>')
    emit_range(190, 207)
    H.append('</div>')
    H.append('</section>')

    # —— 卷尾 ——
    emit_range(len(blocks) - 1, len(blocks) - 1)

    H.append(OUTRO_HTML)

    def ol_chain(items, start):
        return ''.join(f'<a class="ol-ch" href="#ch-{start + i}">{start + i}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(items))
    g_ming = ol_chain(CHAIN_MING, 1)
    g_zhong = ol_chain(CHAIN_ZHONG, len(CHAIN_MING) + 1)
    g_du = ol_chain(CHAIN_DU, len(CHAIN_MING) + len(CHAIN_ZHONG) + 1)
    g_po = ol_chain(CHAIN_PO, len(CHAIN_MING) + len(CHAIN_ZHONG) + len(CHAIN_DU) + 1)
    H.append(FOOT_HTML.replace('OL_MING', g_ming).replace('OL_ZHONG', g_zhong)
                     .replace('OL_DU', g_du).replace('OL_PO', g_po))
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷四）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 4  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷四</b>（释「菩萨摩诃萨」·三阿僧祇劫·三十二相·大破执）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷是两部书里的哪部分？</h3>
    <p>《大智度论》是龙树为《摩诃般若波罗蜜经》所作的注释。经文至此只出现了一句「复有菩萨摩诃萨」——本卷就为这六个字展开近万字：菩萨为何名列四众之后、何谓菩提萨埵、如何历三阿僧祇劫种三十二相业、六度如何圆满，最后大乘论师把声闻的菩萨义逐条破斥。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p>本卷<b>48 个「问曰」</b>，是全书问答最密的一卷。多数是龙树<b>自设</b>的引导问；末章「大破执」里则换成声闻论师（迦旃延尼子弟子辈）与摩诃衍人的真实攻防——问难以<b>虚线边</b>标出。<span class="fu-demo">复次</span>＝再补一条理由。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷两则长篇本生——尸毗王割肉贸鸽、须陀须摩王宁死不妄语——是绿色「缘」声部，可当故事读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹 列众六问（10 分钟）→ ② 贰 释名（10 分钟）→ ③ 肆 六度本生：精读尸毗王（20 分钟，叙事高潮）→ ④ 柒 大破执（25 分钟，义理高潮）。叁、陆的名相表可速读，看领读即可。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">菩萨＝菩提萨埵</div><div class="sub">大心 · 大誓愿 · 精进不退</div><div class="tap">点击展开</div></div>
    <div class="back">菩提名诸佛道，萨埵名众生或大心；三事立名，从初发心到金刚三昧皆名菩萨。有鞞跋致（退）与阿鞞跋致（不退）两种，不退者是实菩萨——如得道者是实僧。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">先立后破</div><div class="sub">三阿僧祇劫 vs 初发心即知作佛</div><div class="tap">点击展开</div></div>
    <div class="back">声闻论师：过三阿僧祇劫方种三十二相业。摩诃衍人破之：燃灯佛所已得授记、上升虚空见十方佛；阿遮罗菩萨初发心即知作佛；佛言「无量阿僧祇劫作功德」——三劫有量有限。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">般若为三世诸佛母</div><div class="sub">分地为七 · 如海一滴</div><div class="tap">点击展开</div></div>
    <div class="back">分大地作七分只是世俗算数，如大海中一二滴；实般若无来无去、如幻如响如水中月，能示一切法实相。同理：十方皆应有佛，众生不见佛是自罪垢，非佛不来。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="现示法中阿罗汉烦恼尽无余、是福田，故先列（菩萨智慧多而烦恼未尽）；又四众「尽在不久」通名声闻众，仪法不便，如比丘尼例。秘密法中菩萨实已得无生法忍、断烦恼、具六通。"><b>问一</b>菩萨智慧超胜阿罗汉，为何经首列众反在四众之后？</div>
  <div class="qz" data-a="财施为下、身施为中、三处心不着为上。菩萨虽为一切众生，而未知己身无我、取者无主、物实性不可说一异——三事心着即不清净，唯得世间福报；三事不可得亦不着，方名檀波罗蜜满（三轮体空）。"><b>问二</b>尸毗王割肉贸鸽、心不悔恨，为何摩诃衍人说这只是「中布施」？</div>
  <div class="qz" data-a="其一，燃灯佛所已受记「当得作佛名释迦牟尼」，言尔时未是菩萨岂非大失；其二，阿遮罗菩萨初发心即知作佛，《首楞严三昧》明四种受记；其三，佛言「无量阿僧祇劫作功德」——三劫有量有限。"><b>问三</b>迦旃延尼子辈说菩萨三阿僧祇劫后方知作佛，大乘如何破？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷五</b>　「菩萨」二字既释，「摩诃萨埵」的「摩诃」（大）待解：何等心名为「大心」？菩萨何以于一切众生中称「大」？——卷五续释「摩诃萨埵」。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 菩萨为何殿后</a>
  <a class="ol-sec" href="#sec-2">贰 释名「菩提萨埵」</a>
  OL_MING
  <a class="ol-sec" href="#sec-3">叁 声闻论义·三阿僧祇劫</a>
  <a class="ol-sub" href="#sub-31">· 阿毗昙师的菩萨定义</a>
  <a class="ol-sub" href="#sub-32">· 阿僧祇数法·三劫渐知</a>
  <a class="ol-sub" href="#sub-33">· 种相业的六重限定</a>
  OL_ZHONG
  <a class="ol-sub" href="#sub-34">· 九十一劫·弗沙佛缘</a>
  <a class="ol-sec" href="#sec-4">肆 六波罗蜜满·本生群</a>
  OL_DU
  <a class="ol-sec" href="#sec-5">伍 下生人间</a>
  <a class="ol-sub" href="#sub-51">· 何以生兜率天</a>
  <a class="ol-sub" href="#sub-52">· 四种观人间</a>
  <a class="ol-sub" href="#sub-53">· 从天上来·正慧入胎</a>
  <a class="ol-sec" href="#sec-6">陆 三十二相</a>
  <a class="ol-sub" href="#sub-61">· 相谱：三十二相</a>
  <a class="ol-sub" href="#sub-62">· 相之四问</a>
  <a class="ol-sub" href="#sub-63">· 成佛得名</a>
  <a class="ol-sec" href="#sec-7">柒 大破执</a>
  <a class="ol-sub" href="#sub-71">· 三劫之辩</a>
  <a class="ol-sub" href="#sub-72">· 逐条破</a>
  OL_PO
  <a class="ol-sub" href="#sub-73">· 十方佛之辩</a>
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/4.md 双语对勘版与 split/4.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷四（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d4-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d4-trans')}catch(e){}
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
<title>大智度论 · 卷四 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷四：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">菩萨为何殿后 — 菩提萨埵释名 — 三阿僧祇劫·三十二相 — 尸毗王割肉贸鸽 — 摩诃衍人大破声闻菩萨义</div>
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
