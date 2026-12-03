#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷三教学页生成脚本（由 build_template.py 复制后重写）

用法（无参可跑，路径固定）：
    python3 study/build_3.py
数据：split/3.md（双语对勘） + split/3.notes.md（词语注释） → study/3.html

卷三结构（通读后手工标注）：
    壹 住王舍城释论第五   「住」义四释 → 王舍城得名三说 → 耆阇崛山 →
                          佛何以多住二城（15 重复次链）→ 耆阇崛山之选（4 重）
    贰 共比丘僧释论第六   17 组【经】/【论】交替：僧团名义 → 阿罗汉赞叹文逐句 →
                          唯除阿难（三轮辩 + 两段得名故事）
    叁 四众义释论第七     三问收卷（五千对五百 / 何以不赞 / 般若第一何以众少）

卷三特有的机械层改造（相对模板）：
    1. split_qa_pairs 只在「对话轮换」处切分：问曰：/答曰： 须居段首或紧邻句末
       标点——卷三有「尔时，世尊以偈答曰：」式的行文答曰，不得切开；
    2. parse_blocks 增补：段尾悬「问曰：/答曰：」（前邻句末标点者）并入下一段段首；
       卷尾段粘连的下一节标题「大智度初品中四众义释论第七」剥离为章头 caption；
    3. emit_range：【经】/【论】标记块渲染为经文/论释分隔线，紧邻【经】的短经文
       （≤60 字）渲染为 lemma-card（卷三 17 组经文全部 ≤60 字）。
"""

import re, os, html

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '3'
SRC   = os.path.join(BASE, 'split', VOL + '.md')
NOTES = os.path.join(BASE, 'split', VOL + '.notes.md')
OUT   = os.path.join(BASE, 'study', VOL + '.html')

# ---------------- 1. 解析正文块 ----------------
PUNCT_TURN = '。？！；：”'   # 问曰：/答曰： 之前出现这些字符，才算对话轮换标记

def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段。
    卷三改造：只在对话轮换处切——问曰：/答曰： 须居段首，或紧邻句末标点；
    「尔时，世尊以偈答曰：」式的行文答曰（前一字非标点）不切。"""
    marks = [m.start() for m in re.finditer(r'问曰：|答曰：', orig)]
    cuts = sorted({0} | {s for s in marks if s == 0 or orig[s - 1] in PUNCT_TURN})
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
    # —— 卷三特例一：段尾悬「问曰：/答曰：」是对话轮换标记（前邻句末标点），
    #    并入下一段段首，否则切分后会产生孤立的标记块（如「……作学人？答曰：」）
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
    # —— 卷三特例二：卷尾段末粘连下一释论节标题（排版痕迹），剥离为章头 caption
    tail = '大智度初品中四众义释论第七'
    for k, b in enumerate(merged):
        if b['orig'].endswith(tail):
            t2 = re.sub(r'《大智度论》关于“四众.*?第七部分。\s*$', '', b['trans'])
            merged[k] = {'orig': b['orig'][:-len(tail)], 'trans': t2}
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
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊺）之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 链 A：「住」义四重训释（章壹·节一） ——
CHAIN_A = [
    ('四威仪之住', '云何名“住”',
     '坐卧行住四威仪皆名住；又为怖魔军众、令弟子欢喜入诸禅定，故住王舍城中。'),
    ('三住：天·梵·圣', '复次，三种住：天住',
     '六欲天法为天住，梵天至非想非非想为梵住，佛辟支佛阿罗汉法为圣住——佛住圣住，怜愍众生故住王舍城。'),
    ('三住重释', '复次，布施、持戒、善心三事',
     '换一套训释：施戒善心为天住，慈悲喜舍为梵住，空无相无作三三昧为圣住——佛于圣住中住。'),
    ('四住·佛住', '复次，四种住',
     '于三住上更立佛住：首楞严等无量三昧、十力、四无所畏、十八不共法、八万四千法藏——佛功德即佛之住处。略说「住」竟。'),
]

# —— 链 B：佛何以多住王舍城·舍婆提（章壹·节四，15 重） ——
CHAIN_B = [
    ('边国不住·华熟则开', '答曰：佛虽大慈等及',
     '沤祇尼等大城是边国、弥离车弊恶人多、善根未熟——如日光不强开未熟之华。'),
    ('生地之恩', '复次，知恩故',
     '憍萨罗是佛生身之地，知恩故多住舍婆提；偈自述雪山边出家求道。'),
    ('二王同住一城', '又是憍萨罗国主波斯匿王',
     '波斯匿王住舍婆提，佛为法王亦住此城——二主应住一处。'),
    ('释种近亲染着', '答曰：佛诸结尽无复余习',
     '佛断尽无异想，但释种弟子多未离欲——近亲属则染着心生。'),
    ('强令出家·释种', '答曰：迦毗罗婆弟子多',
     '佛初还国，净饭王嫌迦叶兄弟形容憔悴，选释种贵子弟强令出家——此诸释比丘不应还生处。'),
    ('亲属如火蛇', '复次，出家法应不近亲属',
     '婆罗门为学问尚不居生处，何况沙门；又舍婆提九亿家，少住则不得度多人。'),
    ('治痈师喻', '复次，迦毗罗婆城中佛生处',
     '迦毗罗婆人善根熟，如痈熟破出脓与药而去；舍婆提杂行人多须久住——佛于尼连禅河成道成就法身，故住王舍城。'),
    ('生身恩·念生地', '答曰：以报生地恩故',
     '报生地恩故多住舍婆提——一切众生皆念生地，虽出家犹诤。'),
    ('法身恩·供养法身', '以报法身地恩故',
     '报法身地恩故多住王舍城——过去未来现在诸佛皆供养法身，师敬尊重。'),
    ('法身胜·五精舍', '法身于生身胜故',
     '法身于生身胜，故二城中多住王舍；又王舍城五精舍冠诸国（竹园在平地），坐禅人所宜。'),
    ('强敌所在·师子偈', '复次，是中有富那罗等六师',
     '六师外道、长爪、提婆达多皆在此城——毒草生处近边必有良药；师子当在虎狼猛兽中吼，智人所可。'),
    ('频婆娑罗之请', '以是大智多闻人皆在王舍城故',
     '大智多闻人皆在此城；频婆娑罗王于伽耶迎佛，得须陀洹道，请佛及僧尽形寿四事供养——佛受请故多住。'),
    ('东方摩伽陀最胜', '复次，阎浮提四方中',
     '东方日初出故为始；摩伽陀国最胜，王舍城十二亿家，人多聪明广学多识。'),
    ('乞食易得三因缘', '复次，有人应得道者',
     '帝释八万诸天当于此地石室得道；千比丘食常供、树提伽等富贵优婆塞、阿波罗逻龙王常降好雨——迦叶结集正择此地。'),
    ('独无饥馑·山中闲静', '如《阿含》及《毗尼》中说',
     '毗耶离、舍婆提皆有饥馑之记，摩伽陀独无；王舍城在山中闲静，平地精舍杂人出入——如是等种种因缘故多住。'),
]

# —— 链 C：何以多住耆阇崛山（章壹·节五，4 重） ——
CHAIN_C = [
    ('五山最胜·近城难上', '答曰：耆阇崛山于五山中最胜故',
     '精舍近城乞食不疲，山难上故杂人不来——下接大迦叶于此山入灭待弥勒的故事。'),
    ('清净鲜洁', '复次，耆阇崛山清净鲜洁',
     '受三世佛及诸菩萨，更无如是处。'),
    ('摩诃衍经多说处', '复次，诸摩诃衍经',
     '大乘经多在此山说——净洁福德闲静，三世诸佛住处，天龙八部守护恭敬。'),
    ('十方菩萨来集·般若最大', '复次，是中十方无量智慧福德大力菩萨',
     '十方菩萨常来见佛听法；诸摩诃衍经中《般若》为最大，今欲说故，云何不住耆阇崛山——收束全章。'),
]

# —— 嵌套辩诤回合（组名, [(锚点, 回合题, 领读), …], 组止点规格） ——
# 止点规格：('jing', 经文lemma首字串)＝该 lemma 之前的【经】标记块；('at', 锚点)＝普通锚点
ROUND_GROUPS = [
    ('心慧解脱之辩', [
        ('问曰：何以说“心得好解脱，慧得好解脱”', '外道也有解脱，何殊之有？',
         '答：外道离欲人一处一道心得解脱，非于一切障法解脱；学人有残结使亦非好解脱——内嵌佛的最后弟子须跋陀的故事。'),
        ('问曰：若一切三界烦恼离故', '佛何以独言染爱离？',
         '答：爱能系闭心，如王来必有将从、捉巾一头余尽随——爱断则余结皆断。结使二分：属爱覆心得心解脱，属见覆慧得慧解脱。'),
    ], ('jing', '心调柔软')),
    ('罗汉在佛边之辩', [
        ('问曰：诸阿罗汉所作已办，更不求进', '既已办，何以常在佛边？',
         '答：阿罗汉从佛得成、受恩最重，应倍供养——如众星绕王，围绕供养故佛德益尊。'),
        ('问曰：若诸阿罗汉所作已办，逮得己利', '不须听法，何以共五千闻般若？',
         '答：佛欲以甚深法试之——三问舍利弗「云何学人」而三默；听法现前乐、心无厌足；住法相应，眷属庄严（栴檀伊兰之喻）。'),
    ], ('jing', '唯除阿难在学地')),
    ('阿难之辩', [
        ('问曰：何以言“唯除阿难”', '阿难是谁被除外？',
         '答：上所赞阿罗汉中阿难不在数——在学地未离欲故。'),
        ('问曰：大德阿难第三师', '多闻第一何以仍是学人？',
         '答：本愿多闻第一（阿罗汉不应作供给人）；智慧多摄心少，二功德不等；贪供给世尊自制不取；处时人未合——待世尊过去、集法众合、婆耆子劝谏，三事合方得漏尽。'),
        ('问曰：大德阿难名，以何因缘', '「阿难」之名从何来？',
         '答：三重立名——先世瓦师发愿「我佛弟子名亦如今佛弟子名」；父母于「欢喜日」作字；端正如明镜，见者心眼欢喜。'),
    ], ('jing', '复有五百比丘尼')),
    ('四众之辩', [
        ('问曰：何以诸比丘五千', '何以比丘五千、余众各五百？',
         '答：女众多短智慧、烦恼垢重，少能断结得解脱证；白衣居家心不净，止得四圣谛作学人——孔雀鸿雁之偈。'),
        ('问曰：如五千阿罗汉皆赞', '三众何以不赞？',
         '答：大众已赞则知余亦赞；别赞比丘尼则外道生谤，赞白衣则言为供养故。'),
        ('问曰：诸余摩诃衍经', '般若第一，何以众反少？',
         '答：大经甚深难解故声闻少——如王有真宝不示凡人；此六千五百尽得道、皆能信；先赞千万中择取最胜五千。'),
    ], ('at', '大智度论卷第三')),
]

# 他宗问难（非论主设问；渲染为虚线边「问难」段，不升问卡）
NANnan = {
    '问曰：诸阿罗汉所作已办，更不求进',
    '问曰：若诸阿罗汉所作已办，逮得己利',
    '问曰：诸余摩诃衍经',
}

# 故事/对话区间（起锚点, 止锚点；止点允许落在段中）
STORIES = [
    ('复次，往古世时，此国有王名婆薮', '略说王舍城本起竟'),      # 婆薮陷地·广车作舍
    ('摩诃迦叶诸弟子入王舍城', '云何不作如是功德'),               # 迦叶入石·弥勒扣山
    ('如经中说', '如是清净乞食活命，故名乞士'),                   # 舍利弗答净目女
    ('是中应说《须跋陀梵志经》', '能差诸病'),                     # 佛的最后弟子
    ('如摩犍提梵志弟子', '眼见求净无是事'),                       # 破「眼见得净」
    ('“是中，云何学人', '诸阿罗汉佛边听法'),                      # 三问三默（单段）
    ('云何父母作字', '是为父母作字'),                              # 净饭王欢喜日作字
]

# 段前领读注（锚＝段首字串；含故事区间的导览与文字校记）
PREF_LEADS = {
    '答曰：有人言': '得名传说一：摩伽陀王生子一头两面四臂，被裂身弃野，罗刹女梨罗合身乳养；长而并兼诸国，取诸国王万八千人置此五山中。',
    '复次，有人言': '得名传说二：先王旧城七次失火，国人疲役；王见五山周匝如城，即作宫中止住，故名王舍城。',
    '复次，往古世时': '得名传说三（本卷第一段大叙事）：往古婆薮王出家作仙人，因「天祀应否杀生」之诤作妄证，渐渐陷入地中；其子广车闻空中声「见希有处应作舍住」，逐鹿见五山，遂建宫舍——王舍城本起。',
    '问曰：何以不护舍婆提弟子': '校记：此问原文两作「舍婆提」，据文意及白话当为「迦毗罗婆」——释种比丘既不应近生处，何以不护迦毗罗婆弟子而多住舍婆提？',
    '摩诃迦叶诸弟子入王舍城': '大迦叶于此山集三藏后入无余涅槃——现神变已，以愿令身不坏，直入山头石内；弥勒出世以足指扣山，迦叶骨身着僧伽梨出，礼佛足已于空中灭度。此山由此是「福德吉处」。',
    '如经中说': '「乞士」义的经证：舍利弗入城乞食，婆罗门女净目逐问「四种口食」——下口（合药种谷）、仰口（观星宿）、方口（通使四方）、四维口（咒术卜筮）皆不净活命，唯清净乞食是比丘活命。',
    '是中应说《须跋陀梵志经》': '佛的最后弟子：百二十岁五通梵志须跋陀，因恶梦得知佛当涅槃，三请见面，问「六师谁是一切智人」——佛以八正道偈答，须跋陀得阿罗汉，先佛取灭。',
    '复次，诸烦恼有二种': '「所作／已办」的二法对辨开始：属爱与属见、色与无色、闻思慧与修慧、四加行与无漏善根……同一格式反复运用，随宜立说。',
    '如摩犍提梵志弟子': '摩犍提梵志的弟子抬尸巡城，唱「见尸得清净道」——佛以偈破之：若眼见即得净，何用智慧功德？故言「正智得解脱」。',
    '“是中，云何学人': '佛三问「云何学人？云何数法人？」舍利弗三默；佛示义端「有生不？」——为灭生故学名学人，以智得无生名数法人。佛尚试问罗汉，何况罗汉不须听法。',
    '云何父母作字': '第二重立名「父母作字」——在净饭王转忧为喜之日得名。中含魔王诳报与树神报喜两偈相对。',
    '是中悉达陀菩萨渐渐长大': '佛传片段：悉达多六年苦行几死，魔王诳净饭王「汝子已了」，菩提树神报「已得道」——王于一悲一喜间，为斛饭王新生的男孩取名「阿难」（欢喜）。',
    '云何依因缘立名': '第三重立名「依因缘立名」：身如明镜，老少好丑皆于身中现，见者心眼欢喜——佛因此听阿难着覆肩衣。末附造论者赞偈。',
}

# 手工升级为问卡的孤立之问（回合首问另自动升卡）
QCARD_ANCHORS = [
    '问曰：如舍婆提',                       # 王舍城得名之问
    '问曰：已知耆阇崛山义',                 # 多住二城之大问
    '问曰：若知恩故多住舍婆提者',           # 迦毗罗婆之问一
    '问曰：何以不护舍婆提弟子',             # 迦毗罗婆之问二
    '问曰：已知多住王舍城、舍婆提因缘',     # 二城之择
    '问曰：若住王舍城，可尔',               # 竹园之问
    '问曰：余更有四山',                     # 四山之问
    '问曰：云何名“所作”？云何名“已办”',     # 所作已办
    '问曰：诸阿罗汉结使应永尽',             # 有结尽之问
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

def jing_before(blocks, text):
    """定位经文 lemma 块（orig 以 text 起头者）之前的那个【经】标记块索引"""
    for i, b in enumerate(blocks):
        o = b['orig']
        if o.startswith(text) or o.startswith('问曰：' + text) or o.startswith('答曰：' + text):
            j = i - 1
            while j >= 0 and blocks[j]['orig'].strip() != '【经】':
                j -= 1
            if j < 0:
                raise SystemExit('【经】标记未找到: ' + text)
            return j
    raise SystemExit('经文 lemma 未找到: ' + text)

# ---------------- 4. 渲染 ----------------
def mark_inline(t):
    t = re.sub(r'^(复次，|又如|更有人言，?)', r'<span class="fu">\1</span>', t, count=1)
    def _mk(m):
        # 只标注「对话轮换」的 问曰：/答曰：（段首或紧邻句末标点）；
        # 「尔时，世尊以偈答曰：」式的行文答曰不加标记
        s = m.start()
        if s == 0 or t[s - 1] in PUNCT_TURN:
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
N_CHAIN = len(CHAIN_A) + len(CHAIN_B) + len(CHAIN_C)

def seg_html(b, voice, chain_no=None, chain_label=None, note=''):
    o_esc = html.escape(b['orig'])
    is_verse = '\n' in b['orig'] and voice != 'jing'
    inner = mark_inline(termify(o_esc, TERMS))
    if is_verse:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has_trans = ' has-trans' if t else ''
    vtag = VOICE[voice]
    kind = ' nan' if (voice == 'q' and NANnan and b['orig'].startswith(tuple(NANnan))) else ''
    chain_attr, rail = '', ''
    if chain_no:
        chain_attr = f' id="ch-{chain_no}"'
        rail = (f'<span class="rail" title="因缘 {chain_no}/{N_CHAIN} · {chain_label}">'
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
    return (f'<div class="qcard has-trans"><span class="qk">问</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card(b):
    """经文卡：【经】分隔线之后的短经文（≤60 字）"""
    inner = termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return (f'<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def main():
    global TERMS
    blocks = parse_blocks()
    TERMS = parse_notes()
    assert len(TERMS) == 45, f'注释解析异常: {len(TERMS)}（应为 ①—㊺ 共 45 条）'

    # —— 卷内定位 ——
    i_title  = find(blocks, '大智度初品中住王舍城')        # 章壹标题（锚点止于①前）
    i_q27    = find(blocks, '问曰：何以不直说般若波罗蜜')   # 全章大问（升 bigq，原块跳过）
    i_zhu1   = find(blocks, '云何名“住”')                  # 链A1
    i_zhu4   = find(blocks, '复次，四种住')                 # 链A4
    i_wsq0   = find(blocks, '“王舍城”者')
    i_wsqE   = find_sub(blocks, '略说王舍城本起竟')
    j_qishan = jing_before(blocks, '耆阇崛山')
    i_q99    = find(blocks, '问曰：已知耆阇崛山义')         # 多住二城之大问
    i_q200   = find(blocks, '问曰：若住王舍城，可尔')        # 竹园之问
    i_endC   = find(blocks, '复次，是中十方无量智慧福德大力菩萨')  # 链C4（章壹末）
    i_sec6   = find(blocks, '大智度共摩诃比丘僧释论第六')    # 章贰标题
    j_gong   = jing_before(blocks, '共摩诃比丘僧')
    i_dashu  = find(blocks, '云何名“大数”')
    j_ah     = jing_before(blocks, '皆是阿罗汉')
    i_wufan  = find(blocks, '一切结、使、流')
    j_tao    = jing_before(blocks, '心得好解脱')
    j_soft   = jing_before(blocks, '心调柔软')
    j_anan   = jing_before(blocks, '唯除阿难在学地')
    j_si     = jing_before(blocks, '复有五百比丘尼')
    i_volend = find(blocks, '大智度论卷第三')

    jing_marks = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【经】']
    lun_marks  = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【论】']
    assert len(jing_marks) == len(lun_marks) == 17, \
        f'经论标记异常: 经{len(jing_marks)} 论{len(lun_marks)}（应各 17）'
    lemma_set = {j + 1 for j in jing_marks}

    # —— 链 ——
    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN_A + CHAIN_B + CHAIN_C:
        n += 1
        chain_map[find(blocks, anc)] = (n, lab, lead)

    # —— 回合 ——
    def resolve_end(spec):
        kind, val = spec
        return jing_before(blocks, val) if kind == 'jing' else find(blocks, val)
    round_spans = []
    for gname, rounds, gend_spec in ROUND_GROUPS:
        e = resolve_end(gend_spec)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, k + 1))

    # —— 故事区间 ——
    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    # —— 问卡：手工集 + 回合首问（他宗问难除外，问难保留「问·难」声部样式）——
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}
    for r in round_spans:
        o0 = blocks[r[0]]['orig']
        if o0.startswith('问曰：') and not (NANnan and o0.startswith(tuple(NANnan))):
            qcard_set.add(r[0])

    SKIP_IDX = {i_q27}          # 大问块已在章首 bigq 中呈现
    CAPTION_IDX = {i_title, i_sec6}

    def voice_of(i, b):
        o = b['orig']
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        if '\n' in o: return 'verse'      # 偈颂优先于故事（故事中的偈仍作偈声部）
        if i in story_set: return 'story'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap if cmap is not None else chain_map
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
            # ——【经】/【论】标记 → 分隔线 ——
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                continue
            # —— 经文 lemma（≤60 字一律入卡） ——
            if i in lemma_set and len(o) <= 60:
                H.append(lemma_card(b))
                continue
            if i in SKIP_IDX:
                continue
            for pa, ld in PREF_LEADS.items():
                if o.startswith(pa):
                    H.append(f'<div class="leadnote">{ld}</div>')
                    break
            if i in CAPTION_IDX or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第三':
                H.append('<div class="caption">—— 大智度论卷第三 终 ——</div>')
                continue
            if i in qcard_set and o.startswith('问曰：'):
                H.append(qcard_html(b))
                continue
            v = voice_of(i, b)
            no, lab, note = cmap.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    def nchar(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b + 1))

    def fmt_n(a, b):
        c = nchar(a, b)
        return f'约{c // 1000}千字' if c >= 1000 else f'{c}字'

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    # ================= 壹 住王舍城耆阇崛山（释论第五） =================
    n_lead = nchar(i_title, i_endC)
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>住王舍城耆阇崛山 · 何以此城此山</h2>
    <span class="meta">释论第五 · {fmt_n(i_title, i_endC)} · 二十三重因缘 · 三段大叙事</span></div>
    <p class="lead">经文正文到这里只有八个字：「佛住王舍城耆阇崛山中」。龙树用近半卷篇幅回答三件事：「住」是什么意思？这座城何以叫「王舍」？佛何以偏偏多住此城此山？——问得越细，「住」的义理越深：从坐卧行住的身体威仪，一直到佛以一切功德为住处。中段婆薮陷地、迦叶入石两段叙事，是全卷的故事高点。</p>''')
    emit_range(i_title, i_q27 - 1)
    q = blocks[i_q27]
    qtxt = q['orig'].replace('问曰：', '', 1)
    qtr = (q['trans'] or '').replace('问：', '', 1)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(qtr)}</p></div>''')
    emit_range(i_q27 + 1, i_zhu1 - 1)

    H.append('''<div class="subsec" id="sub-zhu"><div class="sub-head">「住」义四释</div>
    <p class="lead">「住」字先立名义：从四威仪的身住，到天住、梵住、圣住，再立唯佛所有的「佛住」——四重训释，一层比一层深。佛住王舍城，实是住于圣住。</p>''')
    emit_range(i_zhu1, i_zhu4)
    H.append('</div>')

    H.append('''<div class="subsec" id="sub-wsq"><div class="sub-head">王舍城得名三说</div>
    <p class="lead">舍婆提、迦毗罗婆皆有王宫，何以独此城名「王舍」？三重传说作答——前两说简短，第三说（婆薮仙人妄语陷地、广车王见五山作舍）是本卷第一段大叙事，末句「略说王舍城本起竟」收束。</p>''')
    emit_range(i_wsq0, i_wsqE)
    H.append('</div>')

    H.append('''<div class="subsec" id="sub-qishan"><div class="sub-head">耆阇崛山 · 鹫头山</div>
    <p class="lead">耆阇崛＝鹫头：山顶似鹫；又因城南尸陀林鹫食死人、还集山头而得名。此山于五山中最高大，多好林水，圣人住处——为下文「何以多住此山」立题。</p>''')
    emit_range(j_qishan, i_q99 - 1)
    H.append('</div>')

    H.append('''<div class="subsec" id="sub-duozhu"><div class="sub-head">佛何以多住王舍城、舍婆提</div>
    <p class="lead">本卷第一大问：诸佛普慈如日照万物，何以不住沤祇尼等大城，而多住王舍城、舍婆提？以下十五重因缘作答——中间穿过两重追问：「迦毗罗婆近佛生处，何以不多住」「于此二城，何以多住王舍城」。看左侧因缘轨防迷路。</p>''')
    emit_range(i_q99, i_q200 - 1)
    H.append('</div>')

    H.append('''<div class="subsec" id="sub-shan"><div class="sub-head">耆阇崛山之选</div>
    <p class="lead">既住王舍城，何以不住平地的竹园，而多住难上的耆阇崛山？山近城乞食不疲、难上杂人不来；迦叶在此入灭待弥勒；三世诸佛常住；诸摩诃衍经多说于此——「般若为最大，今欲说故」，收束全章。</p>''')
    emit_range(i_q200, i_endC)
    H.append('</div>')
    H.append('</section>')

    # ================= 贰 共摩诃比丘僧（释论第六） =================
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>共摩诃比丘僧 · 一句经文里的僧团全景</h2>
    <span class="meta">释论第六 · {fmt_n(i_sec6, j_si - 1)} · 十七组经论交替</span></div>
    <p class="lead">听众登场：「共摩诃比丘僧大数五千分，皆是阿罗汉……唯除阿难」。龙树把这一句拆成十七组「经文—论释」交替：僧团的名义（共·摩诃·比丘·僧伽），阿罗汉赞叹文逐句，与唯一的例外阿难。注意铜色「经文」卡与朱色「论释」线的节奏——卡里的每一个词，都会在论释中层层展开。</p>''')
    emit_range(i_sec6, j_gong - 1)

    H.append('''<div class="subsec" id="sub-gong"><div class="sub-head">共·摩诃·比丘·僧伽</div>
    <p class="lead">「共」是七种一：一处、一时、一心、一戒、一见、一道、一解脱；「摩诃」大、多、胜；「比丘」乞士、破烦恼、怖魔；「僧伽」秦言众——如一一树不名为林，比丘和合故僧名生。中插舍利弗答净目女的经典对话，末附四种僧之辨与「大数五千分」小释。</p>''')
    emit_range(j_gong, i_dashu)
    H.append('</div>')

    H.append('''<div class="subsec" id="sub-eluohan"><div class="sub-head">皆是阿罗汉 · 三种训释</div>
    <p class="lead">阿罗汉：贼破（破烦恼贼）、应供（漏尽受天人供养）、不生（后世更不生）——随后「诸漏已尽」「无复烦恼」两句各作一小释，为下面的赞叹文作铺垫。</p>''')
    emit_range(j_ah, i_wufan)
    H.append('</div>')

    H.append('''<div class="subsec" id="sub-jietuo"><div class="sub-head">心得好解脱，慧得好解脱</div>
    <p class="lead">外道也有「心解脱」，凭什么阿罗汉的才叫「好解脱」？两轮辩诤，中间嵌佛的最后弟子须跋陀的故事——唯有八正道处有四沙门果，外道皆无道无果。</p>''')
    emit_range(j_tao, j_soft - 1)
    H.append('</div>')

    H.append('''<div class="subsec" id="sub-gongde"><div class="sub-head">功德谱：心调柔软 → 正智解脱</div>
    <p class="lead">心调柔软（好马善调）→ 摩诃那伽（龙象大力）→ 所作已办（二法对辨）→ 弃担能担 → 逮得己利 → 尽诸有结（果中说因）→ 正智已得解脱（破摩犍提「眼见得净」）——逐句皆是阿罗汉的功德谱，汉传课诵里熟悉的句子在此还原上下文。末附两轮「罗汉何以常在佛边」之辩。</p>''')
    emit_range(j_soft, j_anan - 1)
    H.append('</div>')

    H.append('''<div class="subsec" id="sub-anan"><div class="sub-head">唯除阿难</div>
    <p class="lead">五千阿罗汉中的唯一例外。阿难何以在学地？名字从何来？三轮问答嵌两段故事（先世瓦师发愿、净饭王欢喜日作字）——卷二结集故事里「头未至枕，廓然得悟」的伏笔，在此得到完整解释。</p>''')
    emit_range(j_anan, j_si - 1)
    H.append('</div>')
    H.append('</section>')

    # ================= 叁 四众义（释论第七） =================
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>四众之数 · 五千对五百</h2>
    <span class="meta">释论第七 · {fmt_n(j_si, i_volend)} · 三问收卷</span></div>
    <p class="lead">经文补记听众的另一半：复有五百比丘尼、优婆塞、优婆夷，皆见圣谛。何以比丘五千而余三众各五百？三众何以不赞？般若既是诸经第一大，声闻众何以反而少？——三问收卷，为下一卷正说般若预设缘起。</p>
    <div class="caption">大智度初品中四众义释论第七</div>''')
    emit_range(j_si, i_volend)
    H.append('</section>')

    H.append(OUTRO_HTML)

    def ol_group(chains, start):
        return ''.join(
            f'<a class="ol-ch" href="#ch-{start + i}">{start + i}　{lab}</a>'
            for i, (lab, _, _) in enumerate(chains))
    gA = ol_group(CHAIN_A, 1)
    gB = ol_group(CHAIN_B, 1 + len(CHAIN_A))
    gC = ol_group(CHAIN_C, 1 + len(CHAIN_A) + len(CHAIN_B))
    H.append(FOOT_HTML.replace('OL_CHAIN_A', gA).replace('OL_CHAIN_B', gB).replace('OL_CHAIN_C', gC))

    html_out = ''.join(H)
    open(OUT, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    n_round = len(round_spans)
    print(f'OK -> {OUT}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, '
          f'chains={N_CHAIN}, rounds={n_round}, stories={len(STORIES)}, 无译文块={n_no_trans})')

# ---------------- 5. 页面模板（文案 ◆ 每卷重写；CSS/JS 除标注外保持不动） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷三）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 3  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷三</b>（住王舍城·共比丘僧·四众义）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷是两部书里的哪部分？</h3>
    <p>卷一辩「佛为何说般若」，卷二释「如是我闻」与「婆伽婆」——卷三起逐句进入经文正文：「佛住王舍城耆阇崛山中，共摩诃比丘僧……」为什么是这座城、这座山？与谁同住？读罢本卷，佛陀说法的<b>地点</b>与<b>听众</b>都认了一遍，下一卷才轮到主角「菩萨」。</p>
  </div>
  <div class="icard">
    <h3>怎么读「问答体」？</h3>
    <p><b>问曰</b>多为龙树<b>自设</b>的引导之问；少数是代怀疑者发出的<b>问难</b>（虚线边标注）。<b>答曰</b>是论主作答，<span class="fu-demo">复次</span>表示「再补充一条理由」。本卷新增一种节奏：<b>【经】【论】交替</b>——先立一段经文（铜色「经文」卡），随后在「论释」分隔线下层层展开，全卷共 17 组。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>「缘」是本卷的故事声部：婆薮陷地、迦叶入石、净目问食、须跋陀问道、阿难得名……叙事密度为前两卷之最。正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 「住」义与王舍城得名（15 分钟，婆薮故事是叙事高点）→ ② 多住王舍城的十五重因缘（20 分钟，抓住「法身恩」「强敌所在」「乞食易得」）→ ③ 阿罗汉赞叹文（25 分钟，须跋陀与阿难两段故事勿跳）→ ④ 四众之辩（10 分钟，收卷）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">「住」有四层</div><div class="sub">四威仪 → 天住梵住圣住 → 佛住</div><div class="tap">点击展开</div></div>
    <div class="back">从身体的坐卧行立，到天住（施戒善心）、梵住（慈悲喜舍）、圣住（空无相无作三三昧），直至以首楞严三昧、十力、十八不共法为住处的「佛住」——佛住王舍城，实是住于圣住，为怜愍众生故。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">生身恩与法身恩</div><div class="sub">两城之择的密意</div><div class="tap">点击展开</div></div>
    <div class="back">多住舍婆提为报生身之恩，多住王舍城为报法身之恩——法身于生身胜；加上五精舍、乞食易得、强敌所在，耆阇崛山成为说般若的圣地：「诸摩诃衍经中般若为最大，今欲说故」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">一篇阿罗汉赞叹文</div><div class="sub">诸漏已尽……正智已得解脱</div><div class="tap">点击展开</div></div>
    <div class="back">「诸漏已尽，无复烦恼，心得好解脱……所作已办，弃担能担，逮得己利，尽诸有结，正智已得解脱」——逐句皆是阿罗汉的定义：乞士、破贼、不生，心慧二解脱。唯除阿难：多闻第一的学人，待三事合方得漏尽。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="说方、时、人，令人心生信故——地点、时间、人物都交代了，闻者才能起信；「住王舍城」正是经首六成就中的处所成就。"><b>问一</b>佛为什么不直说般若波罗蜜法，而先说「佛住王舍城」？</div>
  <div class="qz" data-a="乞食易得三因缘：频婆娑罗王约敕宫中常作千比丘食、树提伽等富贵优婆塞多、阿波罗逻龙王受化常降好雨——大迦叶结集三藏，正因此选定王舍城耆阇崛山。"><b>问二</b>佛多住王舍城的诸多因缘里，哪一条直接关系到后来的结集？</div>
  <div class="qz" data-a="本愿「多闻众中最第一」，阿罗汉不应作供给人；听持诵利多故智慧多、摄心少；贪供给世尊自制不取；处时人未合——待世尊过去、集法众合、婆耆子劝谏，三事合故得漏尽。"><b>问三</b>阿难常随佛侧、多闻第一，何以至今只是须陀洹？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷四</b>　听众的另一半登场：经文接着说「菩萨摩诃萨」。何谓「菩萨」？何谓「摩诃萨埵」？龙树将用大量譬喻为大乘行人画像——般若的法席，从声闻众转向菩萨众。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 住王舍城耆阇崛山</a>
  <a class="ol-sub" href="#sub-zhu">· 「住」义四释</a>
  OL_CHAIN_A
  <a class="ol-sub" href="#sub-wsq">· 王舍城得名三说</a>
  <a class="ol-sub" href="#sub-qishan">· 耆阇崛山·鹫头山</a>
  <a class="ol-sub" href="#sub-duozhu">· 佛何以多住二城</a>
  OL_CHAIN_B
  <a class="ol-sub" href="#sub-shan">· 耆阇崛山之选</a>
  OL_CHAIN_C
  <a class="ol-sec" href="#sec-2">贰 共摩诃比丘僧</a>
  <a class="ol-sub" href="#sub-gong">· 共·摩诃·比丘·僧伽</a>
  <a class="ol-sub" href="#sub-eluohan">· 皆是阿罗汉（三释）</a>
  <a class="ol-sub" href="#sub-jietuo">· 心慧得好解脱</a>
  <a class="ol-sub" href="#sub-gongde">· 功德谱：柔软→正智</a>
  <a class="ol-sub" href="#sub-anan">· 唯除阿难</a>
  <a class="ol-sec" href="#sec-3">叁 四众之数</a>
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/3.md 双语对勘版与 split/3.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷三（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d3-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d3-trans')}catch(e){}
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
<title>大智度论 · 卷三 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷三：纸面排印风 ============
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
/* ---- 经/论分隔线 与 经文声部（卷三：17 组【经】【论】交替） ---- */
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
  <h1>大智度论<span class="vol">卷第三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">「住」义四重 — 王舍城本起三说 — 多住此城此山的因缘 — 比丘僧与阿罗汉赞叹文 — 唯除阿难 — 四众之数</div>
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
