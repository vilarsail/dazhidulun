#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷二十七 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_27.py split/27.md split/27.notes.md study/27.html

数据：
    split/27.md        原文＋白话逐段对照
    split/27.notes.md  ① 术语　释义……（39 条，本卷实际 39 条）
输出：
    study/27.html      单文件自包含教学页（一卷一页）

卷二十七结构（通读 split/27.md 后手工标注；【经】/【论】交替六次）：
    章壹   大慈大悲·佛道之根本——大与小之辨（四无量心慈悲为小）；何以但说
           慈悲为大（慈悲是佛道根本，无大慈大悲便早入涅槃）；两友代死、
           尸毗王救鸽喻；有漏之辩三回合（迦旃延法难 vs 离众生想生慈悲、
           众生缘法缘无缘）；收束：三昧王三昧所摄
    章贰   道慧·道种慧——二道门至十道门罗列（是为道种慧）；般若无相
           何以说种种道（万道归一道）；世间虚妄、如实知世间即是出世间
    章叁   一切智·一切种智——二种异解（无差别／总别·因果·略广）；三智
           配三乘（昼灯喻）；难：经说六度得一切智（答：六度即是道）；
           一切法是何（十二入、名色偈、二门至舍四句）；云何独佛得（佛
           于众生中第一）；释萨婆若多；得道时已具、何以重言（国王得位喻）
    章肆   断烦恼习——释烦恼习（久锁脚人、乳母衣垢气）；罗汉习气四例
           （难陀·舍利弗偈·迦叶·毕陵迦婆蹉）；八风不动（骂赞·马麦·空钵·
           醉象·外道论议）；同用无漏智习何有尽不尽（劫尽火）；断惑之辩
           六回合：但断习亦除烦恼／四说何者为实／久断者成佛时何所断／
           得无生忍能变化否／声闻摩诃衍两执皆错／三毒薄能集功德否；
           定论：得无生忍时断烦恼，得佛时断习
    章伍   菩萨位——菩萨位即无生法忍（亦般舟三昧、具足六度方便智）；
           顶堕之诫（取相分别爱着功德）；住顶；声闻正位与菩萨位（长者
           求药喻）；入位四法：发意·修行·大悲·方便（金翅鸟喻）
    章陆   过二乘地·住阿鞞跋致——菩萨最怖二乘非地狱（鸽坏舍摩梨树喻）；
           阿鞞跋致地即无生忍；实相大悲二法（大龙喻）；二种阿鞞跋致；
           得位因缘种种（如往生品中说）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；本卷【经】/【论】标记各六次，
分隔条与经文卡由模板机制自动处理；重复标记用 find_from「自某块起向后」
查找。多行偈颂按偈声部渲染，「又舍利弗自说偈言：」按对声部。
标注取舍（宁保守）：
  · 壹章两友代死、尸毗王救鸽嵌在「大名非佛所作」论段之内，不另标「缘」；
  · 肆章八风不动（骂赞、马麦、醉象、外道论议）是佛行谊叙事，整段标「缘」，
    止点落在段中「破是外道」之后（段末金喻收束随缘声部）；
  · 陆章鸽坏舍摩梨树喻嵌在「复次，菩萨初发意时」论段内，不另标「缘」；
  · 他宗问难判定：迦旃延（毘昙）三难与「三毒薄」之难（摩诃衍师护自宗）
    标「问难」；其余多为论主设问。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '27'
SRC   = os.path.join(BASE, 'split', '27.md')
NOTES = os.path.join(BASE, 'split', '27.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '27.html')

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

# ---------------- 2. 语义标注层 ◆ 卷二十七（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：大慈大悲（17 目）——
CHAIN1 = [
    ('大慈大悲：与乐拔苦', '大慈、大悲者，四无量',
     '大慈与一切众生乐，大悲拔一切众生苦——牢狱父子喻分判慈、悲。'),
    ('设问：何等是小慈小悲', '问曰：大慈、大悲如是',
     '四无量心中慈悲名为小；十八不共法次第中说、诸佛心中者名为大。'),
    ('设问：菩萨何以亦行大慈', '问曰：若尔者，何以言菩',
     '菩萨慈悲于佛为小于二乘为大——假名为大；佛真实最大。'),
    ('小但心念，大能与乐令脱', '复次，小慈，但心念与',
     '小慈实无乐事、小悲怜愍而已；大慈亦与乐事、大悲能令脱苦。'),
    ('复次：唯佛慈悲名大', '复次，凡夫人、声闻、辟支',
     '凡夫二乘菩萨慈悲皆名小，诸佛慈悲乃名为大。'),
    ('复次：大法中出，与三乐', '复次，大慈，从大人心中生',
     '大慈从十力四无畏等大法中出，破三恶道苦，与天乐人乐涅槃乐。'),
    ('复次：遍满十方，慈彻骨髓', '复次，是大慈遍满十方三世',
     '遍及昆虫、慈彻骨髓；有人代一切众生受苦，比佛慈悲不及一分。'),
    ('设问：佛心皆大，何独慈悲', '问曰：法在佛心中',
     '佛所有功德法应皆大故——慈悲非独大，是特说。'),
    ('设问再征：何以但说慈悲', '问曰：若尔者，何以但说慈',
     '既然皆大，经文为何独以「大」名慈悲？——引出下文根本答。'),
    ('答：慈悲是佛道之根本', '答曰：慈、悲，是佛道之根本',
     '见众生苦生慈悲然后发心；大悲力故久应得涅槃而不取证——无大慈悲便早入涅槃。'),
    ('复次：弃禅定乐，入聚落说法', '复次，得佛道时，成就无量',
     '得道弃舍清净禅乐，入城邑说法、忍骂詈乃至自作伎乐——皆大慈悲力。'),
    ('大名非佛所作：两友代死·尸毗王', '复次，大慈、大悲：大名非',
     '「大」是众生所名如师子大力不自言；两友代死、尸毗王救鸽——众生共名大慈大悲。'),
    ('设问：智慧说法何以不称大', '问曰：禅定等诸余功德',
     '智慧能令人得道何以不称大？——慈悲眼见耳闻人皆知，智慧无人能遍知。'),
    ('复次：慈悲可知，智慧难知', '复次，佛智慧细妙',
     '慈悲相可眼见耳闻一切杂类生信；智慧深妙唯得道人信受——如美药与苦药。'),
    ('引《持心经》：三十二种', '是大慈、大悲，如《持心经》',
     '大慈大悲有三十二种于众生中行；摄相缘如四无量心说。'),
    ('复次：不应以迦旃延法尽信', '复次，佛大慈大悲等功德',
     '上诸论议师用迦旃延法分别慈悲，判为有漏系法世间法——论主起而破之，下接三回合。'),
    ('收束：三昧王三昧所摄', '是大慈、大悲，佛三昧王三',
     '大慈大悲为佛三昧王三昧、师子游戏三昧所摄——略说义竟。'),
]

# —— 章贰链：道慧·道种慧（13 目）——
CHAIN2 = [
    ('道：一道与无量二道', '道名一道，一向趣涅槃',
     '道名一道，一向趣涅槃；复有无量二道门（恶善、世出世间、定慧、有漏无漏……）。'),
    ('三道门·佛道三种', '复有三道：地狱道',
     '三恶道、三善道、涅槃道三乘；佛道三种：波罗蜜道、方便道、净世界道。'),
    ('四道门·四圣种道', '复有四种道：凡夫道',
     '四乘、四谛、四沙门果、四正勤、四如意足、四行道、四禅——无量四道门。'),
    ('五道门·五法道门', '复有五种道：地狱道',
     '五轮回道、无学五众、五停心治道、五分法相——无量五法道门。'),
    ('六道门', '复有六种道：地狱道',
     '六道轮回、六和合、六神通、六波罗蜜道——无量六道门。'),
    ('七八九十道门', '复有七道：七觉意道',
     '七觉意、八正道、九次第定乃至十无学道——乃至一百六十二道门。'),
    ('收束：是为道种慧', '复有十道，所谓十无学道',
     '如是诸道尽知遍知，是为「道种慧」——本卷著名的「法门总目」。'),
    ('难：般若无相，何以说种种道', '问曰：般若波罗蜜是菩萨',
     '般若一相无相，何以繁列种种道？——答：万道皆入一道（诸法实相），为引导众生故分别说。'),
    ('答：万道归一道', '答曰：是道皆入一道中',
     '初学有种种别，后皆同一；如劫尽烧时一切皆同虚空。'),
    ('难：无相中云何分别世出世间', '问曰：云何菩萨住一相无相',
     '菩萨住无相中，何以能分别世间道出世间道？'),
    ('答：世间虚妄，如幻如梦', '答曰：世间名，但从颠倒',
     '世间从颠倒忆想虚诳二法生——随凡夫所著故为说世间。'),
    ('如实知世间，即是出世间', '何等是出世间道？如实知',
     '智者求世出世间二事不可得；但为破世间故说出世间——世间相即是出世间。'),
    ('不共世间诤：是名道种慧', '若不得世间，亦不着出',
     '爱慢破故不共世间诤；不得世间亦不着出世间——有漏无漏诸道皆入一相，是名道种慧。'),
]

# —— 章叁链：一切智·一切种智（24 目）——
CHAIN3 = [
    ('设问：二智有何差别', '问曰：一切智、一切种智',
     '第一解：无差别——或时言一切智，或时言一切种智。'),
    ('异解：总相别相·因果·略广', '有人言：总相是一切智',
     '总相是一切智、别相是一切种智；因是果是；略说是广说是——四谛与四谛义之别。'),
    ('二乘亦知总相：十二入', '复次，一切法名眼色',
     '阿罗汉辟支佛知十二入总相无常苦空无我——故亦名一切智。'),
    ('别相不能尽知：金名喻', '声闻、辟支佛尚不能尽别',
     '一阎浮提金名字尚不能知，况三千大千世界一物种种名——况心心数法。'),
    ('佛自说：三智配三乘', '复次，后品中佛自说',
     '一切智是声闻辟支佛事、道智是诸菩萨事、一切种智是佛事——三智判位。'),
    ('昼灯喻：有名无实', '如声闻、辟支佛，若有人',
     '佛三问舍利弗而不能答——二乘但有一切智名，如昼灯有名无用。'),
    ('难：经说六度得一切智', '问曰：如《经》中说',
     '经说行六波罗蜜三十七品等得一切智，何以但用道种智得？'),
    ('答：六度即是道', '答曰：汝所说六波罗蜜等',
     '六波罗蜜等即是道，知是道行是道得一切智——发心至道场中间一切善法尽名为道。'),
    ('难：二乘何以不名道智', '问曰：佛道事已备故',
     '佛道事已备不名道智可解，二乘功德未备何以不名道智？'),
    ('答：道是行相', '答曰：阿罗汉、辟支佛道',
     '二乘于所行已办，无进取探索之行相；佛道大故名为道智——菩萨自行亦示众生道。'),
    ('问：一切法是何等法', '问曰：何等是一切智所知',
     '一切智所知的一切法，究竟是什么？'),
    ('答：十二入·名色', '答曰：如佛告诸比丘',
     '佛告比丘：眼色乃至意法十二入名一切法；复有名色二法摄一切法。'),
    ('偈：但有名与色', '复有一切法，所谓名、色',
     '《利众经》偈：若欲求真观，但有名与色——更无有异事出于名色。'),
    ('二门三门摄一切法', '复次，一切法，所谓色、',
     '色无色、可见不可见、有漏无漏等无量二法门；善不善无记等三法门摄一切法。'),
    ('四五六门摄一切法', '复次，一切法，所谓过去',
     '三世、三界系、四缘、五众、六断法——阿毗昙式无量法门摄一切法。'),
    ('阿毗昙分别·四句百非·舍四句', '七、八、九、十等诸法门',
     '七八九十法门是阿毗昙分别义；有、无、空、实四句层层翻破，末舍是四句——空不空、生灭、不生不灭五句皆如是；无碍智慧尽遍知，名一切智一切种智。'),
    ('难：云何独佛得一切智', '问曰：一切众生皆求智慧',
     '一切众生皆求智慧，云何独佛得？——答：佛于一切众生中第一，如须弥山于众山。'),
    ('难：佛何以独第一', '问曰：佛何以故于一切众',
     '何故独第一？——答：自利益亦利益他故；日、轮王、青莲华等各各第一为喻。'),
    ('复次：无善不集，无苦不行', '复次，佛从初发意',
     '初发意以大誓庄严，遍行诸善道无善不集无苦不行——集一切诸佛功德故独第一。'),
    ('难：诸佛亦尔，何以言独', '问曰：三世十方诸佛',
     '三世诸佛亦有此功德，何以言「独」第一？'),
    ('答：除佛，为余众生故言独', '答曰：除诸佛，为余众生故',
     '除诸佛外于余众生中佛第一——诸佛佛佛相等，皆第一功德。'),
    ('释萨婆若多', '复次，“萨婆若',
     '萨婆若多：萨婆言一切、若言智、多言相——一切法各各相力因缘果报性得失尽遍解知。'),
    ('次第难：得道时已具，何以重言', '问曰：如佛得佛道时',
     '得道时以道智已具足二智，何以复言「以一切智具足一切种智」？'),
    ('答：如国王得位未开用', '答曰：佛得道时，以道智',
     '得道时虽具足而未用一切种智——如大国王得位，境土宝藏皆得而未开用。'),
]

# —— 章肆链：断烦恼习（13 目）——
CHAIN4 = [
    ('设问：一心中得，何以次第说', '问曰：一心中得一切智',
     '一心中得三智断一切习，云何分三步说？——答：一时实得，为令众生信般若故次第差品说。'),
    ('答：一时得，亦有初中后', '答曰：实一切一时得',
     '一心中得亦有初中后次第，如一心有三相生住灭——道智名金刚三昧，佛初心烦恼习断。'),
    ('释烦恼习：久锁脚人喻', '“断一切烦恼习”者',
     '烦恼略说三毒广说九十八使；习是烦恼残气——如久锁脚人脱锁行时犹有习在。'),
    ('乳母衣喻：难陀·舍利弗', '如乳母衣，久故垢着',
     '智慧水浣烦恼垢气犹在：难陀先视女众、舍利弗闻食不净便吐——圣贤断烦恼不断习。'),
    ('舍利弗自说偈：瞋习宛然', '又舍利弗自说偈言',
     '「覆罪妄念人，无智而懈怠，终不欲令此，妄来近我住」——偈中清高之气即瞋习。'),
    ('迦叶·毕陵迦·牛呞：四习', '如摩诃迦叶瞋习故',
     '迦叶牵阿难出、毕陵迦唤恒神小婢、摩头婆跳戏、憍梵钵提牛呞——四习如画。'),
    ('火焚薪喻：劫尽火', '如是等诸圣人，虽漏尽',
     '罗汉如世间火焚薪灰炭犹在；佛如劫尽火烧三千世界无复遗余——火力大故。'),
    ('八风不动：骂赞·马麦·空钵', '如一婆罗门，以五百种',
     '五百骂赞无异色、旃遮谤佛无惭色、马麦不恶天食不美、空钵不失——毁誉不动如真金。'),
    ('难：同用无漏智，习何有尽不尽', '问曰：诸阿罗汉、辟支佛',
     '罗汉辟支与佛同用无漏智，习何以有尽不尽？'),
    ('答：劫数久近·熏习厚薄', '答曰：先已说智慧力薄',
     '二乘修功德不久（一二三世），佛无量劫广修广习——善法久熏故无复余气。'),
    ('复次：功德摄尽·消诸烦恼', '复次，佛于一切诸功德',
     '佛功德摄尽故诸善法功德消诸烦恼；罗汉不尽得功德故直入涅槃。'),
    ('复次：十力大刀·诛七世喻', '复次，佛断结使智慧力甚利',
     '佛断结使以十力为大刀无碍智直过；如国王诛重罪七世根本令无遗余。'),
    ('譬如有重罪：诛拔根本', '譬如人有重罪，国王大瞋',
     '如国王诛重罪臣民七世根本一个不留——佛于烦恼重贼诛拔根本令无遗余。'),
]

# —— 章伍链：菩萨位（14 目）——
CHAIN5 = [
    ('菩萨位：无生法忍·般舟三昧', '“菩萨位”者，无生法忍',
     '无生法忍是菩萨位：观世间空住实相不复染；般舟三昧悉见十方诸佛断诸疑网。'),
    ('难：云何为顶堕', '问曰：云何为“顶堕”',
     '「从顶堕」是什么？——引须菩提语：无方便行六度入空无相无作，不能上位。'),
    ('答：取相分别，是菩萨顶堕', '答曰：如须菩提语舍利弗',
     '爱着功德法、于五众取相分别「是道非道应行不应行」——滞留中途是名顶堕。'),
    ('住顶：爱断法亦复不取', '何等是“住顶”？',
     '诸法爱断，于爱断法亦复不取——连「已断爱着」之念也不取。'),
    ('空空无碍：得无等等心', '若菩萨摩诃萨行般若波罗',
     '内空中不见外空乃至无法有法空亦如是；得无等等心而不自高——戏论皆灭。'),
    ('难：声闻正位，菩萨何以但名位', '问曰：何以故声闻法中名',
     '声闻法名「正位」，菩萨法位何以但名「位」？'),
    ('答：长者求药喻·从果观因缘', '答曰：若言“正位”亦无咎',
     '菩萨大慈愍一切，如长者唯求良药不分别药名——从果观十二因缘；邪位薄故但名位。'),
    ('问：从得何法名菩萨位', '问曰：声闻法中从苦法忍',
     '声闻从苦法忍至道比忍名正位；菩萨从得何法名菩萨位？'),
    ('答：发意修行大悲方便四法', '答曰：发意、修行、大悲',
     '行是四法得入菩萨位——如声闻先具四善根然后入正位。'),
    ('难：四法皆修行，何以差别', '问曰：修行皆摄四法',
     '修行既摄四法，何以差别为四？——答：发意不久修、大悲方便各有专名，为易解故。'),
    ('答：四法深浅异名', '答曰：初发意虽有修行',
     '造作行六度名修行；般若知实相愍众生名大悲；空有不染是方便——二事等即入位。'),
    ('福德慧明·六分修行', '譬如有人初发阿耨多罗',
     '福德慧明二事分修为六波罗蜜：施戒忍是功德分，进定慧是慧明分。'),
    ('金翅鸟喻：方便度生', '修行六波罗蜜，知是诸法',
     '知实相难解难知，庄严佛身现神足示心趣除三障——假令虚妄犹尚可信，是名方便。'),
    ('实相不碍众生：四法具足入位', '复次，菩萨以般若波罗蜜',
     '实相中众生不可得当云何度？——实法相不碍众生；四法具足得入菩萨位。'),
]

# —— 章陆链：过二乘地·住阿鞞跋致（16 目）——
CHAIN6 = [
    ('难：三事一时，何以复说', '问曰：菩萨入法位时',
     '入法位即已过二乘住不退，何以复说？——答：三事一时而各各相应，当次第赞。'),
    ('答：当次第赞', '答曰：虽三事一时',
     '如一心中得无漏五根而各别说其相；亦为引导诸菩萨故种种赞说。'),
    ('难：何以但说过二乘·住不退', '问曰：入法位中，过老病',
     '入法位功德无量，何以独说过二乘地、住阿鞞跋致地？'),
    ('答：次第说，不可顿说', '答曰：舍诸恶事，得诸功德',
     '舍恶得德后当次第说——诸法当须次第，不可一时顿说。'),
    ('最怖畏处：鸽坏舍摩梨树', '复次，菩萨初发意时',
     '菩萨怖畏二乘甚于地狱——一鸽栖枝便压折大树：声闻坏败大乘心永灭佛业。'),
    ('住不退愿：闻多退转故作愿', '“住阿鞞跋致地”者',
     '初发意以来常喜乐住不退地；闻诸菩萨多退转故，发愿何时得过二乘。'),
    ('问：何等是阿鞞跋致地', '问曰：何等是阿鞞跋致地',
     '究竟何等境界是「不退转地」？'),
    ('答：无生忍即是阿鞞跋致', '答曰：若菩萨能观一切法',
     '观一切法不生不灭、不以空不以非空，信忍实相无能坏——无生忍法即阿鞞跋致地。'),
    ('复次：果报神通不失不退', '复次，入菩萨位，是阿鞞',
     '入菩萨位、过二乘地皆名阿鞞跋致地；住此地世世常得果报神通不失不退。'),
    ('二法：实相+大悲不舍众生', '若菩萨得此二法',
     '得诸法实相，而以大悲不舍一切众生——不退转菩萨的两个翅膀。'),
    ('又二法：大龙首尾喻', '复有二法：一者、清净智',
     '清净智慧与方便慧；深心念涅槃、所作不离世间——如大龙尾在海头在虚空降大雨。'),
    ('深经不疑·深心集善', '复次，阿鞞跋致菩萨得是',
     '实相智慧世世不失；于佛深经终不疑——「我未得一切智，不知何方便如是说」。'),
    ('难：浅心作诸不善', '问曰：若阿鞞跋致相',
     '已得不生忍，云何以浅心作诸不善？'),
    ('答：二种阿鞞跋致', '答曰：有二种阿鞞跋致',
     '一得无生忍法；二未得而佛知其必当作佛、为利益傍人授记——凡夫中最第一。'),
    ('无生忍者：如大恒河船', '若得无生忍法，断诸结使',
     '断结使得法性生身不须教诫——如大恒河中船不须将御自至大海。'),
    ('得位因缘种种·方便等持', '复次，有初发意生大心',
     '或一法深入便具六度、或大悲迸发便得不退；悲心不妨实相、实相不妨悲生——如往生品说。'),
]

ALL_CHAINS = CHAIN1 + CHAIN2 + CHAIN3 + CHAIN4 + CHAIN5 + CHAIN6
CHAIN_TOTAL = len(ALL_CHAINS)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：壹「有漏之辩」（迦旃延毘昙三难）、肆「断惑之辩」（六回合）
ROUND_GROUPS = [
    ('有漏之辩', [
        ('问曰：大慈悲虽是佛法根本', '慈悲有漏：淤泥生莲华难',
         '难：慈悲以众生为境应是有漏，如莲华不令泥妙——答：佛得无碍解脱智烦恼习尽，慈悲何得有漏。'),
        ('问曰：我不敢不敬佛', '慈悲缘众生故生，应是有漏',
         '难：慈悲缘念「众生」而起即是牵绊——答：佛离众生想而生慈悲；引《无尽意经》三慈悲（众生缘·法缘·无缘）。'),
        ('问曰：无漏智各各有所缘', '一切智有漏：所缘不遍难',
         '难：唯世俗智能缘一切法故一切智应有漏——答：汝法中有是说非佛法中说，如自持斗入市无人用。'),
    ], '是大慈、大悲，佛三昧王三'),
    ('断惑之辩', [
        ('问曰：但断习？亦除烦恼', '但断习，还是烦恼俱断？',
         '答集四解：俱断／佛久已离欲（见定光佛）／得无生忍即尽／坐道场后夜断。'),
        ('问曰：如是种种说，何者为实', '四说纷纭，何者为实？',
         '答：皆佛口所说故无有不实——为人法示现有烦恼，为菩萨故说久断，皆方便说。'),
        ('若菩萨久已断一切烦恼', '久断者，成佛时何所断？',
         '难：久已断尽者成佛时复何所为——答：若都无结使云何得受生。'),
        ('问曰：从得无生法忍已来', '得无生忍后，能变化否？',
         '答：化法要有化主——得无生忍即尽结使者死时无实身谁为变化，故不应尽。'),
        ('复次，声闻人言：“菩萨', '声闻执·摩诃衍执，两皆错',
         '声闻谓坐道场方断（六年苦行难通）；摩诃衍谓得忍都尽（与佛无异）——今如实说：得忍断烦恼，得佛断习。'),
        ('问曰：观诸法实相及修悲心', '三毒薄，能集净功德否？',
         '难：观实相修悲心令三毒薄故能集净功德——答：薄者唯得王天身；定论：得无生忍时断烦恼，得佛时断烦恼习。'),
    ], '答曰：薄三毒，可得转轮'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：大慈悲虽是佛法根本',   # 迦旃延（毘昙）师难：慈悲有漏如淤泥生莲华
    '问曰：我不敢不敬佛',         # 毘昙师再难：缘众生故生应是有漏
    '问曰：无漏智各各有所缘',     # 毘昙师三难：一切智有漏相
    '问曰：观诸法实相及修悲心',   # 摩诃衍师护「都尽」说：三毒薄能集净功德
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如一婆罗门，以五百种', '破是外道'),        # 八风不动：五百骂赞·旃遮谤佛·马麦·醉象·外道论议
]
CUES = ('又舍利弗自说偈言：',)

PREF_LEADS = {}

QCARD_ANCHORS = [
    '问曰：一切智、一切种智',     # 叁章开篇之问
    '问曰：一心中得一切智',       # 肆章开篇之问
    '问曰：菩萨入法位时',         # 陆章开篇之问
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
    assert len(TERMS) >= 30, f'注释解析异常: {len(TERMS)}'   # 本卷注释实有 39 条

    # ---- 卷内定位 ----
    i_title = find(blocks, '大智度论释初品大慈大悲')          # 卷首标题
    J = []
    st = 0
    for _ in range(6):                                        # 六段【经】
        k = find_from(blocks, '【经】', st)
        J.append(k); st = k + 1
    i_volend = find(blocks, '大智度论卷第二十七')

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

    caption_set = {i_title, find(blocks, '“欲以一切智具足一切种智')}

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
            if i in caption_set or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                tr = (f'<p class="trans">{html.escape(b["trans"])}</p>'
                      if b['trans'] else '')
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}{tr}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第二十七 终 ——</div>')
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

    # —— 壹 大慈大悲 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>大慈大悲 · 佛道之根本</h2>
    <span class="meta">十七目 + 三回合 · 约{chars(J[0], J[1])}千字</span></div>
    <p class="lead">【经】一句「欲成就大慈大悲，当习行般若波罗蜜」。【论】先辨大小：<b>小慈但心念，大慈能与乐令脱</b>；再答「何以独说慈悲为大」——<b>慈悲是佛道之根本，若无大慈大悲，便早入涅槃</b>。末破迦旃延「慈悲有漏」说：佛<b>离众生想而生慈悲</b>（众生缘·法缘·无缘三种慈悲）。</p>''')
    emit_range(i_title, J[1] - 1)
    H.append('</section>')

    # —— 贰 道慧·道种慧 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>道慧 · 道种慧</h2>
    <span class="meta">十三目 · 约{chars(J[1], J[2])}千字</span></div>
    <p class="lead">【经】道慧、道种慧二句。【论】从二道门数到十道门乃至一百六十二道——<b>「如是诸道，尽知遍知，是为道种慧」</b>。再答「般若无相，何以说种种道」：万道皆入一道（诸法实相）；世间如幻如梦，<b>如实知世间，即是出世间</b>。</p>''')
    emit_range(J[1], J[2] - 1)
    H.append('</section>')

    # —— 叁 一切智·一切种智 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>一切智 · 一切种智</h2>
    <span class="meta">二十四目 · 约{chars(J[2], J[3])}千字</span></div>
    <p class="lead">【经】三智相即二句。【论】先集异解（无差别／总相别相），再判位：<b>一切智声闻事、道智菩萨事、一切种智佛事</b>（昼灯喻、金名喻）。次答「一切法是何」：十二入、名色偈、无量法门至<b>舍四句</b>。末答「云何独佛得」——佛于众生中第一。</p>''')
    emit_range(J[2], J[3] - 1)
    H.append('</section>')

    # —— 肆 断烦恼习 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>断烦恼习 · 圣贤有余气</h2>
    <span class="meta">十三目 + 六回合 · 约{chars(J[3], J[4])}千字</span></div>
    <p class="lead">【经】以一切种智断烦恼习。【论】释烦恼习：<b>久锁脚人、乳母衣垢气</b>；历数罗汉习气（难陀·舍利弗偈·迦叶·毕陵迦婆蹉）；八风不动显佛习尽（五百骂赞·马麦·空钵·醉象）。<b>断惑之辩</b>六回合收于定论：<b>得无生忍时断烦恼，得佛时断习</b>。</p>''')
    emit_range(J[3], J[4] - 1)
    H.append('</section>')

    # —— 伍 菩萨位 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>菩萨位 · 无生法忍</h2>
    <span class="meta">十四目 · 约{chars(J[4], J[5])}千字</span></div>
    <p class="lead">【经】欲上菩萨位。【论】菩萨位即<b>无生法忍</b>（亦般舟三昧、具足六度方便智）；<b>顶堕</b>之诫——无方便入空无相无作、爱着功德取相分别；声闻「正位」与菩萨位之别（长者唯求良药喻）；入位四法：<b>发意·修行·大悲·方便</b>。</p>''')
    emit_range(J[4], J[5] - 1)
    H.append('</section>')

    # —— 陆 过二乘地·住阿鞞跋致 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>过二乘地 · 住阿鞞跋致</h2>
    <span class="meta">十六目 · 约{chars(J[5], i_volend + 1)}千字</span></div>
    <p class="lead">【经】过声闻辟支佛地，住阿鞞跋致地。【论】菩萨最怖畏处不是地狱而是二乘——<b>一鸽栖枝，压折舍摩梨大树</b>。阿鞞跋致地即无生忍；实相与大悲两不相碍（<b>大龙尾在海、头在虚空</b>）；二种不退转（得忍者如大恒河船不须将御）。</p>''')
    emit_range(J[5], i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 大慈大悲·佛道根本', CHAIN1),
                             ('sec-2', '贰 道慧·道种慧', CHAIN2),
                             ('sec-3', '叁 一切智·一切种智', CHAIN3),
                             ('sec-4', '肆 断烦恼习', CHAIN4),
                             ('sec-5', '伍 菩萨位', CHAIN5),
                             ('sec-6', '陆 过二乘·阿鞞跋致', CHAIN6)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷二十七已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷二十七）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 27  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷二十七</b>（大慈大悲）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>佛功德门（十力→四无畏→十八不共法）之后，本卷释<b>大慈大悲</b>——接着六段经文一路推进：<b>道种慧→一切智→一切种智→断烦恼习→菩萨位→阿鞞跋致</b>。这一串其实是同一条线：慈悲是发心之因，三智是行道之果，无生忍是入位之门。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：两场硬辩＋一个名相阶梯</h3>
    <p>壹章「有漏之辩」三回合破迦旃延毘昙「慈悲有漏」说；肆章「断惑之辩」六回合辨「烦恼与习气何时断」——罗汉断烦恼不断习（乳母衣垢气、久锁脚人），佛如劫尽火都尽无余。贰章从二道门数到一百六十二道门，是本论著名的「法门总目」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷【经】/【论】交替六次，短经文出「经文卡」。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹章「慈悲是佛道根本」＋有漏之辩（25 分钟）→ ② 贰章法门总目速读，直奔「如实知世间即是出世间」（10 分钟）→ ③ 叁章抓「三智配三乘」与舍四句（15 分钟）→ ④ 肆章精读：罗汉四习＋断惑之辩（25 分钟）→ ⑤ 伍陆合读：菩萨位与阿鞞跋致（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">慈悲是佛道之根本</div><div class="sub">无大慈大悲，便早入涅槃</div><div class="tap">点击展开</div></div>
    <div class="back">菩萨见众生苦生慈悲，然后发心求菩提；以大悲力久应得涅槃而不取证。佛慈悲离众生想而生（众生缘·法缘·无缘三层次），为三昧王三昧所摄——「大」是众生所名，非佛自封。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三智一心中得</div><div class="sub">道智·一切智·一切种智</div><div class="tap">点击展开</div></div>
    <div class="back">道智是菩萨事、一切智是声闻辟支佛事（如昼灯有名无用）、一切种智是佛事。实一心中得，为令众生信般若故次第差品说——如大国王得位，宝藏已得而未开用。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">得忍断烦恼，得佛断习</div><div class="sub">本卷断惑之辩的定论</div><div class="tap">点击展开</div></div>
    <div class="back">习是烦恼残气：罗汉断烦恼不断习（难陀先视女众、舍利弗吐食、迦叶牵阿难、毕陵迦唤小婢），如世间火焚薪灰炭犹在；佛如劫尽火都尽无余。菩萨得无生忍舍肉身得法性生身——所以结使不可都尽，否则谁为变化。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="①四无量心中慈悲为小，佛十八不共法等大法中出者为大；②小慈但心念，大慈能与乐事令脱苦；③慈悲是佛道根本——大悲力故久应得涅槃而不取证，若无大慈悲便早入涅槃；④「大」名是众生所尊称，如两友代死、尸毗王救鸽。"><b>问一</b>慈悲何以独名为「大」？佛的慈悲与小慈小悲差在哪里？</div>
  <div class="qz" data-a="烦恼是贪瞋痴乃至九十八使；习是断烦恼后残留的「余气」——罗汉如世间火焚薪灰炭犹在（难陀视女众、舍利弗吐食、迦叶牵阿难、毕陵迦唤小婢），佛如劫尽火都尽无余。定论：得无生忍时断烦恼，得佛时断烦恼习。"><b>问二</b>「烦恼」与「烦恼习」有何差别？罗汉与佛差在哪里？</div>
  <div class="qz" data-a="菩萨位即无生法忍（亦般舟三昧、具足六度方便智）；入位四法：发意、修行、大悲、方便。顶堕是无方便入空无相无作、爱着功德取相分别——不堕二乘亦不上位；住顶则爱断、于爱断法亦复不取。"><b>问三</b>什么是「菩萨位」与「顶堕」？入菩萨位的四法是什么？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷二十八</b>　六神通释论——天眼见未来死此生彼、宿命通知过去因缘、他心通知他心念、天耳神足漏尽诸通各如何修得；菩萨得五神通不取证，为度众生故。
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
<div class="credits">生成自 split/27.md 双语对勘版与 split/27.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷二十七（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d27-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d27-trans')}catch(e){}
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
<title>大智度论 · 卷二十七 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷二十七：纸面排印风 ============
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
/* 经→论交替（本卷【经】/【论】交替六次） */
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
  <h1>大智度论<span class="vol">卷第二十七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">大慈大悲 — 道种慧 — 一切智·一切种智 — 断烦恼习 — 菩萨位 — 阿鞞跋致</div>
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
