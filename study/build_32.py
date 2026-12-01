#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷三十二 教学页生成脚本
（由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案；
 引擎沿用模板已验证实现：open_stack 回合防嵌套、find_from、qcard 链号轨。
 本卷【经】后有多个连续经文块（如大神力四愿），jing_next 改为持续到
 【论】分隔条才复位——经文块全部按经文卡／v-jing 声部渲染。）

用法（在项目根目录运行）：
    python3 study/build_32.py split/32.md split/32.notes.md study/32.html

数据：
    split/32.md        原文＋白话逐段对照
    split/32.notes.md  ① 术语　释义……（44 条，本卷实际 44 条）
输出：
    study/32.html      单文件自包含教学页（一卷一页）

卷三十二结构（通读 split/32.md 后手工标注；释初品中四缘义第四十九，
十组【经】/【论】交替）：
    章壹   四缘——因缘摄五因（相应共生自种遍报）·次第缘除罗汉末心·
           缘缘增上缘摄一切法；四缘之辩（以空难缘三连难：般若无所舍
           破但除邪见不破四缘；阿毗昙求深堕邪）；诸法从几缘生；水中
           月喻但破可取不破可见
    章贰   如·法性·实际——如二种（各各相·实相）；法性同为一空（金
           性喻·水性归海）；实际以法性为实证；如法性实际之辩五回合
           （三事一异·三法印·声闻何以不说·何处说实际·三世一如）；
           九种法三种如；诸法中皆有涅槃性
    章叁   大神力四愿——数地尘·一分毛举海水·一吹灭火·一指障风；
           神力之辩四回合（地尘不可数·云何得此智·火因风云何相灭·
           口风甚少何能灭）；无量随心说·心力为大·水火风孰大
    章肆   一坐遍空·一毛举山——伏梵天憍慢；遮鬼神恼乱（难陀龙王·
           目连端坐遍满虚空）；庄严世界为佛说法（法华平地）
    章伍   一食供佛·令众生得圣果——一食之辩（功德在心不在事·遣使
           喻）；涌泉喻·文殊一钵供八万四千僧·鬼神倍出喻；须陀洹二
           种·息忌伽弥·阿那伽弥（以少从多）·阿罗汉九种·无余涅槃
    章陆   布施得果·慧方便·三世佛功德——福田不如心（舍利弗施佛·
           亿耳一华九十一劫）；慧方便之辩（不得不可得不堕断灭）；佛
           功德之辩（诸佛功德皆等·目连观诸佛世界缘·净秽随应度生）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
标注取舍（宁保守）：
  · 他宗问难判定：以空难四缘、应学阿毗昙、般若破三法印、三世各异难
    一如、实际无因难、地尘不可数、火因风相灭难、口风甚少难、僧无一
    切智难、今世中阴灭名阿那伽弥难、田妙何不得大福难、慧方便破三事
    应断灭难、三世佛功德不可得难、弥陀寿命无量难等十五处标「问难」；
    其余「云何／何以」设问为论主设问；
  · 六组嵌套攻防：四缘之辩（2）·如法性实际之辩（5）·神力之辩（4）·
    一食之辩（2）·慧方便之辩（1）·佛功德之辩（2），共 16 回合；
  · 目连观诸佛世界（《三十三天品经》叙事三段）标「缘」；
  · 【经】后连续多个经文块（大神力四愿、布施对话）全部按经文渲染。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT_PATH = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '32.md')
    NOTES = os.path.join(BASE, 'split', '32.notes.md')
    OUT_PATH = os.path.join(BASE, 'study', '32.html')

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

# ---------------- 2. 语义标注层 ◆ 卷三十二（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：四缘（14 目，含四缘之辩二回合）——
CHAIN1 = [
    ('四缘总说·五因缘', '一切有为法，皆从四缘生',
     '因缘摄五因（相应·共生·自种·遍·报）；次第缘除阿罗汉末后心心数法；缘缘、增上缘摄一切法。'),
    ('复次：知四缘自相共相', '复次，菩萨欲知四缘自相',
     '更欲知四缘自相共相——引出四缘与般若之辩。'),
    ('辩：般若中四缘不可得', '问曰：如般若波罗蜜中，四缘皆不可得',
     '三连难：因中先有先无俱不然、次第缘不成、缘缘增上不成。答：汝不知般若相——般若无所舍破，但除邪见不破四缘。'),
    ('难：次第缘亦无', '又过去心心数法都灭',
     '过去心都灭无所能作；现在心与未来欲生心——次第义亦不成。'),
    ('难：缘缘增上亦无', '如是一切法无相、无缘',
     '一切法无相无缘，云何缘缘？无所属无所依皆平等，云何增上缘？'),
    ('答：般若无所舍破', '答曰：汝不知般若波罗蜜相',
     '般若于一切法无所舍、无所破，毕竟清净无诸戏论——般若中不可得，非谓四缘不存在。'),
    ('五因释义', '是心共生心数法——所谓受、想、思等',
     '相应因：心与心数法同相同缘更互相因（亲友和合喻）；共生因互相佐助（兄弟喻）；自种因——各从其种。'),
    ('诸法从几缘生', '复次，心心数法从四缘生',
     '心心数法从四缘生；无想、灭尽定从三缘（除缘缘）；心不相应行及色从二缘（除次第缘缘缘）。'),
    ('报生五因·烦恼五因', '羸故，无有从一缘生',
     '有为法性羸，无从一缘生；报生心从五因除遍因、烦恼从五因除报因、报生色从四因——隐没不隐没之别。'),
    ('菩萨观四缘如幻化', '菩萨行般若波罗蜜，如是观四缘',
     '虽分别是法而知其空皆如幻化；凡夫法颠倒虚诳——菩萨无定性可取故不可破。'),
    ('水中月喻', '譬如小儿见水中月',
     '但破可取，不破可见——四缘和合生如水中月，从水月因缘生不从余缘有。'),
    ('辩：应学阿毗昙？', '问曰：若欲广知四缘义，应学阿毗昙',
     '广知四缘应学阿毗昙，云何当学般若？——答：阿毗昙初学如得其实，求之转深入于邪见。'),
    ('四缘复何所因', '复次，诸法所因，因于四缘',
     '四缘复何所因？若有因则无穷无始无因——般若不可得空无此失，但除邪见不破四缘。'),
]

# —— 章贰链：如·法性·实际（23 目，含如法性实际之辩五回合）——
CHAIN2 = [
    ('诸法如二种', '“诸法如”，有二种',
     '各各相（地坚水湿火热风动）与实相——实相者于各各相中求实不可得不可破。'),
    ('胶蜡舍性·入地如水', '如自相空中说：地若实是坚相',
     '地坚相不可得：胶蜡与火会舍其性、神通人入地如水、破地微尘方分无实。'),
    ('法性：同为一空', '“法性”者，如前说各各法空',
     '空有差品是为如，同为一空是为法性——用无著心分别与心数灭二种。'),
    ('实际：以法性为实证', '“实际”者，以法性为实证',
     '如阿罗汉名为住于实际。'),
    ('辩：三事一异', '问曰：如、法性、实际，是三事为一、为异',
     '答：皆是诸法实相异名——凡夫作常乐净实我邪观，佛弟子如法本相观。'),
    ('辩：般若破三法印', '问曰：是三法印，般若波罗蜜中',
     '观色常不行般若、观色无常亦不行——三法印云何不破？答：舍常不着无常相是名法印。'),
    ('答：舍常不着无常', '答曰：二经皆是佛说',
     '二经皆是佛说——有人着常颠倒故舍常，不着无常相名为法印；非谓舍常着无常者以为法印。'),
    ('水中月入水求喻', '得是诸法如已，则入法性中',
     '灭诸观不生异信性自尔——如小儿入水求月不得便愁，智者言性自尔莫生忧恼。'),
    ('辩：声闻何以不说', '问曰：声闻法中，何以不说是如、法性、实际',
     '——答：声闻亦有说处但少：杂阿含十二因缘非佛作、舍利弗师子吼三问不答经。'),
    ('答：声闻亦有说', '答曰：声闻法中亦有说处',
     '我不作十二因缘——有佛无佛法性常住是处说如；声闻观生灭相为如、灭诸观得实相处说法性。'),
    ('辩：何处说实际', '问曰：是处但说“如”、“法性”',
     '——答：实际无因缘故不说。'),
    ('辩：实际无因缘？', '问曰：实际即是涅槃，为涅槃故佛说十二部经',
     '为涅槃故佛说十二部经，云何言无因缘？——答：涅槃种种名字（离·妙·出）即说实际，但不说名字故。'),
    ('三世平等是名为如', '复次，诸法如者，如诸法未生时',
     '未生时生时生已如是——诸法三世平等，是名为如。'),
    ('辩：三世各异，云何一如', '问曰：若未生法名为未有',
     '三世各异有事用相，云何一如？——答：诸法实相中三世等一无异。'),
    ('答：三世等一无异', '答曰：诸法实相中，三世等一无异',
     '如品说：过去如未来如现在如如来如——一如无有异；先论议已破生法。'),
    ('法性本分种·金性喻', '行是如已，入无量法性中',
     '法名涅槃不可坏不可戏论；法性名为本分种——如黄石中有金性白石中有银性。'),
    ('水性归海·金刚喻', '复次，如水性下流，故会归于海',
     '一切总相别相皆归法性同为一相——如金刚在山顶渐渐穿下至金刚地际到金刚。'),
    ('实际＝入法性之处', '“实际”者，如先说',
     '法性名为实，入处名为际。'),
    ('九种法·三种如', '复次，一一法有九种',
     '一法九种（有体·各有法·力·因缘·自在等）——世间下如、中如、上如三种。'),
    ('还得实性', '复次，诸法实相，常住不动',
     '众生无明于实相转异邪曲；诸佛种种方便说法破无明——令还得实性如本不异。'),
    ('实际满足作证·行道喻', '“实际”名入法性中，知法性无量无边',
     '法性无量无边更无胜者，心满足更不余求便作证——如行道日日发引不止息，至则自度不须人将。'),
    ('诸法中皆有涅槃性', '复次，知诸法实相中无有常法',
     '一切观法皆灭是为实如涅槃——如一切色法皆有空分，诸法中皆有涅槃性；法性非心心数所量，是名真际。'),
]

# —— 章叁链：大神力四愿（11 目，含神力之辩四回合）——
CHAIN3 = [
    ('问：何不赞六度赞大力', '问曰：佛何以不赞叹诸菩萨六度等诸功德',
     '——答：众生乐善法者赞功德，乐善法果报者赞大神力。'),
    ('地最牢固·无量随心', '复次，有人言：四大之名',
     '四大名实无边无尽——地广大载育万物最牢固；无量随人心说：罗睺阿修罗量大海不以为难。'),
    ('辩：地尘不可数', '问曰：一石土之微尘，尚难可数',
     '一石之尘尚难数，何况三千大千世界地尘？——答：声闻辟支佛尚不能知，诸佛大菩萨所知（法华喻）。'),
    ('辩：云何得此智', '问曰：云何行般若波罗蜜得是智慧',
     '——答：灭诸烦恼邪见戏论，入菩萨甚深禅定念智清净增广——则能分别一切诸色微尘。'),
    ('心力为大·散地微尘', '复次，有人为地为坚牢',
     '心无形质皆是虚妄——心力为大：行般若故散大地以为微尘；诸法实相不异但智有优劣。'),
    ('水为最大', '复有人言：一切诸物中，水为最大',
     '大地上下四边无不有水——护世天主不节量天龙雨，则天地漂没。'),
    ('火为最大', '复有人言：火为最大',
     '水出处甚多而火能灭之——大火能烧万物能照诸闇。'),
    ('辩：火因风，云何相灭', '问曰：火因于风，乃得然炽',
     '火因风而炽，云何一吹令灭？——答：虽复相因，过则相灭。'),
    ('辩：口风甚少何能灭', '问曰：若尔者，火多无量，口风甚少',
     '火多无量口风甚少何能灭？——答：禅定得神通变身令大口风亦大；小金刚摧大山喻。'),
    ('怜愍众生制火', '复次，菩萨以火为害处广',
     '火为害处广怜愍众生故以神力灭之——三千世界成立甚难，福德智慧力能制之。'),
    ('风力最大', '复有人言：于四大中风力最大',
     '无色香味动相最大——如虚空无边风亦无边，生育成败皆由于风。'),
]

# —— 章肆链：一坐遍空·一毛举山（6 目）——
CHAIN4 = [
    ('问：何因缘故结坐', '问曰：菩萨以何因缘故，如是结加趺坐',
     '一坐遍满三千大千虚空，何所用处？——答见下三目。'),
    ('答：伏梵天憍慢', '答曰：以梵天王主三千世界',
     '梵天王主三千世界生邪见自以为大——见菩萨坐遍虚空则憍慢心息。'),
    ('神通巧方便', '又于神通力中巧方便故',
     '一能为多、多能为一，小能作大、大能作小——欲现希有难事故坐遍虚空。'),
    ('遮鬼神恼乱·难陀龙王', '亦为遮诸鬼神龙王恼乱众生故',
     '难陀婆难陀龙王欲破舍婆提城雨诸兵杖毒蛇——目连端坐遍满虚空制之。'),
    ('问：何以举须弥山', '问曰：菩萨何以故举须弥山及诸山',
     '何故举山过他方无量世界？——答：不必有举者，明菩萨力能举耳。'),
    ('庄严世界·法华平地', '复次，诸菩萨为佛当说法故',
     '为佛说法先庄严三千大千世界除诸山令地平整（法华）；现希有事令众生发阿耨菩提心。'),
]

# —— 章伍链：一食供佛·令众生得圣果（9 目，含一食之辩二回合）——
CHAIN5 = [
    ('辩：一食供十方佛僧', '问曰：菩萨若以一食供养一佛及僧',
     '一食供一佛一僧尚难，何况十方恒沙佛僧？——答：供养功德在心不在事。'),
    ('辩：僧无一切智云何受', '问曰：诸佛有一切智故，皆见皆受',
     '僧无一切智，云何得见得受？——答：僧虽不见知而施者得福：遣使供养喻、慈三昧功德无量喻。'),
    ('涌泉喻·文殊一钵', '复次，诸菩萨无量无尽功德成就',
     '一食供养皆悉充足而不尽——如涌泉出而不竭；文殊以一钵欢喜丸供养八万四千僧。'),
    ('鬼神倍出喻', '复次，菩萨于此以一钵食供养十方诸佛',
     '十方佛前饮食之具具足而出——如鬼神得人一口之食，千万倍出。'),
    ('般若无碍心作无碍', '复次，菩萨行般若波罗蜜，得无量禅定门',
     '得无量禅定门、无量智慧方便门——般若无碍故菩萨心作亦无碍。'),
    ('须陀洹果二种', '须陀洹果有二种',
     '佛说三结断得无为果、阿毗昙八十八结断；信行法行住道比智——入八圣道流名「流·入」，堕圣人数。'),
    ('息忌伽弥·阿那伽弥', '“息忌”名一，“伽弥”名来',
     '息忌伽弥：从此死生天上，天上一来得尽众苦；阿那伽弥不来相——欲界死生色无色界漏尽不生。'),
    ('辩：今世中阴灭何以名不还', '问曰：今世灭阿那伽弥、中阴灭阿那伽弥',
     '今世灭、中阴灭亦不生色无色界，何以名阿那伽弥？——答：多生色无色界，以少从多。'),
    ('阿罗汉九种·无余涅槃', '阿罗汉，尽一切烦恼故',
     '九种阿罗汉（退法·不退法·死法·护法·住法·胜进法·不坏法·慧解脱·共解脱）；无余涅槃舍五众不复相续。'),
]

# —— 章陆链：布施得果·慧方便·三世佛功德（13 目，含慧方便之辩·佛功德之辩）——
CHAIN6 = [
    ('还修福行·施为初门', '菩萨摩诃萨知诸法实相无取无舍',
     '知实相无取无舍而行不可得般若——以大悲心还修福行；福行初门，先行布施。'),
    ('福田随心·舍利弗施佛', '菩萨行般若波罗蜜，智慧明利',
     '施物虽同福德多少随心优劣——舍利弗一钵饭上佛，佛回施狗问孰福多。'),
    ('辩：田妙何不得大福', '问曰：如汝说福田妙故得福多',
     '舍利弗施佛不得大福？——答：良田虽得福多不如心——心为内主田是外事。'),
    ('答：心为内主·亿耳一华', '答曰：良田虽复得福多，而不如心',
     '亿耳阿罗汉昔以一华施佛塔，九十一劫人天中受福——或时福在福田。'),
    ('般若心施·为涅槃施', '复次，又如以般若波罗蜜心布施',
     '般若心施无所著得大果；为涅槃施、大悲为度众生施亦得大报——生刹利乃至得佛。'),
    ('问：云何布施生刹利家', '问曰：云何布施得生刹利家乃至得佛',
     '——答：至心布施持戒生刹利家；著智慧经书不恼众生生婆罗门家。'),
    ('愿缘生天·四天王', '复次，布施时，以愿因缘故生天上',
     '少行布施闻四天王天心常志愿——命终生四天上；兜率生化乐他化自在逐层而上。'),
    ('闻法入圣道', '复次，有人布施佛及佛弟子',
     '布施佛及弟子从其闻说道法——心得柔软智慧明利，生八圣道分断三结得须陀洹。'),
    ('离欲层次', '复次，未离欲布施，生人中富贵',
     '未离欲施生人天；离欲生梵世广果；离色生无色；离三界为涅槃得声闻辟支佛道。'),
    ('辩：破三事应堕断灭', '问曰：慧方便者，能成就其事',
     '慧方便应成就其事——今破施者受者财物三事应堕断灭？答：得不可得堕断灭；不得不可得是慧方便。'),
    ('慧方便三义', '复次，布施时坏诸烦恼，是名慧方便',
     '坏诸烦恼·于众生起大悲心·回向无上菩提——如是等种种力是慧方便义。'),
    ('辩：三世佛功德不可得', '问曰：过去佛功德已灭，未来佛功德未有',
     '三世佛功德皆不可得，云何欲得？——答：不言欲得三世佛功德——自欲得如三世佛功德无所减少。'),
    ('缘：目连观诸佛世界', '答曰：诸佛世界种种，有净、不净、有杂',
     '诸佛功德皆等无多无少；目连求见佛面——佛令观三千世界：或说法或坐禅或乞食，种种佛事；白银七宝国土次第。'),
    ('佛土净秽随应度生', '以是故，当知释迦文佛',
     '释迦更有净世界如阿弥陀；弥陀亦有严净不严净世界——诸佛大悲彻骨髓，不以世界好丑随应度众生。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：六组攻防
ROUND_GROUPS = [
    ('四缘之辩', [
        ('问曰：如般若波罗蜜中，四缘皆不可得', '般若中四缘不可得？',
         '答：汝不知般若相——般若无所舍破毕竟清净；但除邪见不破四缘。'),
        ('问曰：若欲广知四缘义，应学阿毗昙', '应学阿毗昙？',
         '答：阿毗昙初学如得其实，求之转深入于邪见——般若不可得空无此失。'),
    ], '如般若波罗蜜中不可得空'),
    ('如法性实际之辩', [
        ('问曰：如、法性、实际，是三事为一、为异', '三事一异？',
         '答：皆是诸法实相异名——凡夫作常乐净实我邪观，佛弟子如法本相观。'),
        ('问曰：是三法印，般若波罗蜜中', '般若破三法印？',
         '答：着常颠倒故舍常，不着无常相是名法印——非谓舍常着无常为法印。'),
        ('问曰：声闻法中，何以不说是如、法性、实际', '声闻何以不说？',
         '答：声闻亦有说处但少——杂阿含十二因缘非佛作、舍利弗三问不答经。'),
        ('问曰：是处但说“如”、“法性”', '何处说实际？',
         '答：实际无因缘故不说——涅槃种种名字（离·妙·出）即是说实际。'),
        ('问曰：若未生法名为未有', '三世各异，云何一如？',
         '答：诸法实相中三世等一无异——如品：过去如未来如现在如，一如无有异。'),
    ], '答曰：诸法实相中，三世等一无异'),
    ('神力之辩', [
        ('问曰：一石土之微尘，尚难可数', '地尘不可数？',
         '答：声闻辟支佛尚不能知，诸佛大菩萨所知（法华喻）——无量随人心说。'),
        ('问曰：云何行般若波罗蜜得是智慧', '云何得此智？',
         '答：灭诸烦恼邪见戏论入菩萨甚深禅定——念智清净增广则能分别色微尘。'),
        ('问曰：火因于风，乃得然炽', '火因风，云何相灭？',
         '答：虽复相因，过则相灭。'),
        ('问曰：若尔者，火多无量，口风甚少', '口风甚少何能灭？',
         '答：禅定得神通变身令大口风亦大——小金刚能摧破大山。'),
    ], '复次，菩萨以火为害处广'),
    ('一食之辩', [
        ('问曰：菩萨若以一食供养一佛及僧', '一食供十方佛僧？',
         '答：供养功德在心不在事——大心供养不以远近为碍，诸佛皆见皆受。'),
        ('问曰：诸佛有一切智故，皆见皆受', '僧无一切智云何受？',
         '答：僧虽不见知而施者得福——如遣使供养彼人、慈三昧于众生无所施而功德无量。'),
    ], '复次，诸菩萨无量无尽功德成就'),
    ('慧方便之辩', [
        ('问曰：慧方便者，能成就其事', '破三事应堕断灭？',
         '答：有二种不可得——得不可得堕断灭；不得不可得是慧方便，不堕断灭。'),
    ], '复次，布施时坏诸烦恼，是名慧方便'),
    ('佛功德之辩', [
        ('问曰：过去佛功德已灭，未来佛功德未有', '三世佛功德不可得？',
         '答：不言欲得三世佛功德——自欲得如三世佛功德无所减少；诸佛功德皆等无多无少。'),
        ('问曰：若尔者，何以言“阿弥陀佛寿命无量', '弥陀寿命无量？',
         '答：诸佛世界净秽不同——目连观三千世界种种佛事；释迦亦有净土，弥陀亦有秽土。'),
    ], '以是故，当知释迦文佛'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：如般若波罗蜜中，四缘皆不可得',       # 以空难四缘
    '问曰：若欲广知四缘义，应学阿毗昙',         # 应学阿毗昙
    '问曰：是三法印，般若波罗蜜中',             # 般若破三法印
    '问曰：若未生法名为未有',                   # 三世各异难一如
    '问曰：实际即是涅槃，为涅槃故佛说十二部经', # 实际无因难
    '问曰：一石土之微尘，尚难可数',             # 地尘不可数
    '问曰：火因于风，乃得然炽',                 # 相因相灭难
    '问曰：若尔者，火多无量，口风甚少',         # 口风甚少难
    '问曰：菩萨若以一食供养一佛及僧',           # 一食难信
    '问曰：诸佛有一切智故，皆见皆受',           # 僧无一切智
    '问曰：今世灭阿那伽弥、中阴灭阿那伽弥',     # 名相相违
    '问曰：如汝说福田妙故得福多',               # 舍利弗施佛相违
    '问曰：慧方便者，能成就其事',               # 破三事应断灭
    '问曰：过去佛功德已灭，未来佛功德未有',     # 三世佛功德不可得
    '问曰：若尔者，何以言“阿弥陀佛寿命无量',    # 弥陀寿命无量相违
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('答曰：诸佛世界种种，有净、不净、有杂', '纯以七宝为地'),  # 目连观诸佛世界（三十三天品经）
]
CUES = ()

PREF_LEADS = {}

# 节开篇之问（升级为问卡；回合首问由程序自动加入）
QCARD_ANCHORS = [
    '问曰：如般若波罗蜜中，四缘皆不可得',           # 壹章核心之问
    '问曰：如、法性、实际，是三事为一、为异',       # 贰章开篇之问
    '问曰：佛何以不赞叹诸菩萨六度等诸功德',         # 叁章开篇之问
    '问曰：菩萨以何因缘故，如是结加趺坐',           # 肆章开篇之问
    '问曰：菩萨何以故举须弥山及诸山',               # 举山之问
    '问曰：菩萨若以一食供养一佛及僧',               # 伍章开篇之问
    '问曰：慧方便者，能成就其事',                   # 慧方便之问
    '问曰：过去佛功德已灭，未来佛功德未有',         # 陆章开篇之问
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

# ---------------- 4. 渲染（与模板一致；qcard 补链号轨；【经】后连续经文块） ----------------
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
    assert len(TERMS) >= 40, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 44 条

    # ---- 卷内定位（十组【经】/【论】） ----
    i_title = find(blocks, '大智度论释初品中四缘')            # 卷首标题
    J = []
    st = 0
    for _ in range(10):
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_volend = find(blocks, '大智度论卷第三十二')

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

    caption_set = {i_title}

    def voice_of(i, b):
        o = b['orig']
        if '\n' in o: return 'verse'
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
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                H.append(lemma_card_html({'orig': o[len('◎【经】'):].strip(), 'trans': b['trans']}))
                continue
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
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第三十二 终 ——</div>')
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

    # 大节边界
    i_ru    = find(blocks, '“诸法如”，有二种')                # 贰章起点（如法性实际）
    i_shen  = find(blocks, '问曰：佛何以不赞叹诸菩萨六度')    # 叁章起点（大神力）
    i_zuo   = find(blocks, '问曰：菩萨以何因缘故，如是结加趺坐')  # 肆章起点（一坐一毛）
    i_shi   = find(blocks, '问曰：菩萨若以一食供养一佛及僧')  # 伍章起点（一食·圣果）
    i_shi2  = find(blocks, '菩萨摩诃萨知诸法实相无取无舍')    # 陆章起点（布施·慧方便）

    # —— 壹 四缘 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>四缘 · 般若之辩</h2>
    <span class="meta">十三目 · 一辩 · 约{chars(0, i_ru)}千字</span></div>
    <p class="lead">【经】欲知诸法因缘次第缘缘缘增上缘。【论】因缘摄五因（相应共生自种遍报）、次第缘除罗汉末心、缘缘增上缘摄一切法；<b>四缘之辩</b>——以空难缘三连难，答「<b>般若无所舍破，但除邪见不破四缘</b>」；水中月喻：<b>但破可取，不破可见</b>。</p>''')
    emit_range(0, i_ru - 1)
    H.append('</section>')

    # —— 贰 如·法性·实际 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>如 · 法性 · 实际</h2>
    <span class="meta">二十二目 · 一辩 · 约{chars(i_ru, i_shen)}千字</span></div>
    <p class="lead">【经】欲知诸法如法性实际。【论】如＝各各相与实相；法性＝<b>同为一空</b>（黄石金性喻·水性归海喻）；实际＝<b>以法性为实证</b>；<b>如法性实际之辩</b>五回合（三事一异·三法印·声闻何以不说·何处说实际·三世一如）——诸法中皆有涅槃性收束。</p>''')
    emit_range(i_ru, i_shen - 1)
    H.append('</section>')

    # —— 叁 大神力四愿 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>大神力四愿</h2>
    <span class="meta">十一目 · 一辩 · 约{chars(i_shen, i_zuo)}千字</span></div>
    <p class="lead">【经】数地尘·一分毛举海水·一吹灭火·一指障风。【论】<b>神力之辩</b>四回合；<b>无量随人心说</b>、<b>心力为大</b>（散大地为微尘）；水火风孰最大——菩萨怜愍众生故以神力制之。</p>''')
    emit_range(i_shen, i_zuo - 1)
    H.append('</section>')

    # —— 肆 一坐遍空·一毛举山 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>一坐遍空 · 一毛举山</h2>
    <span class="meta">六目 · 约{chars(i_zuo, i_shi)}千字</span></div>
    <p class="lead">【经】一结加趺坐遍满三千大千虚空·一毛举百亿须弥山。【论】伏梵天憍慢、<b>遮鬼神恼乱</b>（难陀龙王欲破城·目连端坐遍满虚空）；庄严世界为佛说法（法华平地）。</p>''')
    emit_range(i_zuo, i_shi - 1)
    H.append('</section>')

    # —— 伍 一食供佛·令众生得圣果 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>一食供佛 · 令众生得圣果</h2>
    <span class="meta">九目 · 一辩 · 约{chars(i_shi, i_shi2)}千字</span></div>
    <p class="lead">【经】一食供十方恒沙佛僧·令众生得四沙门果。【论】<b>一食之辩</b>——<b>供养功德在心不在事</b>（遣使喻·慈三昧喻）；涌泉喻、文殊一钵供八万四千僧、鬼神倍出喻；须陀洹二种、息忌伽弥·阿那伽弥、<b>阿罗汉九种</b>与无余涅槃。</p>''')
    emit_range(i_shi, i_shi2 - 1)
    H.append('</section>')

    # —— 陆 布施得果·慧方便·三世佛功德 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>布施得果 · 慧方便 · 三世佛功德</h2>
    <span class="meta">十四目 · 二辩 · 约{chars(i_shi2, i_volend + 1)}千字</span></div>
    <p class="lead">【经】布施分别得果·慧方便具足六度·欲得三世佛功德。【论】<b>福田不如心</b>（舍利弗施佛·亿耳一华九十一劫）；<b>慧方便之辩</b>——不得不可得，不堕断灭；<b>佛功德之辩</b>——诸佛功德皆等，目连观诸佛世界（缘），<b>净秽随应度生</b>收卷。</p>''')
    emit_range(i_shi2, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 四缘·般若之辩', CHAIN1),
                             ('sec-2', '贰 如·法性·实际', CHAIN2),
                             ('sec-3', '叁 大神力四愿', CHAIN3),
                             ('sec-4', '肆 一坐遍空·一毛举山', CHAIN4),
                             ('sec-5', '伍 一食供佛·圣果', CHAIN5),
                             ('sec-6', '陆 布施·慧方便·佛功德', CHAIN6)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷三十二已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷三十二）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 32  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十二</b>（四缘）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>初品义理大厦的<b>收束地带</b>：释「四缘」（因缘·次第缘·缘缘·增上缘），随后<b>如·法性·实际</b>三个实相异名，再以<b>大神力四愿</b>、一坐遍空、一毛举山、一食供佛、令众生得圣果、布施得果与慧方便收尾——卷三十四之后全书转入般若正说。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：破而不破，与一串神迹</h3>
    <p>「般若中四缘不可得」与「欲知四缘当学般若」表面矛盾——眼目在<b>但破可取，不破可见</b>（水中月喻）。神迹一串：数地尘、一分毛举海水、一吹灭火、一毛举百亿须弥山、一食供十方佛僧——<b>供养功德在心不在事</b>。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替十组，经文出「经文卡」或「经」声部。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章四缘体与四缘之辩（20 分钟）→ ② 贰章精读「如法性实际之辩」与金性喻（20 分钟）→ ③ 叁章神力之辩选读（10 分钟）→ ④ 肆伍章抓「在心不在事」与文殊一钵（15 分钟）→ ⑤ 陆章抓「不得不可得」与目连观佛土（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">但破可取，不破可见</div><div class="sub">四缘与般若的表面矛盾</div><div class="tap">点击展开</div></div>
    <div class="back">般若说四缘不可得，又说欲知四缘当学般若——矛盾吗？般若无所舍、无所破，毕竟清净：凡夫法颠倒虚诳故有四缘；菩萨观四缘如幻化，但破「可取」之执，不破「可见」之用——如水中月不可手捉而可见。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">如·法性·实际皆实相异名</div><div class="sub">三世一如·皆有涅槃性</div><div class="tap">点击展开</div></div>
    <div class="back">空有差品是「如」，同为一空是「法性」（黄石金性喻），入法性处是「实际」。诸法实相中三世等一无异；如一切色法皆有空分，诸法中皆有涅槃性——行般若知此，不堕断常二边。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">功德在心不在事</div><div class="sub">慧方便不堕断灭</div><div class="tap">点击展开</div></div>
    <div class="back">一食供十方恒沙佛僧，僧无一切智云何得受？——施者大心不以远近为碍，如遣使供养彼人不得而施福已成。慧方便破施者受者财物三事：得不可得堕断灭，不得不可得是慧方便——坏烦恼、起大悲、回向菩提。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="汝不知般若相——般若于一切法无所舍无所破毕竟清净。凡夫法颠倒虚诳故说有四缘；菩萨观四缘如幻化、无定性可取故不可破。般若但除邪见而不破四缘——如水中月但破可取不破可见。"><b>问一</b>般若中说四缘不可得，为何又说「欲知四缘当学般若」？</div>
  <div class="qz" data-a="皆是「诸法实相」的异名：各各法空、空有差品是「如」；同为一空是「法性」；以法性为实证、入处是「实际」。诸法实相中三世等一无异——过去如、未来如、现在如，一如无有异。"><b>问二</b>如、法性、实际三事是一是异？</div>
  <div class="qz" data-a="有二种不可得：得不可得，堕于断灭；不得不可得（不见施者受者财物可得而能行施）是慧方便，不堕断灭。布施时坏诸烦恼、起大悲心、回向阿耨菩提——皆是慧方便。"><b>问三</b>慧方便「破」施者受者财物三事，为何不堕断灭？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十三</b>　释「到彼岸」义：何以名波罗蜜？五度皆以般若为导方能到岸——初品义理大厦在此落成，全书随后转入般若正说。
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
<div class="credits">生成自 split/32.md 双语对勘版与 split/32.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十二（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d32-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d32-trans')}catch(e){}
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
<title>大智度论 · 卷三十二 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷三十二：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第三十二</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">四缘义 — 如·法性·实际 — 大神力四愿 — 一坐遍空·一毛举山 — 一食供佛·圣果 — 布施慧方便·三世佛功德</div>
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
