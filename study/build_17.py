#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十七 教学页生成脚本

用法（在项目根目录运行，参数可选）：
    python3 study/build_17.py split/17.md split/17.notes.md study/17.html

数据：
    split/17.md        原文＋白话逐段对照
    split/17.notes.md  ① 术语　释义……（50 条）
输出：
    study/17.html      单文件自包含教学页（一卷一页）

卷十七结构（通读 split/17.md 后手工标注）：
    章壹   禅之为用·静处求定——菩萨何以闲坐林泽「独善其身」；福德门已办故
           求智慧；密宇灯喻；乱心四喻（鸿毛疾风猕猴掣电）；魔王三女不能动
    章贰   呵五欲——却五事除五盖行五行总纲；五欲十喻；雪窟山神试优婆塞；
           呰色（频婆娑罗王）、喰声（甄陀罗女）、喰香（沙弥成龙、池神白叠）、
           喰味（爱酪沙弥、月分太子毒果）、喰触；耶输陀罗本生与一角仙人
    章叁   除五盖——贪欲、瞋恚、睡眠、掉悔、疑，各配偈颂；日月五事覆喻
    章肆   行五法·得初禅——欲精进念巧慧一心；观欲可贱如患怨
    章伍   禅何以独称波罗蜜——禅即思惟修一切皆摄；禅最大如王（智定等而乐）；
           百二十三昧皆在禅中
    章陆   四禅次第·觉观之辩——依不净观安般念；禅经偈；初禅相五支；
           觉观一法二法之辩（撞钟喻、日出众星喻）；喰觉观入二禅三禅四禅
    章柒   四无色定——空处如鸟出瓶、识处、无所有处、非想非非想；
           无想三种
    章捌   有漏无漏·练禅顶禅——九品断惑、得修行修、二十三定相六因四缘；
           练禅如炼金去秽；顶禅转寿为富；诸功德皆从禅生
    章玖   禅波罗蜜·大悲为本——禅是波罗蜜之本；不受味不求报还生欲界；
           宴坐不依身心三界；大富盲人喻；二乘无大悲不得名
    章拾   外道声闻菩萨禅——外道三患、声闻慈悲薄；螺髻仙人鸟巢髻中；
           别相离欲（琴声动迦叶）；象王渡水；超越三昧超一至超九；
           常在禅定而为众生说法（法身菩萨如阿修罗琴）
    章拾壹 乱定不二——取乱生瞋取定生着：郁陀罗伽堕飞狸、增上慢比丘堕阿鼻；
           五盖实相即禅实相
    章拾贰 不乱不味——禅波罗蜜诸力用；乱有微粗（爱慢见）；味以爱为义
           （爱与禅相似）

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅 voice_of 中把「故事区间内的
多行偈颂」仍按偈声部渲染（魔王三女偈、禅经偈、五盖诸偈不入「缘」声部）。
标注取舍（宁保守）：喰色喰声各例（频婆娑罗王、甄陀罗女）皆在段内、不整段
转「缘」；郁陀罗伽故事嵌于论段中，仅增上慢比丘三段标「缘」。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '17'
SRC   = os.path.join(BASE, 'split', '17.md')
NOTES = os.path.join(BASE, 'split', '17.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '17.html')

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

# ---------------- 2. 语义标注层 ◆ 卷十七（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：禅之为用（5 目）——
CHAIN1 = [
    ('身离众生，心常不舍', '答曰：菩萨身虽远离',
     '静处求定为得实智慧以度一切——如服药将身权息家务，气力平健则修业如故，还入众生方便开导。'),
    ('福德门已办，今求智慧', '复次，菩萨行布施、持戒',
     '无量世中作王施七宝，然世乐无常还复受苦——故欲以常乐涅槃利益众生。'),
    ('密宇灯喻', '此常乐涅槃从实智慧生',
     '散心智慧如风中灯不能为用，置之密宇其用乃全；禅定清净故智慧亦净，如油炷净故其明亦净。'),
    ('乱心四喻', '禅定名摄诸乱心',
     '乱心轻飘甚于鸿毛、驰散驶过疾风、不可制止剧于猕猴、暂现转灭甚于掣电——制之非禅不定；禅为守智藏、清净水、金刚铠。'),
    ('魔王三女不能动', '复次，禅定难得',
     '禅定难得，诸天神仙犹不能得；佛于尼拘卢树下坐禅，魔王三女以偈惑之——「我得涅槃味，不乐处染爱」，三女惭愧灭去。'),
]

# —— 章贰链：呵五欲（8 目）——
CHAIN2 = [
    ('却五事·除五盖·行五行', '问曰：行何方便',
     '得禅波罗蜜的总纲：却五尘、除五盖、行五行——以下三章依次展开。'),
    ('五欲十喻', '云何却五事？当呵责五欲',
     '如火炙疥、狗咬骨、鸟竞肉、逆风执炬、践恶蛇、梦所得——得时须臾乐、失时为大苦，如蜜涂刀。'),
    ('雪窟山神：掩耳不受', '如说：有一优婆塞',
     '寒雪夜行失伴，山神化女以偈试之——优婆塞两手掩耳：「有妇心不欲，何况造邪淫」；山神即擎送伴中。'),
    ('呵色', '云何弃色？观色之患',
     '着色则结使火炽然；好恶在人色无定——如洋金烧身，金火俱弃；频婆娑罗王、忧填王为戒。'),
    ('呵声', '云何呵声？声相不停',
     '声暂闻即灭，愚人于已过之声念而生着——五百仙人闻甄陀罗女歌即失禅定；观声念念生灭则不染着。'),
    ('呵香', '云何呵香？人谓着香少罪',
     '着香开结使门：沙弥爱龙宫饭香龙女香，誓愿作龙、举池尽赤；池神责比丘「白叠点墨，众人皆见」。'),
    ('呵味', '云何呵味？当自觉悟',
     '贪着美味当受众苦：爱酪沙弥生残酪瓶中、月分王太子贪香果竟食毒果身烂而死。'),
    ('呵触', '云何呵触？此触是生诸结使',
     '触遍满身识、生处广故多生染着，不净观无所益，是故难离；耶输陀罗欢喜丸与一角仙人之缘为证——细软触法能动仙人。'),
]

# —— 章叁链：除五盖（6 目）——
CHAIN3 = [
    ('贪欲盖', '除五盖者。复次，贪欲之人',
     '欲为种种恼乱住处，心着贪欲无由近道——如着铠见敌而退、如愚自食吐；不净观、观老病死、观身实相为药。'),
    ('瞋恚盖', '如是等种种因缘，灭除欲盖',
     '瞋是失诸善法之本、堕恶道之因、善心大贼——当思惟慈心、常行慈悲；善恶势不并，如水火相背。'),
    ('睡眠盖', '如是等种种因缘，除瞋恚盖',
     '睡眠能破今世三事（欲乐利乐福德），与死无异唯有气息——「眠为大闇无所见，日日侵诳夺人明」。'),
    ('掉悔盖', '如是等种种因缘，呵睡眠盖',
     '掉散如无钩醉象、决鼻骆驼不可禁制；悔箭入心坚不可拔——已悔则放舍，不应常念着。'),
    ('疑盖', '如是等种种因缘，呵掉、悔盖',
     '疑覆心故于诸法不得定心——如人入宝山若无手者无所能取；是疑从痴生，恶中之弊恶。'),
    ('弃五盖：日月五事覆', '如是等种种因缘故，应舍疑盖',
     '弃五盖如负债得脱、重病得差——日月为烟云尘雾罗睺手所覆则不能明照；人心为五盖所覆，自不能利亦不能益人。'),
]

# —— 章肆链：行五法（3 目）——
CHAIN4 = [
    ('五法：欲精进念巧慧一心', '若能呵五欲，除五盖',
     '行此五法得五支成就初禅：欲出欲界、离家持戒专精不懈、念初禅乐贱欲界不净、筹量二乐轻重、常系心缘中。'),
    ('观欲可贱，专求初禅', '复次，专求初禅，放舍欲乐',
     '如佛为着欲婆罗门说：欲为怖畏忧苦因缘——魔网、烧热、火坑、毒蛇、怨贼拔刀、摩竭鱼开口……着欲之人如狱囚如鹿在围。'),
    ('种种喻收束', '如是等种种诸喻',
     '以诸喻呵五欲、除五盖、行五法，得至初禅。'),
]

# —— 章伍链：禅独称波罗蜜（3 目）——
CHAIN5 = [
    ('禅即思惟修，一切皆摄', '问曰：八背舍',
     '八背舍、八胜处、十一切入、四无量心诸定皆是思惟修——「禅」秦言思惟修，言禅波罗蜜则一切皆摄。'),
    ('禅最大如王', '复次，禅最大如王',
     '四禅中智定等而乐；未到地智多定少、无色界定多智少——如车轮一强一弱则不安隐。'),
    ('百二十三昧皆在禅中', '复次，是四禅处有四等心',
     '无诤三昧、愿智、顶禅、练禅、十四变化心、菩萨首楞严等百二十三昧、佛不动等百八三昧——皆在禅中。'),
]

# —— 章陆链：四禅次第（6 目）——
CHAIN6 = [
    ('依不净观·安般念', '问曰：汝先言呵五欲',
     '修何事依何道得初禅？——依不净观、安那般那念等诸定门。'),
    ('禅经偈：觉观喜乐之进退', '如《禅经》禅义偈中说',
     '从初禅觉观喜乐，到除觉观入二禅、患喜舍念入三禅、断苦乐舍念清净入四禅——一偈总摄四禅次第。'),
    ('依未到地得初禅', '复次，持戒清净，闲居独处',
     '持戒清净、守摄诸根、弃舍外乐以禅自娱，依未到地得初禅；禅有味净无漏四种。'),
    ('初禅相：觉观喜乐一心', '初禅相：有觉、有观',
     '得未曾有故心大惊悟——如入清凉池、如贫人卒得宝藏；思惟欲界过罪、初禅功德，心大欢喜。'),
    ('呵觉观入二禅', '行者知是觉观',
     '觉观虽善而娆乱定心——如清水波荡则无所见、如疲极之人傍人唤呼；觉观灭内清净，入二禅。'),
    ('二禅三禅四禅', '“觉观灭，内清净',
     '二禅定生喜乐；三禅离喜受身乐、圣人能得能舍；四禅断苦乐、不苦不乐舍念清净——苦乐忧喜至此皆除。'),
]

# —— 章柒链：四无色定（4 目）——
CHAIN7 = [
    ('空处定：如鸟出瓶', '如佛说：“过一切色相',
     '常观身空如笼如甑，度色不复见身——如鸟闭瓶中瓶破得出；观色身粗重虚诳，无色则无饥渴寒热。'),
    ('识处定', '是空无量无边，以识缘之',
     '空无量以识缘之则缘多散破定——观虚空缘受想行识如病如痈；舍虚空缘但缘识，是名识处。'),
    ('无所有处定', '如是念已，舍虚空缘',
     '识多亦散破定——呵识处赞无所有处，破诸识相系心在无所有中。'),
    ('非想非非想处', '如是思惟，无想处如痈',
     '无想处如痈、有想处如病——第一妙处是非有想非无想处；中有想微细难觉，凡夫谓得涅槃，佛知有想。'),
]

# —— 章捌链：有漏无漏·练禅顶禅（8 目）——
CHAIN8 = [
    ('有漏无漏二道', '是诸禅定有二种',
     '有漏是凡夫所行，无漏是十六圣行；有漏依上地边离下地欲，无漏离自地及上地——凡夫于有顶不得离欲，更无上地边故。'),
    ('九品断惑', '若佛弟子欲离欲界欲',
     '欲界烦恼思惟断九种（上中下各三）——九无碍道断、八解脱道证，第九解脱道满；有漏无漏二道各有细目。'),
    ('得修·行修', '修有二种：一、得修',
     '得修名本所不得而今得；行修名曾得于现前修——如是等种种诸禅定中修。'),
    ('二十三定相·六因四缘', '复次，禅定相，略说有二十三种',
     '八味八净七无漏；复有六因四缘，次第生起——初禅无漏定次第生六种定，乃至非想非非想净次第生六心。'),
    ('练禅：如炼金去秽', '一切四禅中有练法',
     '以无漏练有漏得四禅心自在——如炼金去其秽，从无漏禅起入净禅，数数习是名为「练」。'),
    ('顶禅·愿智·四辩·无诤', '复次，诸禅中有顶禅',
     '不坏法阿罗汉于深禅定得自在能起顶禅——能转寿为富、转富为寿；愿智二处摄、四辩九地摄、无诤五处摄。'),
    ('九地无漏·变化心', '九地无漏定：四禅、三无色定',
     '九地无漏能断结使；成就初禅者下地变化心亦成就——二禅三种、三禅四种、四禅五种。'),
    ('诸功德皆从禅生', '四无量意、五神通',
     '四无量、五神通、八背舍、九次第定、三解脱门、三十七品——皆禅波罗蜜中生。'),
]

# —— 章玖链：禅波罗蜜·大悲为本（6 目）——
CHAIN9 = [
    ('禅是波罗蜜之本', '问曰：应说禅波罗蜜',
     '得禅已怜愍众生：内心有禅定妙乐而不知求，乃在外法不净苦中求乐——立弘誓愿令众生得禅定内乐，是时禅名波罗蜜。'),
    ('不受味不求报，还生欲界', '复次，于此禅中不受味',
     '为调心故入禅；以智慧方便还生欲界度脱一切众生——是时禅名为波罗蜜。'),
    ('宴坐：不依身心三界', '复次，菩萨入深禅定',
     '天人不能知其心所依所缘；如维摩诘为舍利弗说宴坐法：「不依身，不依心，不依三界」。'),
    ('大富盲人喻', '复次，若人闻禅定乐',
     '自求乐利不足奇；菩萨禅中皆发大悲心——大富盲人多伏藏而不知行乞；众生心中自有禅乐不知发，反求外乐。'),
    ('外道着味，菩萨不着', '复次，菩萨知诸法实相故',
     '菩萨知实相入禅心安隐不着味；外道不知诸法实故着禅味。'),
    ('二乘无大悲，不得名', '问曰：阿罗汉、辟支佛',
     '二乘虽不着味、无大悲心故不名禅波罗蜜，又不能尽行诸禅；菩萨尽行粗细深浅内外诸禅。'),
]

# —— 章拾链：外道声闻菩萨禅（6 目）——
CHAIN10 = [
    ('外道三患·声闻慈悲薄', '复次，外道、声闻、菩萨皆得禅定',
     '外道禅三患：味着、邪见、憍慢；声闻慈悲薄、独善其身断诸佛种；菩萨于诸禅中不忘众生，乃至昆虫常加慈念。'),
    ('螺髻仙人：鸟巢髻中', '如释迦文尼佛，本为螺髻仙人',
     '常行第四禅出入息断，鸟于髻中生卵——恐坏鸟卵还入禅定，至鸟子飞去尔乃起。'),
    ('别相离欲：琴声动迦叶', '复次，余人得总相智慧',
     '余人总相观离欲（无常苦不净）；菩萨别相分别离欲——五百仙人闻歌失神足，大迦叶于菩萨功德琴声中不能自安。'),
    ('象王渡水：住禅难知', '复次，余人知菩萨入出禅心',
     '不能知住禅心所缘所到——如象王渡水，入时出时足迹可见，在水中时不可得知。'),
    ('超越三昧：超一至超九', '复次，超越三昧',
     '二乘唯能超一，菩萨自在超一乃至超九——从初禅起或入灭受想定，逆超还至初禅；如黄师子不如白发师子王。'),
    ('常在禅定而为众生说法', '复次，尔时菩萨常入禅定',
     '摄心不动、不生觉观，能为十方众生以无量音声说法——引出「定中无觉观云何说法」之问。'),
]

# —— 章拾壹链：乱定不二（4 目）——
CHAIN11 = [
    ('取乱生瞋，取定生着', '复次，菩萨观一切法',
     '乱定皆是不二相——郁陀罗伽仙人为夫人手触失通，求定时瞋鱼鸟，后生飞狸杀诸鱼鸟堕三恶道：禅定中着心因缘。'),
    ('增上慢比丘堕阿鼻', '外道如此，佛弟子中亦有',
     '比丘得四禅谓得四道，临终见中阴相生邪见「无涅槃，佛为欺我」——即见阿鼻中阴相；「多闻持戒禅，未得无漏法」。'),
    ('五盖实相即禅实相', '如初禅相，离欲除盖',
     '贪欲盖非内非外非两中间、不从前世来——贪欲生不可得，无生则无灭；观贪欲盖则与禅为一。'),
    ('不取乱定二相', '若得诸法实相，观五盖',
     '五盖实相即禅实相——无所依入禅定，是为禅波罗蜜。'),
]

# —— 章拾贰链：不乱不味（6 目）——
CHAIN12 = [
    ('五度助成', '复次，若菩萨行禅波罗蜜时',
     '五波罗蜜和合助成，是名禅波罗蜜。'),
    ('神通供养·变身教化', '复次，菩萨以禅波罗蜜力得神通',
     '一念之顷不起于定能供养十方诸佛；变身无数遍入五道，以三乘法教化众生。'),
    ('一一禅中行大慈大悲', '复次，菩萨入禅波罗蜜中，除诸恶',
     '入初禅乃至非想非非想定，其心调柔——一一禅中行大慈大悲，拔无量劫罪，为十方诸佛所念。'),
    ('天眼观众生失大乐', '复次，菩萨入禅波罗蜜中，以天眼',
     '见色界受禅乐味还堕禽兽、欲界天七宝池自娱后堕沸屎地狱——失大乐得大苦，众生生悲渐渐增广。'),
    ('不乱不味：微粗二乱', '复次，不乱、不味故',
     '如佛告舍利弗：菩萨般若中住具足禅波罗蜜，不乱不味故——本卷经文纲领至此点明。'),
    ('味以爱为义', '“味”者，初得禅定',
     '初得禅定一心爱着是为味；爱与禅相似——摄心坚住、专著难舍，于禅受味则坏禅定。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)+len(CHAIN8)+len(CHAIN9)+len(CHAIN10)+len(CHAIN11)+len(CHAIN12)

# 嵌套辩诤回合：觉观之辩、非想之辩、练禅之名、定中说法、乱味之辩（共八回合）
ROUND_GROUPS = [
    ('觉观之辩', [
        ('问曰：有觉、有观', '觉观一法还是二法？',
         '答：二法——粗心初念为觉、细心分别为观，如撞钟初声大、后声微细。'),
        ('问曰：如《阿毗昙》说', '阿毗昙说觉观一心相应，何故分粗细？',
         '答：二法虽在一心、二相不俱——如日出众星不现；如佛说断悭贪一法即得阿那含，悭尽余结亦断。'),
    ], '行者知是觉观'),
    ('非想之辩', [
        ('问曰：非有想非无想处', '非想非非想既有想，何名非想？',
         '答：有想微细难觉故言非有想；有想故非无想——凡夫谓得涅槃，佛知有想。'),
        ('问曰：云何是无想', '云何无想？',
         '答：无想三种——凡夫人欲灭心入无想定；佛弟子欲灭心入灭受定；及无想天。'),
    ], '是诸禅定有二种'),
    ('练禅之名', [
        ('问曰：何以名“练禅”', '何以名练禅？',
         '答：圣人乐无漏定；净有漏不乐自得，欲除滓秽故以无漏练之——如炼金去秽，数数习是名为练。'),
    ], '复次，诸禅中有顶禅'),
    ('定中说法', [
        ('问曰：如《经》中说', '定中无觉观，云何说法？',
         '答：生死人法先以觉观说法；法身菩萨如阿修罗琴——无散心无摄心，法音随应而出。'),
    ], '复次，菩萨观一切法'),
    ('乱味之辩', [
        ('问曰：云何名乱', '云何名乱？',
         '答：乱有微粗——微细三乱：爱多、慢多、见多；从是退定起三毒，是为粗乱。'),
        ('问曰：一切烦恼皆能染着', '何以独以爱名味？',
         '答：爱与禅相似——摄心坚住、专著难舍；于禅受味爱着于禅则坏禅定，如施人望报则无福德。'),
    ], '大智度论卷第十七'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：如《阿毗昙》说',       # 阿毗昙与论主所说相违
    '问曰：非有想非无想处',       # 难非想非非想有想
    '问曰：如《经》中说',         # 难定中无觉观不应说法
    '问曰：一切烦恼皆能染着',     # 难何以独以爱名味
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如佛在尼拘卢树下坐禅', '即灭去不现'),                       # 魔王三女惑佛
    ('如说：有一优婆塞', '水漂火烧去'),                           # 雪窟山神试优婆塞
    ('如一阿罗汉', '由着香故'),                                   # 沙弥爱香愿作龙
    ('复次，有一比丘在林中莲华池边', '是名呵香欲'),               # 池神白叠点墨
    ('如一沙弥心常爱酪', '即以酪与之'),                           # 爱酪沙弥生酪瓶
    ('复次，如一国，王名月分', '是名呵着味欲'),                   # 月分太子毒果
    ('复次，如《罗睺罗母本生经》中说', '是名呵细滑欲'),           # 耶输陀罗·一角仙人本生
    ('如释迦文尼佛，本为螺髻仙人', '尔乃起'),                     # 螺髻仙人鸟巢髻中
    ('外道如此，佛弟子中亦有', '虽有此功德'),                     # 增上慢比丘堕阿鼻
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
        rail = (f'<span class="rail" title="因缘 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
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
    i_title   = find(blocks, '大智度论释初品中禅波罗蜜')      # 卷首标题（①前截断）
    i_volend  = find(blocks, '大智度论卷第十七')

    chain_map, n = {}, 0
    for lab, anc, lead in (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN7
                           +CHAIN8+CHAIN9+CHAIN10+CHAIN11+CHAIN12):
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
        jing_next = False   # 上一块是否为【经】标记（其后的短经文渲染为经文卡）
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
            if i == i_title or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第十七 终 ——</div>')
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

    # —— 壹 禅之为用 ——
    q = blocks[5]
    qtxt = q['orig'].replace('问曰：', '', 1)
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>禅之为用 · 静处求定</h2>
    <span class="meta">五目 · 约{chars(2, 18)}千字</span></div>
    <p class="lead">开卷一问直指要害：菩萨以度众生为事，<b>何以闲坐林泽、独善其身？</b>——身离而心不舍，静处求定为得实智慧；如服药将身权息家务，气力平健则修业如故。乱心轻飘甚于鸿毛、驶过疾风、剧于猕猴、甚于掣电——制之非禅不定。</p>''')
    emit_range(0, 4)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(q['trans'])}</p></div>''')
    emit_range(6, 17)
    H.append('</section>')

    # —— 贰 呵五欲 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>呵五欲</h2>
    <span class="meta">八目 · 约{chars(18, 53)}千字</span></div>
    <p class="lead">得禅总纲：<b>却五事、除五盖、行五行</b>。呵五欲各有故事压阵——山神试优婆塞（掩耳不受）、沙弥爱香愿作龙（举池尽赤）、爱酪沙弥生酪瓶、月分太子食毒果；末以<b>耶输陀罗与一角仙人</b>本生收「触」欲：细软触法，能动仙人。</p>''')
    emit_range(18, 52)
    H.append('</section>')

    # —— 叁 除五盖 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>除五盖</h2>
    <span class="meta">六目 · 约{chars(53, 66)}千字</span></div>
    <p class="lead">贪欲、瞋恚、睡眠、掉悔、疑——五盖各配偈颂对治：不净观灭欲、慈心灭瞋、「眠为大闇」呵睡、悔箭入心坚不可拔、疑如入宝山无手。末以<b>日月五事覆</b>喻收：人心为五盖所覆，自不能利亦不能益人。</p>''')
    emit_range(53, 65)
    H.append('</section>')

    # —— 肆 行五法 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>行五法 · 得初禅</h2>
    <span class="meta">三目 · 约{chars(66, 71)}千字</span></div>
    <p class="lead">呵五欲、除五盖之后行<b>五法</b>：欲、精进、念、巧慧、一心——得五支成就初禅。观欲可贱如患怨：欲为魔网、烧热、火坑、毒蛇、摩竭鱼开口——着欲之人如狱囚、如鹿在围、如鱼吞钩。</p>''')
    emit_range(66, 70)
    H.append('</section>')

    # —— 伍 禅独称波罗蜜 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>禅何以独称波罗蜜</h2>
    <span class="meta">三目 · 约{chars(71, 75)}千字</span></div>
    <p class="lead">八背舍、八胜处、十一切入等诸定皆不名波罗蜜，何以独称禅？——禅即<b>思惟修</b>，一切皆摄；禅最大如王，四禅中<b>智定等而乐</b>（如车轮一强一弱则不安隐）；百二十菩萨三昧、百八佛三昧皆在禅中。</p>''')
    emit_range(71, 74)
    H.append('</section>')

    # —— 陆 四禅次第 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>四禅次第 · 觉观之辩</h2>
    <span class="meta">六目 + 二回合 · 约{chars(75, 93)}千字</span></div>
    <p class="lead">修何事依何道得初禅？——依<b>不净观、安那般那念</b>。《禅经》一偈总摄四禅：初禅觉观喜乐、二禅灭觉观、三禅离喜受身乐、四禅舍念清净。中途杀出<b>觉观一法二法之辩</b>：如撞钟——初声大为觉、后声细为观。</p>''')
    emit_range(75, 92)
    H.append('</section>')

    # —— 柒 四无色定 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>四无色定</h2>
    <span class="meta">四目 + 二回合 · 约{chars(93, 102)}千字</span></div>
    <p class="lead">过色相入<b>空处</b>——观身空如笼如甑，如鸟闭瓶中瓶破得出；缘多则散，故舍空缘识（<b>识处</b>）、呵识赞无所有（<b>无所有处</b>）、至<b>非想非非想</b>——中有想微细难觉，凡夫谓得涅槃，佛知有想。</p>''')
    emit_range(93, 101)
    H.append('</section>')

    # —— 捌 有漏无漏·练禅顶禅 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>有漏无漏 · 练禅顶禅</h2>
    <span class="meta">八目 + 一回合 · 约{chars(102, 123)}千字</span></div>
    <p class="lead">本卷最「阿毗昙」的一段：有漏无漏二道、九品断惑（九无碍道八解脱道）、得修行修、二十三种定相与六因四缘。要紧处有二：<b>练禅</b>——以无漏练有漏如炼金去秽；<b>顶禅</b>——能转寿为富、转富为寿。</p>''')
    emit_range(102, 122)
    H.append('</section>')

    # —— 玖 禅波罗蜜·大悲为本 ——
    H.append(f'''<section class="chapter" id="sec-9">
    <div class="ch-head"><span class="num">玖</span><h2>禅波罗蜜 · 大悲为本</h2>
    <span class="meta">六目 · 约{chars(123, 131)}千字</span></div>
    <p class="lead">「禅」何时才叫<b>「禅波罗蜜」</b>？——得禅已怜愍众生：「我当令众生皆得禅定内乐」；不受味、不求报、以智慧方便还生欲界度脱众生。众生如<b>大富盲人</b>：心中自有禅定乐而不知发，反向外求乞。</p>''')
    emit_range(123, 130)
    H.append('</section>')

    # —— 拾 外道声闻菩萨禅 ——
    H.append(f'''<section class="chapter" id="sec-10">
    <div class="ch-head"><span class="num">拾</span><h2>外道 · 声闻 · 菩萨禅</h2>
    <span class="meta">六目 + 一回合 · 约{chars(131, 142)}千字</span></div>
    <p class="lead">三种禅的高下：<b>外道三患</b>（味着邪见憍慢）、声闻慈悲薄断佛种、菩萨禅中不忘众生乃至昆虫。<b>螺髻仙人</b>鸟巢髻中忍至雏飞；别相离欲故琴声能动大迦叶；超越三昧超一至超九——末以「定中说法」之难引出法身菩萨<b>阿修罗琴</b>喻。</p>''')
    emit_range(131, 141)
    H.append('</section>')

    # —— 拾壹 乱定不二 ——
    H.append(f'''<section class="chapter" id="sec-11">
    <div class="ch-head"><span class="num">拾壹</span><h2>乱定不二</h2>
    <span class="meta">四目 · 约{chars(142, 152)}千字</span></div>
    <p class="lead">取乱相生瞋、取定相生着——两记重锤：郁陀罗伽仙人瞋鱼鸟生飞狸；<b>比丘得四禅谓得四道</b>，临终生邪见堕阿鼻。末以实相观照收束：<b>五盖实相即禅实相</b>，不取乱定二相，是名禅波罗蜜。</p>''')
    emit_range(142, 151)
    H.append('</section>')

    # —— 拾贰 不乱不味 ——
    H.append(f'''<section class="chapter" id="sec-12">
    <div class="ch-head"><span class="num">拾贰</span><h2>不乱不味</h2>
    <span class="meta">六目 + 二回合 · 约{chars(152, 164)}千字</span></div>
    <p class="lead">卷末回到经文纲领：<b>「不乱、不味故，应具足禅波罗蜜」</b>。禅波罗蜜诸力用（神通供养、变身教化、一一禅中大慈大悲）；乱有微粗——爱多、慢多、见多；「味」即爱着禅定之乐：爱与禅相似，专著难舍。</p>''')
    emit_range(152, 163)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 禅之为用', CHAIN1), ('sec-2', '贰 呵五欲', CHAIN2),
                             ('sec-3', '叁 除五盖', CHAIN3), ('sec-4', '肆 行五法·得初禅', CHAIN4),
                             ('sec-5', '伍 禅独称波罗蜜', CHAIN5), ('sec-6', '陆 四禅次第·觉观之辩', CHAIN6),
                             ('sec-7', '柒 四无色定', CHAIN7), ('sec-8', '捌 有漏无漏·练禅顶禅', CHAIN8),
                             ('sec-9', '玖 禅波罗蜜·大悲为本', CHAIN9), ('sec-10', '拾 外道声闻菩萨禅', CHAIN10),
                             ('sec-11', '拾壹 乱定不二', CHAIN11), ('sec-12', '拾贰 不乱不味', CHAIN12)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷十七已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十七）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 17  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十七</b>（禅波罗蜜）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>施、戒、忍、精进既备，本卷释六度第五度<b>禅波罗蜜</b>。经文一句<b>「不乱不味故，应具足禅波罗蜜」</b>贯穿全卷——读到末章方知：乱有微粗（爱多、慢多、见多），味即爱着禅定之乐。全书关于禅定名相最密集的一卷。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：一部禅定手册</h3>
    <p>呵五欲（色声香味触各设故事）、除五盖（各配偈颂）、行五法入初禅，次第至四禅与四无色定——「四禅八定」的完整路线图。练禅、顶禅、超越三昧等名相皆出于此；乱定不二是般若精神的落脚点。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷偈颂极多（禅为守智藏、禅经偈、五盖诸偈），紫色「偈」段宜慢读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰叁（25 分钟，五欲五盖各选一故事）→ ② 肆伍（10 分钟）→ ③ 陆四禅次第与觉观之辩精读（20 分钟）→ ④ 玖禅波罗蜜·大悲为本（10 分钟）→ ⑤ 拾壹拾贰收束（10 分钟）；捌章阿毗昙名相可先跳读。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">不乱不味</div><div class="sub">本卷经文纲领</div><div class="tap">点击展开</div></div>
    <div class="back">乱有二种：微（爱多、慢多、见多）与粗（起三毒）；味者初得禅定一心爱着。爱与禅相似——摄心坚住、专著难舍，故独以爱名味；于禅受味则坏禅定，如施人望报则无福德。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">禅是波罗蜜之本</div><div class="sub">大富盲人喻</div><div class="tap">点击展开</div></div>
    <div class="back">得禅已怜愍众生：「我当令众生皆得禅定内乐，离不净乐」；不受味、不求报、不随报生，以智慧方便还生欲界度脱众生，是时禅名波罗蜜。众生如大富盲人：多有伏藏不知不见，而行乞求。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">乱定不二</div><div class="sub">取乱生瞋，取定生着</div><div class="tap">点击展开</div></div>
    <div class="back">郁陀罗伽仙人求定时瞋鱼鸟，后生飞狸杀诸鱼鸟；比丘得四禅谓得四道，生邪见堕阿鼻——「多闻持戒禅，未得无漏法，虽有此功德，此事不可信」。菩萨不取乱定二相，五盖实相即禅实相。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="身虽远离众生、心常不舍：静处求定为得实智慧以度一切——如服药将身权息家务，气力平健则修业如故；得禅定力、神通力，还入众生中种种方便开导。"><b>问一</b>菩萨以度众生为事，何以闲坐林泽「独善其身」？</div>
  <div class="qz" data-a="二法：粗心初念名为觉，细心分别名为观——如撞钟，初声大时名为觉，后声微细名为观。二法虽在一心而二相不俱，如日出众星不现。"><b>问二</b>「觉观」是一法还是二法？撞钟之喻怎么说？</div>
  <div class="qz" data-a="增上慢：得四禅误谓得四道果，恃此不复求进；临命终见四禅中阴相，生邪见「无涅槃，佛为欺我」，遂失四禅中阴、见阿鼻中阴相而堕地狱。"><b>问三</b>坐禅持戒的比丘为何堕了阿鼻地狱？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十八</b>　般若波罗蜜——六度以般若为目。施戒忍进禅五度如盲，般若如导；卷十八起正面释「般若波罗蜜」名义：云何是般若、何以名波罗蜜，诸法实相的正面登场。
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
<div class="credits">生成自 split/17.md 双语对勘版与 split/17.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十七（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d17-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d17-trans')}catch(e){}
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
<title>大智度论 · 卷十七 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十七：纸面排印风 ============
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
/* 经→论交替（卷十七经论交替型） */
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
  <h1>大智度论<span class="vol">卷第十七</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">静处求定 — 呵五欲 — 除五盖 — 四禅次第 — 禅波罗蜜 — 乱定不二 — 不乱不味</div>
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
