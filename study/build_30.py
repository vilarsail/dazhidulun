#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷三十 教学页生成脚本
（本文件由 skill 模板 assets/build_template.py 全新复制后改写语义层与文案，
 引擎部分沿用模板既有的已验证实现：open_stack 回合防嵌套、find_from、
 qcard 链号轨、「◎【经】」同块特判——先例见 build_27/28/29。）

用法（在项目根目录运行）：
    python3 study/build_30.py split/30.md split/30.notes.md study/30.html

数据：
    split/30.md        原文＋白话逐段对照
    split/30.notes.md  ① 术语　释义……（43 条，本卷实际 43 条）
输出：
    study/30.html      单文件自包含教学页（一卷一页）

卷三十结构（通读 split/30.md 后手工标注；两个释论小节：
善根供养义第四十六＋诸佛称赞其名释论第四十七；
八组【经】/【论】交替，其中卷中一组「◎【经】＋经文」同块须特判）：
    章壹   善根供养义——值佛当供养（须摩提·萨陀波仑）；因中说果／果
           中说因；财供养法供养俱摄；供养尊重恭敬赞叹随义释；福德从
           心（阿育王重土奉佛）；随时随宜；神通供养；法供养六波罗蜜
    章贰   满一切众生所愿——供养诸佛次满愿（商主入海·小王供大王）；
           可得不可得二愿；下中上三愿；不舍一人层层递退；频头居士大
           施（缘）；佛真身见者无愿不满；释迦示现受人法；不满如不与
           毒食；维摩佛国本净；「满一切」名字一切非实一切（法句偈）；
           罗频周比丘七日乞食（缘）；释饮食衣服灯烛诸物；檀能满愿何
           言学般若
    章叁   立六波罗蜜——三种利乐之次第；三种庄严；罪障不得施教修福
           业；众生假名分类总列；六道之辩五回合（修罗力与天等·经说
           五道·善法三果·近道难故在人下·形似人天别立）；立檀（贫为
           大苦·施开三乐）；立尸罗（赞戒十喻）；立羼提（忍三念·众生
           忍法忍）；立毗梨耶（精进诸相·赞佛果劝发心）；立禅（弃小乐
           得大乐·禅发神通）；立般若（慧眼·慧刀断生死连锁）
    章肆   佛田殖福——三善根针线喻；佛为第一福田（好药无良医喻）；
           佛田清净（三十七品沟港·十力垣墙）；「不尽」破二难：灯焰
           生灭不名灭·喻如涅槃非即涅槃（三解脱门）
    章伍   诸佛称赞其名——毕竟空云何求称赞（佛法二门·求决定知阿鞞
           跋致）；唯佛能如实赞；平等中云何赞叹；两极圆融奇特功德；
           生身肉眼大施；无所得行；暗夜独观实相；深法不疑；精进超越
           九劫；不取涅槃久住生死（文殊维摩等）
    章陆   一念遍至·一音遍闻·佛国不断——五不可思议佛力最（金翅鸟
           破壳喻）；转大小转久暂；因中说果；音声之辩三回合（与佛何
           异·阎浮提何不闻·既常遍满何不常闻）；音声三种；念佛三昧
           得闻；佛国不断（王立太子喻）；内因外缘（日出盲者不见）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；重复【经】/【论】标记用
find_from「自某块起向后」查找；「◎【经】＋经文」同块特判为分隔条＋经文卡。
标注取舍（宁保守）：
  · 频头居士大施一段：前半辨凡夫二乘菩萨施异、后半叙事，因同块不可
    拆分，整段标「缘」并以领读注明前半义理（罗频周比丘独段整标「缘」）；
  · 他宗问难判定：以佛难菩萨、众生有边、六道之辩五回合、以无常难不
    尽、以空难求称赞、以平等难赞叹、一弹指难神通、经验事实难梵声、
    何故作愿、贵佛国贱无佛国、以檀难般若等十八处标「问难」；其余
    「云何／何以」释经问为论主设问；
  · 「六道之辩」五回合与「音声之辩」三回合为嵌套攻防；
  · 问答对多以「问—答」合为一链目（锚点取问段），答段随后自然成段。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
if len(sys.argv) >= 4:
    SRC, NOTES, OUT_PATH = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    SRC   = os.path.join(BASE, 'split', '30.md')
    NOTES = os.path.join(BASE, 'split', '30.notes.md')
    OUT_PATH = os.path.join(BASE, 'study', '30.html')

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

# ---------------- 2. 语义标注层 ◆ 卷三十（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：善根供养义（9 目）——
CHAIN1 = [
    ('值佛当供养', '菩萨既得不离诸佛',
     '得值佛须有供具：须摩提买华供然灯佛、萨陀波仑卖身供师——佛虽不须，菩萨心得具足（农夫得田无种子喻）。'),
    ('因中说果·果中说因', '“诸善根”者，所谓善根果报',
     '「善根供养」是以因说果——如言食金、见好画言好手；供养之具由善根业得，故名为善根。'),
    ('问：何不直说华香', '问曰：若尔者，何不即说华香等',
     '答：供养具有二种——直说华香则不摄法供养，说善根则财、法俱摄。'),
    ('供养·尊重·恭敬·赞叹', '“供养”者，若见、若闻诸佛功德',
     '见闻佛德敬奉为供养；尊、重、恭、敬、赞、叹逐字释；「随意成就」＝须花即至。'),
    ('问：何以随意求索', '问曰：菩萨遇得便以供养',
     '答：福德从心——阿育王小儿以所重土奉佛，得一日八万塔报；以所贵重物供养，得福倍增。'),
    ('随时随宜供养', '复次，随时所宜',
     '寒施薪火被褥、热施冰水凉室、风雨送供——随时、随地、随人所宜。'),
    ('知佛无所须·为化导故', '复次，随意供养者',
     '上根菩萨知佛无所须、诸物如幻无相，为教化众生故随其所重而供养。'),
    ('神通供养（财供养）', '复有菩萨得甚深禅定',
     '神通力雨华雨珠雨如意珠、以身作灯炷——上妙财供养。'),
    ('法供养：行六波罗蜜', '又菩萨行六波罗蜜',
     '行六度、得无生忍、住十地神力灭地狱火令饿鬼饱满——法供养；结「当学般若」。'),
]

# —— 章贰链：满一切众生所愿（21 目）——
CHAIN2 = [
    ('问：满愿以何次第', '问曰：有何次第，欲满一切众生愿',
     '问—答：菩萨业二种——先供养诸佛得无量福，持此福度生满愿（商主入海、小王供大王二喻）。'),
    ('问：实能满一切愿不', '问曰：菩萨实能满一切众生愿不',
     '两难：悉满则余佛菩萨何所利益？不悉满何故经说？——答：愿有可得、不可得二种。'),
    ('可得愿分世间出世间', '可得愿有二种',
     '经文列饮食卧具灯烛——知此处满的是世间愿。'),
    ('问：何以与易得愿', '问曰：菩萨何以故与众生易得愿',
     '答：愿分下中上——先今世乐、次后世乐、终涅槃因缘；众生多着今乐，说多则摄少。'),
    ('不舍一人，层层递退', '复次，此经前后多说后世涅槃道',
     '不堪大乘与二乘道，不堪二乘与十善四梵行，都不乐者与今世饮食——菩萨常与利益，不应有舍。'),
    ('频头居士大施（缘）', '复次，凡夫虽能与人饮食等',
     '前半辨凡夫二乘菩萨施异；檀波罗蜜业报为大长者：开四门、鸣鼓放光，虚空雨百味食恣众生取。'),
    ('恣愿之后，说法离食', '恣众生所欲已，然后说法',
     '满愿非目的——说法令离四食，皆住阿鞞跋致。'),
    ('问：佛尚不满，菩萨能满？', '问曰：佛在时，众生尚有饥饿',
     '以佛难菩萨。答：十地菩萨入首楞严三昧现八相成道度生——菩萨利益如是，何况于佛。'),
    ('佛真身：见者无愿不满', '而佛身有二种',
     '真身遍虚空、音声遍十方，三乘不能持、十住菩萨能受——见法身者三毒苦灭，无愿不满。'),
    ('释迦示现受人法', '复次，释迦文尼佛',
     '王宫受身现寒热饥渴老病死，内心智慧神德与真佛正觉无异。'),
    ('不满的深意：不与毒食', '欲满众生所愿，悉皆能满',
     '世世满衣食不免苦——今以涅槃常乐益之；如怜所亲，不与杂毒美食。'),
    ('维摩：佛国本净', '复次，有人言：释迦牟尼佛已满',
     '佛足指案地七宝庄严——为多怒害者现佛国异；龙王等心降雨，饿鬼视之炭火。'),
    ('问：满一切则众生有边', '问曰：若能满一切众生愿者',
     '若众生皆满愿，何来饥寒？——答：「满一切」名字一切，非实一切。'),
    ('应得杖者言一切', '虽言“一切畏杖痛”',
     '法句偈「一切畏杖痛」对应得杖者说——无色色界欲界皆有不受杖者；菩萨心无齐限，众生罪厚障故不得。'),
    ('缘：罗频周比丘乞食', '如舍利弗弟子罗频周比丘',
     '七日乞食不得：目连护食化泥、舍利弗与食口合，佛持食乃得——佛福德无量故；为说四谛证阿罗汉。'),
    ('薄福极重，佛不能救', '有薄福众生，罪甚此者',
     '佛知众生不可得、深达法性，心常寂灭不取可度不可度相——众生罪故不得，菩萨无咎。'),
    ('释饮食', '“饮、食”者，略说粗、细二种',
     '施揣食即与三食；饮分草木酒浆——人天饮食各随所食皆饱满。'),
    ('释衣服·涂香·乘·房舍', '“衣服”者，衣有二种',
     '衣分众生生草木生，天衣自然树出；涂香、乘、房舍逐一释。'),
    ('释灯烛·诸物', '“灯烛”者，所谓脂膏',
     '灯烛即脂膏苏油明珠；「诸物」统摄一切所需，不可具说。'),
    ('问：何不说烧香妙华', '问曰：此中何以不说烧香、妙华等',
     '答：「诸物」已摄；华非常有利益少，烧香热时为患，涂香寒热通用故独说涂香。'),
    ('问：檀能满愿，何言学般若', '问曰：若行檀波罗蜜',
     '本节收束之问。答：满十方六趣众生愿非布施能办——般若破远近相，弹指化无量身遍至十方。'),
]

# —— 章叁链：立六波罗蜜（30 目，含六道之辩五回合）——
CHAIN3 = [
    ('问：立六度次第何因缘', '问曰：是义次第有何因缘',
     '答：三种利三种乐——前说今世利乐，此说后世、出世利乐，故令众生住六波罗蜜。'),
    ('三种庄严', '复次，先以衣服、华香等庄严其身',
     '前以衣服庄严身，今以功德庄严心——衣服七宝、福德、道法三种庄严具足无过。'),
    ('罪障不得施，教修福业', '复次，前说虽有大施',
     '饿鬼食变炭火——菩萨设方便教自行自得，善知因缘不可强得。'),
    ('问：何故但说恒河沙', '问曰：菩萨志愿令十方',
     '答：随听法者所闻；新发意闻无边无量则致乱——「如恒河沙」即无边无量数。'),
    ('众生是假名', '“众生”者，于五众',
     '于五蕴十八界十二入等假名众生；有色无色、足数、贤圣凡夫、三界分类总列。'),
    ('欲界众生十种', '欲界众生者，有三种',
     '善根三品：上天、人中富、人中贫；不善三品：地狱畜生饿鬼——欲界十处总列。'),
    ('鬼有二种', '鬼有二种：弊鬼、饿鬼',
     '弊鬼如天受乐为饿鬼主；饿鬼腹如山谷咽如针，火从口出食飞蛾——种种饿鬼。'),
    ('六欲天', '六欲天者，四王天等',
     '四王天等六天，中间别有持璎珞、戏忘、心恚、鸟足、乐见——皆六天所摄。'),
    ('六道之辩起：十一种？', '有人言：欲界众生，应有十一种',
     '有人主张五道外益阿修罗道为十一种——引出本卷五回合攻防。'),
    ('辩：修罗应摄鬼道？', '问曰：阿修罗即为五道所摄',
     '难：修罗非天非人非畜——应鬼道摄。答：其力与三十三天等，受乐似天、多归信佛，何得饿鬼摄！'),
    ('辩：经说五道，何言六道？', '问曰：经说有五道，云何言六道',
     '难：经说五道。答：佛去久远部部不同；《法华》说六趣；善三恶三各三品——六道于义无违。'),
    ('辩：善法亦有三果？', '问曰：善法亦有三果',
     '难：善法下为人中为天上涅槃。答：涅槃非报；此处只论受身善法——上分天中分人下分修罗。'),
    ('辩：力与天等，何言善下分？', '问曰：汝自说阿修罗与天等力',
     '难：自相矛盾。答：修罗结使覆心、心多邪曲，近道难故在人下——如金翅鸟力大属畜生。'),
    ('辩：金翅鸟畜生摄，修罗何以别立？', '问曰：若龙王、金翅鸟',
     '难：同类何以异摄？答：龙王傍行形同畜生；修罗形似人天、力势又大——别立六道。'),
    ('收束欲界众生', '是为略说欲界众生',
     '色界无色界众生，如后品中说——六道之义至此立定。'),
    ('立檀：贫为大苦', '立檀波罗蜜者',
     '菩萨劝布施：莫因贫作恶堕三恶道——众生闻已舍悭贪。'),
    ('毁呰悭贪', '复次，菩萨于众生前，种种因缘',
     '悭贪自惜不能用、见求心浊色变——现身丑陋、后世贫贱、堕恶道。'),
    ('施为善导开三乐', '复次，生死轮转利益之业',
     '布施开天上人中涅槃三乐；破悭结、灭瞋恼、除憍慢、裂疑网——涅槃门开。'),
    ('檀为佛道初门', '复次，非但开三乐而已',
     '六波罗蜜是佛道，檀为初门余行随从。'),
    ('立尸罗：赞戒十喻', '立尸罗者，菩萨于众生前',
     '戒为大藏·大护·庄严·大船·大乘·良药·善知识·智梯——修净戒者如意珠应念时得。'),
    ('立羼提：忍为利器', '住羼提者，于众生前',
     '忍为出家力、大铠、良药、大胜、大藏、大舟——猪揩金山，益发其明。'),
    ('忍辱三念', '行者当作是念',
     '以瞋报彼则为自害；骂者如被鬼持非其本心；视之如父母视婴孩——诃瞋生慈入众生忍。'),
    ('众生忍→法忍', '入众生忍中已',
     '机关木人内无有主——无作者无骂者无受者，毕竟空故；法亦如是，即得法忍。'),
    ('立毗梨耶：精进诸相', '立毗梨耶者，教众生言',
     '精进二相三相四相——如火得风助乃炽，道法精进乃至得佛道。'),
    ('赞佛果劝发心', '复次，菩萨见有未发',
     '赞佛果万德令发无上道心；行五波罗蜜贯穿不息，即是毗梨耶波罗蜜。'),
    ('递退教化', '若不发大乘心者',
     '不堪大乘与辟支佛，次声闻、无色定、色界禅、十善人天——莫自懈怠空无所得。'),
    ('立禅：弃小乐得大乐', '立禅者，菩萨于众生前',
     '禅乐清净内乐自在；田夫弃少种获大果、少钩饵得大鱼——得禅乐反观欲乐如从狱出。'),
    ('禅发神通', '复次，禅定名实智初门',
     '如灯在密室其明得用；四无量神通辩才，瓦石成如意珠、足指按地天地大动。'),
    ('立般若：慧眼', '立般若波罗蜜者',
     '智慧第一名慧眼——无慧眼虽有肉眼犹是盲；慧刀断无始生死连锁，得一切智。'),
    ('不以口教', '众生闻已，住般若波罗蜜',
     '或现神足光明、梦中作缘令其觉悟——化导不拘一途；结「当学般若」。'),
]

# —— 章肆链：佛田殖福（6 目）——
CHAIN4 = [
    ('三善根·针线喻', '“善根”者，三善根',
     '无贪无瞋无痴为善法本；香华不定以善心供养故名善根——布施如针，福如綖，缝非针。'),
    ('释「一」「佛田」「殖」', '“一”者：若华、若香、若灯明',
     '一一供养乃至一念智慧皆可殖于佛田；佛田摄在世形像舍利乃至但念佛；殖＝专心坚着。'),
    ('问：何以独言佛田', '问曰：经言种种福田',
     '答：佛具十力四无畏十八不共法故第一福田；法宝虽为佛师，无佛说则无用——如好药无良医。'),
    ('佛田清净·福无尽', '复次，佛田能获无量果报',
     '余田言无量而有差降，佛田第一；拔秽草、净戒平地、大慈悲良美、三十七品沟港、十力垣墙——殖此田福无尽。'),
    ('问：福从缘生何得不尽', '问曰：一切有为法，无常相故',
     '以无常难不尽。答：乃至得佛中间不尽；灯焰焰生灭不名灭，脂尽炷灭乃名灭。'),
    ('问：涅槃不尽福亦不尽', '问曰：若尔者，涅槃不尽',
     '再难。答：福德以智慧力令如涅槃毕竟空——喻如涅槃非即涅槃；三解脱门观世间亦毕竟空。'),
]

# —— 章伍链：诸佛称赞其名（11 目）——
CHAIN5 = [
    ('问：毕竟空云何求称赞', '问曰：菩萨若观诸法毕竟空',
     '本节开篇之问：已破憍慢云何求赞？何反求佛供养？——答：佛法二门，求赞叹实为决定知阿鞞跋致。'),
    ('唯佛能如实赞', '复次，余人余众生',
     '偏爱但见德、偏瞋但见过；诸天三毒薄犹有谬失，二乘余气未尽——唯佛三毒及气永尽、成就一切智。'),
    ('问：平等中云何赞叹', '问曰：若诸佛出于三界',
     '佛视外道菩萨一等无异，云何独赞菩萨？——答：大慈悲引导故分别善人而赞，破魔所愿，令众生爱乐后皆成佛。'),
    ('问：云何赞叹', '问曰：云何赞叹',
     '答：如佛赞萨陀波仑——令众生入甚深法。'),
    ('佛赞奇特：两极圆融', '复次，佛赞叹菩萨言',
     '能观毕竟空亦有大慈悲；行生忍不见众生、住三解脱不断本愿——两极圆融甚为难有。'),
    ('生身肉眼大施', '复次，若菩萨未得无生忍',
     '未得忍未得通，生身肉眼内外所有悉能施与——入法位行苦行不足为难，此为希有。'),
    ('无所得行', '复次，若菩萨持戒清净具足',
     '不分别持破、精进懈怠一相、定乱不异、四句不生不灭——过诸语言心行处灭。'),
    ('暗夜独观实相', '复次，菩萨未得受记',
     '未受记不值佛不见贤圣，以正思惟观实相而不着——十方诸佛皆共赞叹。'),
    ('深法不疑·魔不能动', '复次，菩萨闻甚深无量无边',
     '闻甚深法虽自未得而定心信乐；魔作佛来诡说其意，意无增减。'),
    ('精进超越九劫', '复次，有诸菩萨一时发心',
     '释迦与弥勒等同时发心，精进力故超越九劫。'),
    ('不取涅槃，久住生死', '复次，若有菩萨具足菩萨事',
     '具足佛事而不取证，文殊维摩观音势至遍吉——变化无数身入生死教化，皆从般若生。'),
]

# —— 章陆链：一念遍至·一音遍闻·佛国不断（16 目，含音声之辩三回合）——
CHAIN6 = [
    ('一念遍至十方', '菩萨得身通变化力',
     '作十方恒河沙身一时能到——时少所到多云何？下起问答。'),
    ('答：五不可思议·佛力最', '答曰：《经》说：“五事不可思议”',
     '众生多少业果报禅力龙力佛力——佛力最不可思议；金翅鸟破壳即飞，无生忍破无明㲉。'),
    ('转大小·转久暂', '复次，菩萨一切无量世罪',
     '罪尽慧成：小能作大大能作小，千万劫为一日——维摩七夜为劫寿。'),
    ('问：五不可思议无菩萨', '问曰：前五不可思议中，无有菩萨',
     '答：因中说果——说佛力即摄菩萨；如言食金、见好画言好手。'),
    ('增长梵声相', '菩萨得六神通',
     '六神通增长梵声相——过三千大千世界，至十方恒河沙诸世界。'),
    ('辩：与佛音声何异', '问曰：若尔者，与佛音声何异',
     '答：菩萨音声有恒河沙数，佛音无有限数——目连试音极至西方，犹如对面。'),
    ('辩：阎浮提人何故不闻', '问曰：若尔者，佛常在国土聚落',
     '经验之难：远来听法何也？——答：音有密与不密二种，凡夫随近乃闻，圣者闻密。'),
    ('音声三种', '是佛菩萨音声有三种',
     '业果音声自然可得；神通力遍三千大千世界；佛音常遍十方虚空。'),
    ('辩：既常遍满，何不常闻？', '问曰：若佛音声常能遍满',
     '答：恶业覆故——如聋者不闻雷声，雷声无减；念佛三昧心得定，即得见佛闻法。'),
    ('欲得后二种音声', '菩萨于三种音声中',
     '三种中欲得神通、遍满二种，甚难希有；业果音声自然可得——结「当学般若」。'),
    ('佛世界不断', '“佛世界不断”者',
     '菩萨欲令国国相次，皆使众生发心作佛。'),
    ('问：一国次第十方次第', '问曰：言“次第”者',
     '二难：一国相次大悲何以不及余国？十方次第余佛菩萨何所利益？——答：大心旷远，诸佛菩萨各随因缘皆有其分。'),
    ('问：不称心何故作愿', '问曰：若事不称心，何故作愿耶',
     '明知度不尽，何苦发大愿？——答：欲令心愿旷大清净，如行慈三昧自得旷大清净。'),
    ('内因外缘', '如诸佛大菩萨力，皆能度一切众生',
     '佛外缘具足而众生内因不具——如大海水不能得用、饿鬼见水干竭；日出盲者不见，日无咎也。'),
    ('问：云何佛国不断', '问曰：云何佛世界因缘不断',
     '答：种种因缘赞佛道令发心行六度、各各作佛受记展转——如王立太子，国祚不断。'),
    ('问：何贵佛国贱无佛国', '问曰：何以贵有佛世界',
     '答：佛是庄严十方世界主；无佛国虽受乐不知佛恩、常闭三界狱——有佛国乃至畜生种福德，故愿佛世界不断。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：叁「六道之辩」五回合、陆「音声之辩」三回合
ROUND_GROUPS = [
    ('六道之辩', [
        ('问曰：阿修罗即为五道所摄', '修罗应摄鬼道？',
         '答：其力与三十三天等（释提桓因曾入藕根孔自藏）——受乐似天、多归信佛，故应立六道。'),
        ('问曰：经说有五道，云何言六道', '经说五道，何言六道？',
         '答：佛去久远部部不同；《法华》说六趣；善三恶三各三品——若善有二果恶有三果则相违。'),
        ('问曰：善法亦有三果', '善法亦有三果？',
         '答：涅槃非报故不应混说；此处只论受身善法——上分天、中分人、下分阿修罗。'),
        ('问曰：汝自说阿修罗与天等力', '力与天等，何言善下分？',
         '答：修罗结使覆心、心多邪曲，近道难故在人下——如龙王金翅鸟力大而属畜生。'),
        ('问曰：若龙王、金翅鸟', '金翅鸟畜生摄，修罗何以别立？',
         '答：龙王傍行形同畜生；修罗形似人天、力势又大——故别立六道。'),
    ], '是为略说欲界众生'),
    ('音声之辩', [
        ('问曰：若尔者，与佛音声何异', '菩萨梵声与佛何异？',
         '答：菩萨有恒河沙数，佛音无有限数——目连试音极至西方，犹如对面。'),
        ('问曰：若尔者，佛常在国土聚落', '阎浮提人何故不闻？',
         '答：音有密与不密二种——凡夫随近乃闻，圣者闻密音；菩萨得法性身闻六十种极远音。'),
        ('问曰：若佛音声常能遍满', '既常遍满，何不常闻？',
         '答：恶业覆故——聋者不闻雷声，雷声无减；念佛三昧心得定时罪垢不障，即得见佛闻法。'),
    ], '菩萨于三种音声中'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：菩萨实能满一切众生愿不',   # 两难：余佛菩萨何所利益
    '问曰：佛在时，众生尚有饥饿',     # 以佛难菩萨
    '问曰：若能满一切众生愿者',       # 满一切则众生有边
    '问曰：若行檀波罗蜜',             # 以檀难般若
    '问曰：阿修罗即为五道所摄',       # 六道之辩回合 1
    '问曰：经说有五道，云何言六道',   # 回合 2
    '问曰：善法亦有三果',             # 回合 3
    '问曰：汝自说阿修罗与天等力',     # 回合 4
    '问曰：若龙王、金翅鸟',           # 回合 5
    '问曰：一切有为法，无常相故',     # 以无常难不尽
    '问曰：若尔者，涅槃不尽',         # 再难：涅槃不尽福亦不尽
    '问曰：菩萨若观诸法毕竟空',       # 以空难求称赞
    '问曰：若诸佛出于三界',           # 以平等难赞叹
    '问曰：如《经》说：“一弹指顷有六十念”',  # 以理难一念遍至
    '问曰：若尔者，佛常在国土聚落',   # 经验事实难梵声
    '问曰：若佛音声常能遍满',         # 既常遍满何不常闻
    '问曰：若事不称心，何故作愿耶',   # 度不尽何故作愿
    '问曰：何以贵有佛世界',           # 贵佛国贱无佛国之难
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('复次，凡夫虽能与人饮食等', '频头居士为大檀越'),   # 频头居士大施（同块整段）
    ('如舍利弗弟子罗频周比丘', '即时比丘漏尽意解'),     # 罗频周比丘七日乞食
]
CUES = ()

PREF_LEADS = {}

# 节开篇之问（升级为问卡；回合首问由程序自动加入）
QCARD_ANCHORS = [
    '问曰：有何次第，欲满一切众生愿',   # 贰章开篇之问
    '问曰：是义次第有何因缘',           # 叁章开篇之问
    '问曰：经言种种福田',               # 肆章佛田之问
    '问曰：菩萨若观诸法毕竟空',         # 伍章开篇之问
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
    assert len(TERMS) >= 30, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 43 条

    # ---- 卷内定位 ----
    i_title   = find(blocks, '大智度论释初品中善根')          # 卷首标题
    i_tract47 = find(blocks, '大智度论初品中诸佛称赞其名')    # 称赞释论第四十七小节标题
    i_jing0   = find(blocks, '◎【经】')                       # 卷中「◎【经】＋经文」同块
    J = []
    st = 0
    for _ in range(7):                                        # 七段独立【经】
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_volend = find(blocks, '大智度论卷第三十')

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

    caption_set = {i_title, i_tract47}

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
                # 本卷「◎」与【经】标记同块：出分隔条＋经文卡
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
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第三十 终 ——</div>')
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

    # —— 壹 善根供养义 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>善根供养义（第四十六）</h2>
    <span class="meta">九目 · 约{chars(0, J[1])}千字</span></div>
    <p class="lead">【经】欲以诸善根供养诸佛。【论】供养之具从善根业得，故以因说果（食金·好画好手）；<b>财供养与法供养俱摄</b>——神通雨华以身作炷是财，行六度住十地是法；<b>福德从心</b>：阿育王以所重土奉佛得八万塔报。</p>''')
    emit_range(0, J[1] - 1)
    H.append('</section>')

    # —— 贰 满一切众生所愿 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>满一切众生所愿</h2>
    <span class="meta">二十一目 · 约{chars(J[1], J[2])}千字</span></div>
    <p class="lead">【经】欲满一切众生所愿。【论】先供佛后满愿之次第；愿分<b>可得不可得</b>、<b>下中上</b>三等；佛真身见者无愿不满，化而不满如<b>不与杂毒美食</b>；「满一切」<b>名字一切非实一切</b>（法句偈）——罗频周比丘七日乞食缘收束。</p>''')
    emit_range(J[1], J[2] - 1)
    H.append('</section>')

    # —— 叁 立六波罗蜜 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>立六波罗蜜 · 兼六道之辩</h2>
    <span class="meta">三十目 · 五回合 · 约{chars(J[2], J[3])}千字</span></div>
    <p class="lead">【经】欲使众生安住六波罗蜜。【论】众生假名分类总列；<b>六道之辩</b>五回合（本卷最精攻防：修罗力与天等、经说五道、善法三果、近道难故在人下、形似人天别立）；六度依次劝立——戒十喻、忍三念（众生忍→法忍）、精进诸相、禅乐、慧眼。</p>''')
    emit_range(J[2], J[3] - 1)
    H.append('</section>')

    # —— 肆 佛田殖福 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>佛田殖福 · 福德不尽</h2>
    <span class="meta">六目 · 约{chars(J[3], i_tract47)}千字</span></div>
    <p class="lead">【经】欲殖一善根于佛田至成佛不尽。【论】佛为第一福田（<b>好药无良医喻</b>）；佛田清净——三十七品沟港、十力垣墙；「不尽」破二难：<b>灯焰生灭不名灭</b>、<b>喻如涅槃非即涅槃</b>（三解脱门）。</p>''')
    emit_range(J[3], i_tract47 - 1)
    H.append('</section>')

    # —— 伍 诸佛称赞其名 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>诸佛称赞其名（第四十七）</h2>
    <span class="meta">十一目 · 约{chars(i_tract47, i_jing0)}千字</span></div>
    <p class="lead">【经】欲令十方诸佛称赞其名。【论】以空难求名——求赞叹实为<b>决定知阿鞞跋致</b>（佛法二门）；唯佛能如实赞；佛赞菩萨<b>两极圆融</b>、生身肉眼大施、暗夜独观实相——七重复次递进。</p>''')
    emit_range(i_tract47, i_jing0 - 1)
    H.append('</section>')

    # —— 陆 一念遍至·一音遍闻·佛国不断 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>一念遍至 · 一音遍闻 · 佛国不断</h2>
    <span class="meta">十六目 · 三回合 · 约{chars(i_jing0, i_volend + 1)}千字</span></div>
    <p class="lead">【经】三愿：【论】五不可思议<b>佛力最</b>（金翅鸟破壳喻）；<b>音声之辩</b>三回合（与佛何异·阎浮提何不闻·既常遍满何不常闻）——念佛三昧心得定即得见佛；佛国不断如<b>王立太子</b>；内因外缘——<b>日出盲者不见，日无咎也</b>。</p>''')
    emit_range(i_jing0, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 善根供养义', CHAIN1),
                             ('sec-2', '贰 满众生所愿', CHAIN2),
                             ('sec-3', '叁 立六波罗蜜·六道之辩', CHAIN3),
                             ('sec-4', '肆 佛田殖福', CHAIN4),
                             ('sec-5', '伍 诸佛称赞其名', CHAIN5),
                             ('sec-6', '陆 一念遍至·一音遍闻', CHAIN6)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷三十已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷三十）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 30  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三十</b>（善根供养·满众生愿）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>初品义理大厦接近落成：本卷两个释论小节——<b>善根供养义</b>（第四十六）与<b>诸佛称赞其名</b>（第四十七），中间穿插<b>满众生愿</b>、<b>立六波罗蜜</b>、<b>佛田殖福</b>三题。经文一愿接一愿（供养诸佛→满众生愿→立六度→佛田殖福→诸佛称赞→一念遍至→一音遍闻→佛国不断），论主逐一释「何以当学般若」。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：一场六道之辩与一串故事</h3>
    <p><b>五道还是六道？</b>——阿修罗该归哪一道，五回合攻防是本卷最精辩论。故事三则：须摩提买华供佛、<b>频头居士</b>虚空雨食、<b>罗频周比丘</b>七日乞食（目连护食化泥、佛持食乃得）。「日出盲者不见，日无咎也」是本卷义理收束。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替八组，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章善根供养（10 分钟）→ ② 贰章满愿：直奔「佛真身」「名字一切非实一切」与罗频周缘（25 分钟）→ ③ 叁章精读<b>六道之辩</b>五回合，其余六度劝立选读（25 分钟）→ ④ 肆章佛田三喻（10 分钟）→ ⑤ 伍陆章抓「决定知阿鞞跋致」「音声之辩」「内因外缘」（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">财法俱摄的善根供养</div><div class="sub">福德从心 · 佛田第一</div><div class="tap">点击展开</div></div>
    <div class="back">供养具有二种：财供养（华香乃至神通雨华、以身作灯炷）与法供养（行六度、得无生忍、住十地神力益众生）——说善根则财法俱摄。福德从心：所贵之物供佛得福倍增；佛具十力四无畏十八不共法故是第一福田——布施如针，福如綖，缝非针。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">名字一切，非实一切</div><div class="sub">佛不能满愿吗？</div><div class="tap">点击展开</div></div>
    <div class="back">「满一切众生愿」对应可得者说，非实一切：法句偈「一切畏杖痛」对应得杖者说；众生无量劫罪厚障故不能得——如聋者不闻雷声，雷声无减。佛世世满衣食愿而不免苦，今但以涅槃常乐益之——如怜所亲，不与杂毒美食。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">六道与内外因缘</div><div class="sub">本卷两处义理眼目</div><div class="tap">点击展开</div></div>
    <div class="back">六道之辩收束：阿修罗力与天等、形似人天、结使覆心近道难——故别立六道，善恶各三品各感三道。化度众生须内因外缘会合：佛外缘具足而众生内因不具，如日出盲者不见——是众生咎，非日（佛）咎。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="供养具从善根业得，故以因说果；供养具有二种：财供养与法供养——但说华香则不摄法供养，说善根则财、法俱摄。"><b>问一</b>经说「善根供养」，为何不直说华香而说其因？</div>
  <div class="qz" data-a="阿修罗力与三十三天等（曾破帝释令入藕根孔藏），受五欲乐与天相似、多归信佛；形似人天而结使覆心、近道难故在人下——善恶各三品各感三道，故别立六道。《法华》亦说六趣。"><b>问二</b>阿修罗为何不摄于五道，而要别立第六道？</div>
  <div class="qz" data-a="众生无量劫恶业覆故不闻——如聋者不闻雷声，雷声无减。佛音有密与不密二种：凡夫随近乃闻不密音，出世圣者能闻密音；念佛三昧心得定时罪垢不障，即得见佛闻法。"><b>问三</b>佛音声常遍满十方，众生为何听不见？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷三十一</b>　释「十八空」：内空外空内外空、空空大空第一义空……空亦复空——初品义理大厦的最高一层将在卷三十一展开。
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
<div class="credits">生成自 split/30.md 双语对勘版与 split/30.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三十（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d30-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d30-trans')}catch(e){}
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
<title>大智度论 · 卷三十 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷三十：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第三十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">善根供养 — 满众生愿 — 立六波罗蜜·六道之辩 — 佛田殖福 — 诸佛称赞 — 一念遍至·一音遍闻·佛国不断</div>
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
