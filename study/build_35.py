#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷三十五 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_35.py split/35.md split/35.notes.md study/35.html

数据：
    split/35.md        原文＋白话逐段对照
    split/35.notes.md  ① 术语　释义……（48 条，本卷实际 48 条）
输出：
    study/35.html      单文件自包含教学页（一卷一页）

卷三十五结构（通读 split/35.md 后手工标注；【经】/【论】交替各十七次，
卷中换题「报应品第二」→「习相应品第三之一」）：
    章壹   四天王奉钵——重说因缘；欢喜之辩六回合；尸毗王试菩萨
           本生（帝释化鹰化鸽 ★）；天供定法；合四钵为一；以喜为食难
    章贰   诸天供养请转法轮——增益阿修罗减；先山六天今三千大千；
           三藏但说梵天之难
    章叁   善男子善女人愿为眷属——总相别相；二根无根之难；善人相；
           龙王宫三珠 ★、须摩提买花、妙光琉璃珠、德主太子与喜德女 ★
    章肆   童真行·三种菩萨·幻师喻——五欲触为第一；释迦四门游观；
           幻喻之辩（何以不以梦化）；毁訾五欲四相
    章伍   行般若：但有名·不见不着（本卷义理核心）——行般若之辩
           九回合：何以重问／广赞不可／不见云何行／入不见出则见／
           非法常空般若力故空／先破我／不见行不行／菩萨字性空／
           不着何不入涅槃
    章陆   但有字·十六种我（习相应品之一）——法空众生空杂说；
           十六种我名义；是名为神求之不可得；生空故法空
    章柒   菩萨智慧胜二乘——二因缘（空不见空·度脱众生）；出狱喻；
           满阎浮提舍利弗目连假喻；迦陵毗伽·轮王太子二喻
    章捌   一日智慧·无生性空之辩——舍利弗难诸智无差别；问体性
           非势力；缘灭谛故无生；众川入海一味·愚痴实相即智慧
    章玖   四种论·反问论——必定·分别·反问·置论四答法；无畏太子
           瓦石喻；色常耶无常耶；十四难置论；道慧度生次第
    章拾   反问三连·萤火虫·日出——三反问收于「本不发愿度一切
           众生」；萤火虫不及于日；日出光明遍照

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；重复标记用 find_from「自某块起
向后」查找；回合组止点若落【经】分组标记处用「JING@锚点」语法。
标注取舍（宁保守）：
  · 四大本生（尸毗王、龙王三珠、须摩提·妙光、德主喜德女）标「缘」，
    其中喜德女对话两段按「对」声部；无畏太子瓦石喻嵌在四种论定义中，
    保守不标「缘」；
  · 他宗问难判定：引摩诃衍「以喜为食」之难、引三藏「但说梵天」之难、
    「非法常空般若力故空」、「若不见云何得行」、「智慧愚痴无有别异」
    ——五处标「问难」；其余多为论主设问或舍利弗代问。
"""
import re, os, html, sys

if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    # 默认路径 fallback（与卷三十一/三十二同款，供 apply_fix.py 无参调用）
    _here = os.path.dirname(os.path.abspath(__file__))
    _base = os.path.dirname(_here)
    SRC   = os.path.join(_base, 'split', '35.md')
    NOTES = os.path.join(_base, 'split', '35.notes.md')
    OUT   = os.path.join(_base, 'study', '35.html')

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

# ---------------- 2. 语义标注层 ◆ 卷三十五（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：四天王奉钵（10 目）——
CHAIN1 = [
    ('问：前品已具，何以重说', '问曰：前品说已具',
     '答：事未具足闻者无厌；初品赞般若力今赞行者功德；安慰劝进言果报终不虚；般若二种果——成佛度生与世间福报。'),
    ('问：诸天世人何缘欢喜', '问曰：菩萨增益六波罗蜜',
     '答：诸天因十善四禅四无量故生，皆由佛菩萨故有——佛出世增益天众、减损阿修罗。'),
    ('尸毗王试菩萨：鱼子庵罗华 ★', '如释提桓因',   # 角标⑧紧随其后，锚点截于角标前（skill §5 坑位）
     '帝释命终怖畏求佛不得——化鹰化鸽试尸毗王：割肉至举身上称，地大震动；鱼子、庵罗树华、发心菩萨三事因多果少。'),
    ('复次：凡夫尚欢喜，何况诸天', '复次，凡夫人肉眼',
     '凡夫肉眼苦身求财，闻菩萨成佛不久犹尚欢喜，何况诸天。'),
    ('问：上诸天无患，何以欢喜', '问曰：四天王天、三十三天',
     '答：无佛出世生上界者少、五欲不妙（但修不净福故）；智者知禅味五欲无常——唯佛出世令得常乐涅槃。'),
    ('果树喻：荫·华·果三利', '譬如甘美果树',
     '菩萨如果树：离不善法荫遮三恶苦热、人天富乐之华、三乘之果——故普天同庆。'),
    ('问：供养事多，何以独奉钵', '问曰：诸天供养事多',
     '答：四天王奉钵余天供养——各有定法：天衣承身、梵王执盖、净居化老病死、发塔衣塔、奉好草、金刚卫护、梵天请法。'),
    ('问：一身何以受四钵', '问曰：佛一身何以受四钵',
     '答：四王力等不可偏受；佛显神力合四钵为一——令天王信净「所修供养功德不虚」。'),
    ('问：今之四天非后天，何以喜', '问曰：四天王寿命五百岁',
     '答：同姓故（贵姓胤流百世）；或发愿「成佛时我当奉钵」故得生；天寿五百岁为人间九百万岁——近成佛者足可得值。'),
    ('难：有佛以喜为食，何以定奉钵', '问曰：如摩诃衍经',
     '答：定为用钵者说，不用不说；用钵诸佛多故以多为定。'),
]

# —— 章贰链：诸天供养请转法轮（3 目）——
CHAIN2 = [
    ('释曰：华香璎珞供养', '释曰：是诸天等',
     '诸天以华香璎珞礼拜听法供养——人修净福则阿修罗种减、诸天增益。'),
    ('问：上六天已说，何以更说', '问曰：上六种天已说',
     '答：先说一须弥山六天，今说三千大千世界；先欲界，今欲色诸天请转法轮——请法事大故。'),
    ('难：三藏但说梵天请法', '问曰：三藏中，但说梵天',
     '答：欲界天近故前来；色界都名为梵，说梵王即摄余天；梵为世间祖父——为世人故说。'),
]

# —— 章叁链：善男子善女人愿为眷属（9 目）——
CHAIN3 = [
    ('问：已说功德，何以复说增益', '问曰：前已说“能作是功德”',
     '答：先总相今别相；为天说能作诸功德、为人说增益六波罗蜜——如后说善男子善女人可证。'),
    ('问：何以不说善天', '问曰：四天王天乃至阿迦尼吒天',
     '答：诸天有天眼他心智自知供养，故不别说善；人以肉眼故别说善者。'),
    ('问：何以不说二根无根者善', '问曰：何以但说男子',
     '答：无根不得出家、心不定结使多疑网深；二根心邪曲难可勉济——如稠林曳木曲者难出；阿修罗疑佛谓五众有六众；摩诃衍如大海无所不容。'),
    ('善人相：慈悲忍辱·三业无失', '善相者，有慈悲心',
     '《法句·骂品》：能忍恶骂人，是名人中上——好良马可中王乘；三业无失、不毁他善、心贵实法、舍己乐代众苦。'),
    ('问：善男善女何因能作是愿', '问曰：善男子、善女人',
     '答：自知福薄习近菩萨求过度——沈石依船得度；闻菩萨无央数世往来生死，故愿与结缘；积德厚故众生敬仰（积香喻）。'),
    ('龙王宫三珠：多闻·神足·智慧 ★', '如菩萨先世为国王太子',
     '太子入海求如意珠：三入龙宫得三珠雨一由旬二由旬三由旬——龙王愿作多闻神足智慧第一弟子；三珠雨饮食衣服七宝利益众生。'),
    ('须摩提·妙光：买花·琉璃珠', '又如须摩提菩萨',
     '须摩提五百金钱买五茎花供燃灯佛，女要「世世为君妻」；妙光受长者女琉璃珠——女二百五十劫集功德生莲花中。'),
    ('德主太子与喜德女 ★', '尔时，有阎浮提王',
     '喜德女自造歌偈赞太子——「假令地狱火来烧灭我身终亦不悔」；共载一车诣佛，太子得陀罗尼门女得调伏心；六宝来应喜德妻变宝女。'),
    ('收束：世世愿为眷属', '故知善男子、善女人',
     '故知善男子善女人世世愿为菩萨父母妻子眷属。'),
]

# —— 章肆链：童真行 · 三种菩萨 · 幻师喻（8 目）——
CHAIN4 = [
    ('问：诸天何以作是愿', '问曰：诸天何以作是愿',
     '答：五欲中触为第一能系人心，如深泥难拯济；淫欲会时身心慌迷深着自没——故令菩萨离之。'),
    ('问：云何令离——释迦四门', '问曰：云何令离',
     '答：净居天化老病死令心厌、夜半见宫人恶露即秽厌——淫欲为诸结之本：宁以利刀割截身体，不与女人共会。'),
    ('受五欲尚不生梵世', '人受五欲，尚不生梵世',
     '或有人言心不着不妨道——经言受五欲尚不生梵世何况菩提；梵行菩萨速成道，淫欲如胶漆难离——淫戒在初又为重。'),
    ('释曰：三种菩萨', '释曰：是三种菩萨',
     '一者如世人受五欲后舍离出家；二者初发心断淫欲乃至成佛（童真行）；三清净法身菩萨与众生同事摄取——作转轮圣王长者刹利随需利益。'),
    ('问：何以独为幻受欲者作喻', '问曰：三种菩萨中',
     '答：一者如人法不断淫欲、二者常断修净行、三者亦修净行现受淫欲——以人不了故为作譬喻。'),
    ('问：何以不以梦化等为喻', '问曰：何以不以梦',
     '答：梦非五情所知但内心忆想；幻是众人所信——化虽五情所知而见者甚少。'),
    ('幻师度生：在家出家二种', '如幻师以幻术故',
     '菩萨以五神通术于众生中化作五欲共相娱乐——为出家现声闻辟支佛佛外道师，为在家现同受五欲。'),
    ('毁訾五欲：炽然·秽恶·毁坏·如怨', '菩萨常以种种因缘',
     '三毒火与无常火二火炽然都无乐时；秽恶如狗食粪；毁坏令王侯亡国危身；如怨如刺客外亲内害——如钩贼鱼如弶害鹿如灯焚蛾。'),
]

# —— 章伍链：行般若 · 但有名 · 不见不着（13 目，本卷义理核心）——
CHAIN5 = [
    ('问：舍利弗上已问，何以重问', '问曰：是事，舍利弗上已问',
     '答：先因佛说「欲以一切种知一切法当学般若」故问，非自意问；今闻种种赞般若心欢喜——如病人闻叹良药便问云何应服。'),
    ('问：先已问行，何以复问', '问曰：先已问“住不住法',
     '答：上总问诸波罗蜜此但问般若；上广叹般若时会渴仰欲得——舍利弗为众人问行般若。'),
    ('问：广赞有何不可', '问曰：般若功德尊重',
     '答：赞叹增福德、说般若增智慧——成佛须智慧；如渴人赞叹美饮不解于渴，即便应与之。'),
    ('难：不见菩萨般若，云何得行', '问曰：如人有眼见',
     '答：非常不见——入般若观时不见；菩萨名字众缘和合假称，虽假名而能破戏论，如火无实事而能烧物。'),
    ('问：入不见出则见，何者可信', '问曰：若入般若中不见，出则便见',
     '答：般若为实法故出是则可信；出般若不实故不可信。'),
    ('难：非法常空，般若力故空', '若入般若中不见、出则见者',
     '答：世俗法故言入言出；诸观戏论灭故无出无入——当取说意，莫着语言。'),
    ('问：何以先说众生空破我', '问曰：若般若中贵一切法空',
     '答：初闻般若不得便说一切法空——我不可以五情求得，闻无我易解；色等现见难信；先破我次破我所则一切法尽空。'),
    ('不见我行·不见不行', '“不见我行般若',
     '凡夫不得般若故名不行；菩萨但行空般若故说不见不行；佛为法王观余菩萨其智甚少不名为行（国王少物喻）；行生憍慢不行怀忧——破有见破无见，如乘马疾制迟鞭。'),
    ('菩萨字性空：空中无色', '复次，佛自说因缘',
     '佛自说因缘「菩萨菩萨字性空」——虽但说字空而五众亦空；空中无色、离色亦无空（破色故有空）；但有名字谓为菩提菩萨空。'),
    ('问：先已说，何以重说', '问曰：先已说此事',
     '答：先说不见，今说不见之因缘——般若波罗蜜分二分：成就者名菩提，未成就者名空。'),
    ('无生无垢净：虚空喻', '“生相”实不可得故',
     '生法先后一时皆不可得故名无生；无生故无灭——如虚空万岁雨不湿、大火烧不热。'),
    ('不见一切名字，不见故不着', '菩萨能如是观',
     '不可说者是实义，可说者皆是名字；以慧眼遍求不见乃至细微一法——是故不着。'),
    ('问：一切法中不着，何不入涅槃', '问曰：若菩萨一切法中不着',
     '答：大悲心故、十方佛念故、本愿未满故、精进力故、般若方便和合故——不着于不着，故不入涅槃。'),
]

# —— 章陆链：但有字 · 十六种我（6 目）——
CHAIN6 = [
    ('问：第二品末已说空，何以重说', '问曰：第二品末已说空',
     '答：上多说法空，今杂说法空众生空——观外法空而谓能知空者不空；佛灭后五百岁分二分（信法空／但信众生空）。'),
    ('复次：我空易知，法空难见', '复次，我空易知',
     '我以五情求之不可得；法空难知——色可眼见声可耳闻；十八空义中皆空。'),
    ('十六种我名义（上）', '问曰：如我乃至知者',
     '皆是一我随事为异——我、众生、寿者命者、生者、养育、众数、人、作者（五众和合中随用立名）。'),
    ('十六种我名义（下）', '力能役他故',
     '使作者、能起者、使起者、受者、使受者、见者、知者——用眼见色、五邪见、世间出世间正见观诸法名见者；余根意识所知通名知者。'),
    ('是名为神：求之不可得', '如是诸法皆说是“神”',
     '凡夫幻想为内在灵魂——诸佛贤圣求之不可得，但忆想分别强为其名；诸法亦然皆空无实但假为名。'),
    ('问：神但有十六名字？', '问曰：是神但有十六名字',
     '答：略说十六广说无量——皆是因缘和合生故无自性，无自性故毕竟空；生空故法空，法空故生亦空。'),
]

# —— 章柒链：菩萨智慧胜二乘（9 目）——
CHAIN7 = [
    ('释曰：二因缘胜二乘', '释曰：有二因缘故',
     '以空知一切法空亦不见是空；以此智慧度脱一切众生——声闻但观诸法空，不能观世间涅槃为一：出狱喻（穿墙自脱 vs 破狱济众）。'),
    ('复次：二法故胜（大悲·般若）', '复次，菩萨智慧入二法中',
     '大悲与般若、般舟三昧与方便、禅定与通达法性、代苦与舍乐、慈心无恚与不着佛功德——种种功德庄严故胜。'),
    ('问：舍利弗利根何以为喻', '问曰：诸钝根者可以为喻',
     '答：譬喻为庄严论议令人信着——五情所见喻意识；登楼得梯、苦药假蜜；舍利弗声闻第一比诸佛菩萨未有现焉。'),
    ('释阎浮提', '“如阎浮提”者',
     '阎浮树名其林最大，提名为洲——林中有河底有金沙名阎浮檀金，五百小洲围绕通名阎浮提。'),
    ('问：何以说舍利弗目连', '问曰：诸弟子甚多',
     '答：智慧第一神足第一，于外法中亦大；常在大众助佛扬化破诸外道——说舍利弗摄一切智慧人，说目连摄一切禅定人。'),
    ('假喻：竹麻稻茅', '譬喻有二种',
     '譬喻分假以为喻与实事为喻——今假喻；竹麻稻茅丛生稠致种类又多；满阎浮提罗汉智慧和合不及菩萨百分之一。'),
    ('问：何以说百分千分不及一', '问曰：何以不但说算数',
     '答：算数譬喻所不能及是极语——如重罪先打缚楚毒然后乃杀；声闻常以十六不及一为喻，大乘则用极语。'),
    ('以多为喻：草木不如火', '释曰：此义同上',
     '有人谓多则有力——佛言虽多不及：一切草木力不如火、诸明势不及日、诸山不如一金刚珠；菩萨智慧是一切诸佛法本。'),
    ('迦陵毗伽·轮王太子二喻', '如迦陵毗伽鸟子',
     '迦陵毗伽鸟子未出壳音胜众鸟，菩萨未出无明壳已胜二乘；轮王太子未继位威德已胜诸王——无量劫集智慧福德故。'),
]

# —— 章捌链：一日智慧 · 无生性空之辩（6 目）——
CHAIN8 = [
    ('问：先已说，何以重说', '问曰：先已说除佛智慧',
     '答：非重说——上总相说今别相说：一切声闻不及菩萨，今明不及一日智慧，何况千万岁。'),
    ('舍利弗难：诸智无差别，云何一日出过', '舍利弗白佛言：“世尊！声闻',
     '舍利弗难：声闻四果辟支佛佛智慧皆无差别不相违背无生性空——云何菩萨一日出过？'),
    ('答：问体性非势力', '答曰：不问智慧势力',
     '问的不是度生作用力，而是体性——皆诸法实相慧、四谛三十七品慧、出三界入三脱门成三乘果慧；同事同缘同行同果报，故无相违背。'),
    ('问：智慧有生，云何无生', '问曰：破无明、集诸善法',
     '答：智慧缘灭谛是「不生」；因缘和合故无自性是「性空」；智慧随缘得名如眼识色识。'),
    ('问：何以但说灭谛', '问曰：诸贤圣智慧皆缘四谛生',
     '答：三谛皆属灭谛——譬如请天子并食群臣亦名供养天子；灭谛故说无生，三谛故说性空。'),
    ('难：智慧愚痴无有别异', '问曰：若尔者，智慧、愚痴',
     '答：诸法如入法性中无有别异——众川万流入海一味、五色近须弥山皆同金色；愚痴实相即是智慧，分别着即愚痴；初入佛法是痴是慧，转后深入痴慧无异。'),
]

# —— 章玖链：四种论 · 反问论（8 目）——
CHAIN9 = [
    ('释曰：四种论', '释曰：有四种论',
     '必定论（世尊第一、诸法无我、涅槃安隐）、分别论、反问论、置论——四种答法总纲。'),
    ('分别论：无畏太子瓦石喻 ★', '“分别论”者：如无畏太子',
     '太子问佛能说令人瞋语否——佛反问：汝子吞瓦石，汝听咽不？愍之深故为出瓦石虽痛后安——佛亦如是苦言谏之。'),
    ('复次：五比丘受乐得道耶', '又如五比丘问佛',
     '受乐得道不必定——有受苦得罪受苦得乐、受乐得罪受乐得福：分别论收束。'),
    ('反问论：色常耶无常耶', '“反问论”者：还以所问',
     '以所问答之——色常耶无常耶？无常；若无常是苦不？苦；是法是我所不？不也——以正实智慧知，受想行识亦如是。'),
    ('置论：十四难', '如是等名“反问论”',
     '置论如十四难：世间有常无常有边无边——不应答，置之。'),
    ('今佛以反问论答舍利弗', '今佛以反问论答舍利弗',
     '道慧：令众生种种因缘入道；道种慧是菩萨事、一切种智是佛事——度一切众生次第：三乘道→福德→衣食→慈悲心。'),
    ('问：明知故问，何意', '问曰：若佛知一切声闻',
     '答：欲令舍利弗口自说二乘不如菩萨——发心狭故。'),
    ('舍利弗自承：本不发愿度一切众生', '舍利弗言：“不也！世尊！”',
     '声闻辟支佛虽有慈心，本不发心愿度一切众生，亦不回善根向菩提——发心不同故菩萨一日过二乘。'),
]

# —— 章拾链：反问三连 · 萤火虫 · 日出（7 目）——
CHAIN10 = [
    ('问：上已反问，何以复问', '问曰：上已反问舍利弗',
     '答：舍利弗欲以须陀洹同得解脱与诸佛菩萨等，佛不听——如欲以毛孔之空与虚空等；义门各异：先智慧为众生，今问得菩提度生念。'),
    ('反问二：颇有是念得菩提度生', '“舍利弗！于汝意云何？诸声闻',
     '佛反问：声闻辟支佛颇有「当得菩提度一切众生令得无余涅槃」之念？——舍利弗言：不也。'),
    ('反问三：六度十力十八不共', '我行六波罗蜜，成就众生',
     '佛再问：颇有「行六波罗蜜成就众生庄严世界，具十力四无畏四无碍智十八不共法」之念？——释曰：先略说得菩提，今广说其因缘。'),
    ('萤火虫喻：唯菩萨能作是念', '佛告舍利弗：“菩萨摩诃萨能作',
     '佛言唯菩萨能作是念——譬如萤火虫不作是念「我力能照一阎浮提」；罗汉如萤火虫，只照脚下。'),
    ('释曰：萤火虫不及于日', '释曰：所以十方恒河沙',
     '萤火虫虽众多各有所照不及于日——声闻未有大菩萨时能师子吼说法教化，有菩萨出不能有所作。'),
    ('日出喻：光明遍照阎浮提', '“舍利弗！譬如日出时',
     '日出光明遍照阎浮提无不蒙明——菩萨得菩提度脱无量众生令得涅槃。'),
    ('释曰：日天子·智慧光灭邪见', '释曰：如日天子',
     '日天子绕四天下常不懈息为众生除冷湿照闇冥；日明普照无憎无爱——菩萨放智慧光照罪福业果，灭众生邪见戏论如朝露见日则消。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6 + CHAIN7 + CHAIN8 + CHAIN9 + CHAIN10
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终于 end 锚点
# 组止点若为「JING@锚点」，则止于该锚点之后第一个【经】块（分组标记不可作锚）
ROUND_GROUPS = [
    ('欢喜之辩', [
        ('问曰：菩萨增益六波罗蜜', '诸天世人何因缘故喜？',
         '答：天由十善四禅四无量故生——佛出世增益天众减损阿修罗；下接尸毗王试菩萨本生。'),
        ('问曰：四天王天、三十三天', '上诸天无患，何以欢喜？',
         '答：无佛出世生上界者少、五欲不妙；智者知禅味五欲无常——唯佛出世令得常乐涅槃。'),
        ('问曰：诸天供养事多', '供养事多，何以独奉钵？',
         '答：四天王奉钵余天供养——各有定法：天衣执盖、化老病死、发塔衣塔、请法卫护。'),
        ('问曰：佛一身何以受四钵', '一身何以受四钵？',
         '答：四王力等不可偏受；佛显神力合四为一——令知供养功德不虚。'),
        ('问曰：四天王寿命五百岁', '今之四天非后天，何以喜？',
         '答：同姓故；发愿「成佛时我当奉钵」故得生；天寿五百岁为人间九百万岁。'),
        ('问曰：如摩诃衍经', '有佛以喜为食，何以定奉钵？',
         '答：定为用钵者说；用钵诸佛多故以多为定。'),
    ], 'JING@答曰：定者，为用钵者故'),
    ('天供之辩', [
        ('问曰：上六种天已说', '上六天已说，何以更说？',
         '答：先说一须弥山六天，今说三千大千世界；先欲界今兼色界——请法事大故。'),
        ('问曰：三藏中，但说梵天', '三藏但说梵天，何以广说诸天？',
         '答：欲界天近故前来；色界都名为梵，说梵王即摄余天；梵为世间祖父。'),
    ], '法轮相，如先说'),
    ('眷属之辩', [
        ('问曰：前已说“能作是功德”', '已说功德，何以复说增益？',
         '答：先总相今别相；为天说能作诸功德、为人说增益六波罗蜜。'),
        ('问曰：四天王天乃至阿迦尼吒天', '何以不说「善天」？',
         '答：诸天有天眼他心智自知供养故不别说；人以肉眼故别说善者。'),
        ('问曰：何以但说男子', '何以不说二根无根者善？',
         '答：无根不得出家、心不定结使多；二根心邪曲如稠林曳木——摩诃衍如大海无所不容。'),
        ('问曰：善男子、善女人', '善男善女何因能作是愿？',
         '答：自知福薄习近菩萨求过度——沈石依船得度；积德厚故众生敬仰。'),
    ], '如菩萨先世为国王太子'),
    ('童真之辩', [
        ('问曰：诸天何以作是愿', '诸天何以愿令菩萨离欲？',
         '答：五欲中触为第一如深泥难拯济；淫欲会时身心慌迷深着自没。'),
        ('问曰：云何令离', '云何令离？',
         '答：净居天化老病死令心厌——淫欲为诸结之本，宁以利刀割截不与共会。'),
    ], '人受五欲，尚不生梵世'),
    ('幻喻之辩', [
        ('问曰：三种菩萨中', '何以独为幻受欲者作喻？',
         '答：亦修净行现受淫欲——以人不了故为作譬喻。'),
        ('问曰：何以不以梦', '何以不以梦化等为喻？',
         '答：梦非五情所知；幻是众人所信——化虽五情所知而见者甚少。'),
    ], '如幻师以幻术故'),
    ('行般若之辩', [
        ('问曰：是事，舍利弗上已问', '舍利弗何以重问？',
         '答：先因佛语故问非自意问；今闻种种赞般若——如病人闻叹良药便问云何应服。'),
        ('问曰：先已问“住不住法', '先已问行，何以复问？',
         '答：上总问诸波罗蜜此但问般若；会众渴仰欲得——为众人问行般若。'),
        ('问曰：般若功德尊重', '广赞有何不可？',
         '答：赞叹增福德、说般若增智慧——如渴人赞叹美饮不解于渴，即便应与之。'),
        ('问曰：如人有眼见', '不见菩萨般若，云何得行？',
         '答：入般若观时不见；名字众缘和合假称——如火无实事而能烧物。'),
        ('问曰：若入般若中不见，出则便见', '入不见出则见，何者可信？',
         '答：般若为实法故出是则可信；出般若不实故不可信。'),
        ('若入般若中不见、出则见者', '难：非法常空，般若力故空？',
         '答：世俗法故言入言出；诸观戏论灭故无出无入——当取说意莫着语言。'),
        ('问曰：若般若中贵一切法空', '何以先说众生空破我？',
         '答：我不可以五情求得，闻无我易解；色等现见难信——先破我次破我所。'),
        ('问曰：先已说此事', '先已说，何以重说？',
         '答：先说不见，今说不见之因缘——般若分二分：成就者菩提，未成就者空。'),
        ('问曰：若菩萨一切法中不着', '一切法中不着，何不入涅槃？',
         '答：大悲、十方佛念、本愿未满、精进力、般若方便和合——不着于不着。'),
    ], '大智度论释习相应品第三之一'),
    ('但有字之辩', [
        ('问曰：第二品末已说空', '第二品末已说空，何以重说？',
         '答：上多说法空，今杂说法空众生空；佛灭后五百岁分二分。'),
        ('问曰：如我乃至知者', '我乃至知者，一事还是各异？',
         '答：皆是一我随事为异——我、众生、寿者、生者、作者等随用立名。'),
        ('问曰：是神但有十六名字', '神但有十六名字？',
         '答：略说十六广说无量——因缘和合故无自性，生空故法空，法空故生亦空。'),
    ], 'JING@答曰：略说则十六'),
    ('智胜之辩', [
        ('问曰：诸钝根者可以为喻', '舍利弗利根，何以为喻？',
         '答：譬喻为庄严论议令人信着——登楼得梯、苦药假蜜；舍利弗第一比诸佛菩萨未有现焉。'),
        ('问曰：诸弟子甚多', '弟子甚多，何以独说舍利弗目连？',
         '答：智慧神足第一、外法中亦大、助佛扬化——说舍利弗摄智慧人，说目连摄禅定人。'),
        ('问曰：何以不但说算数', '何以说百分千分不及一？',
         '答：算数譬喻所不能及是极语——如重罪先打缚楚毒然后乃杀。'),
    ], 'JING@答曰：“算数譬喻所不能及”'),
    ('无生之辩', [
        ('问曰：破无明、集诸善法', '智慧有生，云何无生？',
         '答：智慧缘灭谛是不生；因缘和合故无自性是性空——随缘得名如眼识色识。'),
        ('问曰：诸贤圣智慧皆缘四谛生', '皆缘四谛，何以但说灭谛？',
         '答：三谛皆属灭谛——如请天子并食群臣亦名供养天子。'),
        ('问曰：若尔者，智慧、愚痴', '难：智慧愚痴无有别异？',
         '答：入法性中无别异——众川入海一味、五色近须弥山同金色；愚痴实相即智慧。'),
    ], '初入佛法，是痴、是慧'),
    ('反问之辩', [
        ('问曰：若佛知一切声闻', '明知故问，何意？',
         '答：欲令舍利弗口自说二乘不如菩萨——下接舍利弗自承本不发愿。'),
    ], '舍利弗言：“不也！世尊！”所以者何'),
    ('复问之辩', [
        ('问曰：上已反问舍利弗', '事已定，何以复问？',
         '答：舍利弗欲以须陀洹同得解脱与诸佛菩萨等——如以毛孔之空与虚空等。'),
    ], 'JING@答曰：以舍利弗欲以须陀洹'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：如摩诃衍经',                 # 引摩诃衍「以喜为食」难「定应奉钵」
    '问曰：三藏中，但说梵天',           # 引三藏难广说诸天请法
    '问曰：如人有眼见',                 # 常识难：不见云何得行
    '问曰：若入般若中不见、出则见者',   # 难：非法常空，般若力故空
    '问曰：若尔者，智慧、愚痴',         # 难：智慧愚痴无有别异
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('如释提桓因', '成佛不久'),                          # 尸毗王试菩萨（锚点截于角标⑧前）
    ('如菩萨先世为国王太子', '一珠能雨七宝'),            # 龙王宫三珠：多闻·神足·智慧
    ('又如须摩提菩萨', '即便许之'),                      # 须摩提五百金钱买五茎花
    ('又妙光菩萨', '皆悉备足'),                          # 妙光菩萨受琉璃珠·莲花化生
    ('尔时，有阎浮提王', '喜德妻变为宝女'),              # 德主太子与喜德女
]
CUES = ('尔时，喜见淫女答太子言：', '德主太子答语女言：')   # 德主喜德女姻缘对话

PREF_LEADS = {}   # 本卷无序文

# 节开篇之问（升级为问卡；若同时是链条单元则带 rail）
QCARD_ANCHORS = [
    '问曰：前品说已具',         # 壹章开篇之问
    '问曰：先已说除佛智慧',     # 捌章开篇之问
]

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
        rail = (f'<span class="rail" title="因缘 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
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
    i_cap36  = find(blocks, '大智度论释习相应品第三之一')     # 卷中换题
    i_volend = find(blocks, '大智度论卷第三十五')             # 卷尾
    J = []                                                    # 十七段【经】块
    st = 0
    for _ in range(17):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1

    chain_map, n = {}, 0
    for lab, anc, lead in ALL_CHAINS:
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

    caption_set = {i_cap36}

    def voice_of(i, b):
        o = b['orig']
        if o.startswith(CUES): return 'cue'   # 对话引文优先于缘
        if i in story_set: return 'story'     # 本卷无真偈颂；多行叙事段（德主太子）按缘声部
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
        jing_next = False   # 上一块是否为【经】标记（其后的短经文渲染为经文卡）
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
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_next = False; continue
            if i in caption_set:
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第三十五(释第二品讫第三品上) 终 ——</div>')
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

    # 卷首题名三行：品题 · 造论者 · 译者（与卷三十六/三十八同款，修复前仅卷中换题入页）
    assert (blocks[0]['orig'].startswith('大智度论释')
            and blocks[1]['orig'].startswith('圣者龙树')
            and blocks[2]['orig'].startswith('后秦龟兹国')), '卷首三行结构异常'
    for k in range(3):
        H.append(f'<div class="caption">{termify(html.escape(blocks[k]["orig"]), TERMS)}</div>')

    def chars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    # —— 壹 四天王奉钵 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>四天王奉钵</h2>
    <span class="meta">一经 · 十目 + 六回合 · 约{chars(J[0], J[1])}千字</span></div>
    <p class="lead">【经】一句：四天王皆大欢喜，当以四钵奉上菩萨。【论】重说因缘；<b>欢喜之辩</b>六回合（诸天何缘喜／何以奉钵／一身何以受四钵／今天非后天／以喜为食难）；<b>尸毗王试菩萨</b>本生——帝释化鹰化鸽，鱼子庵罗华因多果少。</p>''')
    emit_range(J[0], J[1] - 1)
    H.append('</section>')

    # —— 贰 诸天供养请转法轮 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>诸天供养 · 请转法轮</h2>
    <span class="meta">一经 · 三目 + 二回合 · 约{chars(J[1], J[2])}千字</span></div>
    <p class="lead">【经】一句：诸天欢喜给侍，三千大千世界诸天请转法轮。【论】先一须弥山今三千大千、先欲界今兼色界；<b>三藏但说梵天之难</b>——色界都名为梵，说梵王即摄余天；梵为世间祖父。</p>''')
    emit_range(J[1], J[2] - 1)
    H.append('</section>')

    # —— 叁 善男子善女人愿为眷属 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>善男子善女人 · 愿为眷属</h2>
    <span class="meta">一经 · 九目 + 四回合 · 约{chars(J[2], J[3])}千字</span></div>
    <p class="lead">【经】一句：善男子善女人愿作菩萨父母妻子亲族知识。【论】总相别相、二根无根之难、善人相；四大本生——<b>龙王宫三珠</b>（多闻·神足·智慧）、须摩提买花、妙光琉璃珠、<b>德主太子与喜德女</b>（「假令地狱火来烧灭我身终亦不悔」）。</p>''')
    emit_range(J[2], J[3] - 1)
    H.append('</section>')

    # —— 肆 童真行 · 三种菩萨 · 幻师喻 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>童真行 · 三种菩萨 · 幻师喻</h2>
    <span class="meta">三经 · 八目 + 四回合 · 约{chars(J[3], J[6])}千字</span></div>
    <p class="lead">【经】三句：诸天愿令菩萨离淫欲常作童真、三种菩萨、幻师喻。【论】<b>五欲中触为第一</b>如深泥；释迦四门游观；三种菩萨（受欲后出家／童真行／法身与众生同事）；<b>幻喻之辩</b>（何以不以梦化）；毁訾五欲四相：炽然·秽恶·毁坏·如怨。</p>''')
    emit_range(J[3], J[6] - 1)
    H.append('</section>')

    # —— 伍 行般若：但有名 · 不见不着 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>行般若 · 但有名 · 不见不着</h2>
    <span class="meta">一经 · 十三目 + 九回合 · 约{chars(J[6], i_cap36)}千字</span></div>
    <p class="lead">【经】「云何应行般若」——<b>不见菩萨、不见般若、不见我行与不行；但有名字，不见故不着</b>。【论】<b>行般若之辩九回合</b>：何以重问（病人闻叹良药）／广赞不可／不见云何行／入不见出则见／非法常空般若力故空／先破我次破我所／菩萨字性空／不着何不入涅槃（大悲·本愿·般若方便）。</p>''')
    emit_range(J[6], i_cap36 - 1)
    H.append('</section>')

    # —— 陆 但有字 · 十六种我 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>但有字 · 十六种我</h2>
    <span class="meta">一经 · 六目 + 三回合 · 约{chars(i_cap36, J[8])}千字</span></div>
    <p class="lead">【经】「菩萨但有字……我不可得」——习相应品开场。【论】上多说法空今<b>杂说法空众生空</b>；我空易知法空难见；<b>十六种我</b>名义（我·众生·寿者·生者·作者·受者·见者·知者……）——皆是一我随事为异；生空故法空，法空故生亦空。</p>''')
    emit_range(i_cap36, J[8] - 1)
    H.append('</section>')

    # —— 柒 菩萨智慧胜二乘 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>菩萨智慧胜二乘</h2>
    <span class="meta">二经 · 九目 + 三回合 · 约{chars(J[8], J[10])}千字</span></div>
    <p class="lead">【经】除佛智慧过一切声闻辟支佛；满阎浮提乃至十方世界舍利弗目连，百分不及一。【论】二因缘胜：空知一切法<b>亦不见是空</b>、为度脱一切众生（出狱喻）；<b>假喻</b>竹麻稻茅；虽多不及——草木不如火、诸明不及日、诸山不如一金刚珠；迦陵毗伽·轮王太子二喻。</p>''')
    emit_range(J[8], J[10] - 1)
    H.append('</section>')

    # —— 捌 一日智慧 · 无生性空之辩 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>一日智慧 · 无生性空之辩</h2>
    <span class="meta">二经 · 六目 + 三回合 · 约{chars(J[10], J[12])}千字</span></div>
    <p class="lead">【经】一日修智慧出过二乘；舍利弗难「诸智无差别无生性空，云何一日出过」。【论】问的是体性非势力——皆实相慧、同事同缘同行同果报；<b>缘灭谛故无生</b>；<b>众川万流入海一味</b>、五色近须弥山皆同金色——愚痴实相即是智慧，分别着即是愚痴。</p>''')
    emit_range(J[10], J[12] - 1)
    H.append('</section>')

    # —— 玖 四种论 · 反问论 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>四种论 · 反问论</h2>
    <span class="meta">一经 · 八目 + 一回合 · 约{chars(J[12], J[13])}千字</span></div>
    <p class="lead">【经】佛以反问答舍利弗：「声闻辟支佛智慧为有是事不？」【论】<b>四种答法总纲</b>——必定论·分别论·反问论·置论；无畏太子瓦石喻（愍之深故虽痛后安）；色常耶无常耶的层层反问；十四难置论；道慧度生次第：三乘道→福德→衣食→慈悲心。</p>''')
    emit_range(J[12], J[13] - 1)
    H.append('</section>')

    # —— 拾 反问三连 · 萤火虫 · 日出 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>反问三连 · 萤火虫 · 日出</h2>
    <span class="meta">四经 · 七目 + 一回合 · 约{chars(J[13], i_volend)}千字</span></div>
    <p class="lead">【经】佛三连反问：声闻辟支佛颇有「得菩提度众生」之念否？【论】舍利弗欲以须陀洹同得解脱与诸佛等——如以<b>毛孔之空与虚空等</b>；发心不同故菩萨一日过二乘；<b>萤火虫</b>虽多不及于日，<b>日出</b>光明遍照阎浮提——智慧光灭众生邪见如朝露见日则消。</p>''')
    emit_range(J[13], i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 四天王奉钵', CHAIN1),
                             ('sec-2', '贰 诸天供养·请转法轮', CHAIN2),
                             ('sec-3', '叁 善男子善女人·愿为眷属', CHAIN3),
                             ('sec-4', '肆 童真行·三种菩萨·幻师喻', CHAIN4),
                             ('sec-5', '伍 行般若·但有名·不见不着', CHAIN5),
                             ('sec-6', '陆 但有字·十六种我', CHAIN6),
                             ('sec-7', '柒 菩萨智慧胜二乘', CHAIN7),
                             ('sec-8', '捌 一日智慧·无生性空之辩', CHAIN8),
                             ('sec-9', '玖 四种论·反问论', CHAIN9),
                             ('sec-10', '拾 反问三连·萤火虫·日出', CHAIN10)]:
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
         ('z2', '卷35–70 · 般若正说：逐品释（你在卷三十五·正说起）'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 35  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十五</b>（报应品·习相应品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷三十四收束初品释论，本卷起转入<b>逐品释</b>：释<b>报应品</b>第二（四天王奉钵、诸天供养、善男善女愿为眷属、童真行与三种菩萨）与<b>习相应品</b>第三之一（行般若·但有字·十六种我）。前半是果报与故事，后半是本卷义理核心——<b>不见菩萨不见般若，但有其名，不见故不着</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：故事最多＋两场硬辩</h3>
    <p>四大本生：尸毗王试菩萨（帝释化鹰化鸽）、龙王宫三珠、须摩提买花、<b>德主太子与喜德女</b>（「假令地狱火来烧灭我身终亦不悔」）。两场硬辩：<b>行般若之辩九回合</b>（不见云何行？非法常空般若力故空？不着何不入涅槃？）与<b>无生性空之辩</b>（愚痴实相即是智慧）。末以<b>四种论</b>（必定·分别·反问·置论）收束。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】／【论】交替各十七次，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章奉钵与尸毗王故事（15 分钟）→ ② 叁章四大本生选读德主喜德女（15 分钟）→ ③ 肆章三种菩萨与幻师喻（10 分钟）→ ④ <b>伍章行般若之辩精读</b>（20 分钟，义理核心）→ ⑤ 陆柒速读（10 分钟）→ ⑥ 捌章无生之辩＋玖拾四种论（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">但有其名，不见故不着</div><div class="sub">行般若的核心口诀</div><div class="tap">点击展开</div></div>
    <div class="back">不见菩萨、不见菩萨字、不见般若波罗蜜，亦不见我行与不行——菩萨、菩提、空皆但有名字；名字是因缘和合作法，但以分别忆想假名说。以慧眼遍求不见乃至细微一法，不见故不着；不着而以大悲本愿不入涅槃。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">愚痴实相即是智慧</div><div class="sub">众川入海，同为一味</div><div class="tap">点击展开</div></div>
    <div class="back">诸贤圣智慧皆实相慧、皆四谛三十七品慧——同缘灭谛故无生，因缘和合故性空；愚痴智慧入般若波罗蜜中皆同一味，如众川入海、五色近须弥山。初入佛法是痴是慧，转后深入痴慧无异——着之则痴，照之则智。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">四种论：佛的回答术</div><div class="sub">必定 · 分别 · 反问 · 置论</div><div class="tap">点击展开</div></div>
    <div class="back">必定论直陈定理（诸法无我、涅槃安隐）；分别论视情况而答（无畏太子瓦石喻——愍之深故虽痛后安）；反问论以所问答之（色常耶无常耶）；置论搁置十四难。本卷末佛三连反问舍利弗，正用反问论——令其口自说出「本不发愿度一切众生」。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="四王力等不可偏受；佛显神力合四钵为一，令天王信净「所修供养功德不虚」。四天王奉钵是诸天供养定法之一（天衣执盖、化老病死、发塔衣塔、请法卫护各有常法）；且用钵诸佛多故以多为定——有佛以喜为食不用钵者少。"><b>问一</b>佛一身何以受四钵？「定应奉钵」的「定」是什么意思？</div>
  <div class="qz" data-a="非常不见——入般若观时不见。菩萨名字与般若名字皆众缘和合假称，虽是假名而能破诸戏论，如火从众缘假名而无实事能烧物；世俗法故言入言出，诸观戏论灭故无出无入——当取说意，莫着语言。"><b>问二</b>「不见菩萨、不见般若」——看不见的修行如何能行？</div>
  <div class="qz" data-a="四种答法：必定论（世尊第一、诸法无我）、分别论（如无畏太子吞瓦石，愍之深故虽痛后安）、反问论（色常耶无常耶——以所问答之）、置论（十四难搁置不答）。本卷末佛三连反问舍利弗即用反问论。"><b>问三</b>四种论是哪四种？各举个例子。</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十六</b>　习相应品第三之余：「以有菩萨因缘故，世间诸善法生」——菩萨为大施主施诸善法（十善道乃至一切种智）；释色众如炎如幻如化，逐法习应般若的开场。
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
<div class="credits">生成自 split/35.md 双语对勘版与 split/35.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十五（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d35-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d35-trans')}catch(e){}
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
<title>大智度论 · 卷三十五 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第三十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">四天王奉钵 — 诸天请法 — 善男善女眷属 — 童真行·三种菩萨 — 行般若但有名 — 十六种我 — 智慧胜二乘 — 无生之辩 — 四种论</div>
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
