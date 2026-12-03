#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十五 教学页生成脚本

用法（在项目根目录运行，参数可选）：
    python3 study/build_15.py split/15.md split/15.notes.md study/15.html

数据：
    split/15.md        原文＋白话逐段对照
    split/15.notes.md  ① 术语　释义……（49 条）
输出：
    study/15.html      单文件自包含教学页（一卷一页）

卷十五结构（通读 split/15.md 后手工标注）：
    章壹  法忍总义——云何名法忍：生忍与法忍、内六情外六尘不着不受
          （引《维摩诘经》不二入法门）、心法与非心法之分
    章贰  外忍（非心法）——寒热风雨无增损云何而忍：恼乱自生、宿罪自作、
          净愿转利、人身可修、受身皆苦、为法受苦
    章叁  内忍（心法）——结使是内魔贼：魔军十支偈、遮而不断（不堕阿罗汉）、
          正思惟不随、无脂肥羊、心柔软易忍、于结不瞋功德不爱
    章肆  一异三门观——一相（可识可知可缘）、二门、三门、三种法印
    章伍  十四难——佛置答不答：毒箭之喻、心重病、深法信受、菩萨与二乘之别
    章陆  实相之辩——实相不可破、常无常之辩（方便语/直语）、名字有无之辩、
          有无二见之破（观心刹那生灭）、空与恶取空
    章柒  忍之资粮——禅定力、破无明毒、常空能信、种种智慧门总收、
          三种行清净·不动不退
    章捌  精进波罗蜜义第二十六——精进何以居第四：福德智慧二门、
          禅智之根、福德不能得道、精进利益、呵懈怠、欲·精进·不放逸、
          林神警惰

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅 voice_of 中把「故事区间内的
多行偈颂」仍按偈声部渲染（魔军十军偈、懈怠偈不入「缘」声部）。
标注取舍（宁保守）：无脂肥羊、顶生王等段内短譬喻不整段转「缘」声部；
仅三处完整叙事段（佛苦行魔军、十四难毒箭对话、林神警惰）标为故事。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '15'
SRC   = os.path.join(BASE, 'split', '15.md')
NOTES = os.path.join(BASE, 'split', '15.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '15.html')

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

# ---------------- 2. 语义标注层 ◆ 卷十五（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：法忍总义（3 目）——
CHAIN1 = [
    ('生忍与法忍', '云何名法忍？忍诸恭敬',
     '忍「众生」是生忍，忍「法」是法忍——恭敬供养与瞋恼淫欲，人与法两路皆须忍。'),
    ('内不着·外不受', '复次，法忍者，于内六情',
     '内六情不着、外六尘不受，二不作分别；引《维摩诘经》不二入法门——文殊说默皆未尽，维摩诘默然无言。'),
    ('心法与非心法', '复次，一切法有二种',
     '法忍所忍两层：非心法（寒热风雨饥渴老病死）与心法（瞋恚忧疑、淫欲憍慢）——下文外忍内忍由此展开。'),
]

# —— 章贰链：外忍（5 目）——
CHAIN2 = [
    ('恼乱自生故当忍', '答曰：虽无增损',
     '风雨虽无增损，不忍则自生恼乱忧苦、害菩萨道；非但杀恼得罪，恶心作因缘即有罪——寒热风雨能生恶意故当忍。'),
    ('宿罪自作·净愿转利', '复次，菩萨自知宿罪因缘',
     '「生此苦处，此我自作，我应自受」；又自发净愿「我成佛时国中无此众苦」——不净国土反成菩萨之利。'),
    ('人身可修，天乐难修', '复次，菩萨思惟：“知此人身',
     '人身无牢、为老病死所逐，却正可修福；天身清净而耽着天乐，如醉人不得修道出家。'),
    ('受身皆苦', '复次，菩萨思惟：“我受此四大',
     '富贵者常怀畏怖，如肥羊早就屠机、如乌衔肉众乌逐之；出家今世苦后世福，在家今世乐后世苦——受身无不有苦。'),
    ('为法受苦，当得大利', '复次，菩萨思惟：“一切世间皆苦',
     '无量劫中受众苦而无所利益；今日为众生求佛道——阿鼻泥犁尚当忍之，何况小苦。'),
]

# —— 章叁链：内忍（8 目）——
CHAIN3 = [
    ('不忍则与凡人不异', '答曰：菩萨思惟：“我虽未得道',
     '结未断而能忍，方名菩萨；若得道断结，则无法可忍。'),
    ('内外二魔军', '复自思惟：“若我得道',
     '饥渴寒热是外魔军，结使烦恼是内魔贼——引佛苦行六年、魔王劝退之变，菩萨答「我今当破汝大力内军，何况外军」。'),
    ('十军偈', '答曰：“欲是汝初军',
     '欲、忧愁、饥渴、渴爱、睡眠、怖畏、疑悔、瞋恚、利养虚称、自高蔑人——魔王内军十支，禅智力破之。'),
    ('遮而不断，忍而不随', '复次，菩萨于诸烦恼中',
     '断结则所失甚多、堕阿罗汉道与根败无异——故遮而不断，以修忍辱、不随结使。'),
    ('正思惟故不随', '问曰：云何结使未断而能不随',
     '正思惟故，虽有烦恼而能不随。'),
    ('无脂肥羊之喻', '复次，思惟观空、无常相故',
     '系羊以草谷好养、日三以狼怖之——肥而无脂；菩萨见无常苦空之狼，令结使脂消、功德肉肥。'),
    ('心柔软易修忍', '复次，菩萨功德福报无量故',
     '功德无量故其心柔软、结使薄；如师子王见人叩头求哀则放令去，虎豹小物不能尔。'),
    ('于结不瞋，功德不爱', '复次，菩萨智慧力',
     '观瞋恚有恶、忍辱有德故能忍结使；系结贼不令纵逸而行功德；实知诸法相故，于结不瞋、功德不爱。'),
]

# —— 章肆链：一异三门（5 目）——
CHAIN4 = [
    ('一切法一相', '复次，菩萨于一切法',
     '可识相、可知相、可缘相故言一——三门观「一」，破异相而不着一。'),
    ('一而假名千万', '复次，有人言：一切法各皆一',
     '一复有一名为二，乃至千万皆是一而假名——又一「一」门。'),
    ('观一切为二', '复次，菩萨观一切为二',
     '内外、有无、空不空、常非常、我无我……无量二门，破一不着二。'),
    ('观一切为三', '复次，菩萨或观一切法为三',
     '下中上、善不善无记、有无非有非无……无量三门，破一不着异。'),
    ('三种法印：信故能忍', '复次，菩萨虽未得无漏道',
     '未得道而能信无漏圣法与三法印（有为无常、诸法无我、涅槃实法）——得道者自知，菩萨信受，是名法忍。'),
]

# —— 章伍链：十四难（4 目）——
CHAIN5 = [
    ('十四难不答：戏论无益', '复次，于十四难',
     '常无常等十四难是斗诤法，佛置而不答；菩萨观察无碍、不失中道。'),
    ('十四难是心重病', '复次，菩萨欲作一切智人',
     '推求实相故于十四难不滞不碍，知其是心重病，能出能忍。'),
    ('深法信受：不断不常', '如佛所言：“诸法虽空',
     '诸法虽空亦不断不灭，虽无神亦不失罪福——念顷转灭不停而业果不失，如是甚深能信能受不疑不悔。'),
    ('菩萨与二乘之别', '复次，阿罗汉、辟支佛',
     '二乘畏恶生死早求涅槃；菩萨求一切智、怜愍众生、欲了了知实相——是中能忍，是名法忍。'),
]

# —— 章柒链：忍之资粮（5 目）——
CHAIN6 = [
    ('禅定力故无疑悔', '复次，禅定力故',
     '心柔软清净，闻实相应心与会；疑悔是欲界系法，粗恶不入柔软心。'),
    ('破无明毒', '复次，菩萨思惟：“凡夫人',
     '凡夫无明毒故非常作常想、苦作乐想、无我作我想；得圣实智慧破无明毒，弃舍不着。'),
    ('常空能信能受', '复次，观一切诸法',
     '观一切法从本已来常空、今世亦空，能信能受——引出「空岂非恶取空」之问。'),
    ('种种智慧门总收', '如是等种种入智慧门',
     '观实相心不退不悔、不随诸观亦无所忧，自利利他，是名法忍。'),
    ('三种行清净·不动不退', '是法忍有三种行清净',
     '不见忍辱法、不见己身、不见骂辱人——三轮体空；住般若故具足羼提，瞋恚不生、心无所疑。'),
]

# —— 章捌链：精进波罗蜜义第二十六（10 目）——
CHAIN7 = [
    ('施戒忍世常有', '答曰：布施、持戒、忍辱',
     '精进是一切善法本、应最在初——然施戒忍世间常有，畜生亦知布施，畏罪性善亦能持戒，不须精进波罗蜜。'),
    ('福德智慧二门', '欲成佛道，凡有二门',
     '施戒忍是福德门，般若实相是智慧门；入智慧门则不厌生死、不乐涅槃，二事一故。'),
    ('精进为禅智之根', '今欲出生摩诃般若波罗蜜',
     '般若要因禅定，禅定须大精进——譬如风中燃灯不能照物，灯在密屋明必能照。'),
    ('福德不能得道', '问曰：有人言：但行布施',
     '顶生王天雨七宝、释天分座而不能得道；罗频珠阿罗汉乞食七日空钵而还——要须勤大精进。'),
    ('精进之利益', '问曰：菩萨观精进',
     '今世后世道德利益皆由精进得；自度身尚当勤急，何况誓愿度一切。'),
    ('精进是善法之本', '复次，精进法，是一切诸善法',
     '乃至阿耨多罗三藐三菩提皆从精进不放逸生；如雨润种，先世福德非精进不能生。'),
    ('云何增益精进', '问曰：菩萨欲得一切佛法',
     '从初发心作誓愿「常为一切，不自惜身；若惜身者，于诸善法不能成办」——以是增益精进。'),
    ('呵懈怠·懈怠贼', '复次，菩萨种种因缘',
     '懈怠黑云覆诸明慧、如毒食初香久则杀人——偈言「一切诸贼中，无过懈怠贼」。'),
    ('欲·精进·不放逸', '如是精进，佛有时说为',
     '初欲去名欲，发行不住名精进，自劝励不稽留名不放逸——欲生精进，精进生不放逸。'),
    ('林神警惰：自强精进', '如一小阿兰若',
     '林神入尸骨歌舞警醒懈怠比丘，复现十头口出火——比丘大怖专精念法，即得阿罗汉道。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)

# 嵌套辩诤回合（章陆实相之辩四组 + 章柒空与恶取空一组，共十三回合）
ROUND_GROUPS = [
    ('实相之辩', [
        ('问曰：云何观诸法实相', '云何观诸法实相？',
         '答：观知诸法无有瑕隙、不可破不可坏，是为实相。'),
        ('问曰：一切语，皆可答、可破', '言语皆可破，何谓不可坏？',
         '答：言语道过、心行处灭，常不生不灭如涅槃相——若实有不应无，先有今无则是断灭。'),
    ], '复次，诸法不应是常'),
    ('常无常之辩', [
        ('复次，诸法不应是常', '常与无常皆不立',
         '常则无罪福缚解、世间即是涅槃；无常则是断灭，因缘果报亦失。'),
        ('问曰：汝言“佛法中常亦不实', '佛说常无常，岂非实？',
         '答：圣人有二种语——方便语为人对治（说无常拔三界着乐），直语说实相。'),
        ('问曰：佛法常空相中', '非有非无何谓愚痴论？',
         '答：实相不受不着；汝于非有非无受着，则可说可破——是心生处、斗诤处。'),
    ], '复次，有、无二边'),
    ('名字有无之辩', [
        ('复次，有、无二边', '有无二见皆虚诳',
         '观生住为有见相、老坏为无见相，三界众生多着此二见；实有则不应无——名字和合所生法不可得。'),
        ('问曰：名字所生法', '名字和合实有否？',
         '答：若无法，名字为谁而和合？诸法以心识故知有——识知则非实有，如地坚待身根身识。'),
        ('问曰：身根，身识', '地不待人知而坚？',
         '答：先自知或从他闻则知坚相，不知不闻则无坚相；酥蜡舍坚堕湿、水寒转坚——诸法皆可转。'),
    ], '复次，是有见，为贪欲'),
    ('有无二见之破', [
        ('复次，是有见，为贪欲', '有见从烦恼生',
         '有见为贪瞋痴结缚斗诤故生；佛法相善净故，凡生欲恚处皆非实。'),
        ('弹指顷有六十时', '观心刹那生灭入空',
         '一一时中心有生灭，观心如流水灯焰即入空智门；先生后生、生灭先后皆不可得，故心数法乃至无为亦无。'),
        ('若诸法无者，有二种', '断灭无则破三宝',
         '断灭故无则坏因缘罪福；常无则无四谛、无法宝僧宝佛宝——善恶同门、是非一贯，谁当信之？'),
        ('若不堕此有、无见', '中道实相：三祇诸佛共证',
         '过现未恒河沙诸佛所知所说；信心大故不疑不悔，信力大故能持能受。'),
    ], '复次，禅定力故'),
    ('空与恶取空', [
        ('问曰：若从本已来常空', '观空岂非恶取空？',
         '答：取相心着是恶邪见；观空不着、不生邪见，是为法忍——「诸法性常空，心亦不着空，如是法能忍，是佛道初相」。'),
    ], '如是等种种入智慧门'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：汝言“佛法中常亦不实',   # 难者执佛法常无常皆实
    '问曰：佛法常空相中',           # 难者护非有非无
    '问曰：名字所生法',             # 难者执名字和合实有
    '问曰：身根，身识',             # 难者执地不待人知而坚
    '问曰：若从本已来常空',         # 难者谓观空是恶邪
    '问曰：有人言：但行布施',       # 「有人言」：福德自足论者
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如说佛苦行六年', '答曰：“欲是汝初军'),   # 佛苦行六年·魔王劝退·十军偈
    ('佛告：“痴人！', '佛言：“汝亦如是'),       # 十四难·毒箭之喻对话
    ('如一小阿兰若', '是名自强精进不放逸力'),   # 林神警惰比丘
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
    i_title   = find(blocks, '大智度论释初品中羼提波罗蜜')   # 卷首标题（①前截断）
    i_title26 = find(blocks, '大智度论释初品中毗梨耶波罗蜜') # 精进品第二十六标题（㊴前截断）
    i_volend  = find(blocks, '大智度论卷第十五')

    chain_map, n = {}, 0
    for lab, anc, lead in (CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN7):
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
            if i in (i_title, i_title26) \
               or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第十五 终 ——</div>')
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

    # —— 壹 法忍总义 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>法忍总义 · 生忍与法忍</h2>
    <span class="meta">三目 · 约{chars(0, 5)}千字</span></div>
    <p class="lead">卷十四释「生忍」既毕，本卷释<b>「法忍」</b>：忍恭敬供养之「法」、瞋恼淫欲之「法」。开篇三层：何谓法忍——内六情不着、外六尘不受，引《维摩诘经》不二入法门；再分所忍为<b>心法与非心法</b>，全卷结构由此铺开。</p>''')
    emit_range(0, 4)
    H.append('</section>')

    # —— 贰 外忍 ——
    q = blocks[5]
    qtxt = q['orig'].replace('问曰：', '', 1)
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>外忍 · 寒热风雨何以忍</h2>
    <span class="meta">五目 · 约{chars(5, 11)}千字</span></div>
    <p class="lead">非心法之忍先起一难：对众生忍有罪福可计，寒热风雨<b>无有增损</b>，忍它做什么？答曰：不忍则自生恼乱、害菩萨道，且恶意一起即已有罪。接着五重复次层层递进：宿罪自作、净愿转利、人身可修、受身皆苦、为法受苦。</p>''')
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(q['trans'])}</p></div>''')
    emit_range(6, 10)
    H.append('</section>')

    # —— 叁 内忍 ——
    q = blocks[11]
    qtxt = q['orig'].replace('问曰：', '', 1)
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>内忍 · 结使魔军与不断结</h2>
    <span class="meta">八目 · 约{chars(11, 27)}千字</span></div>
    <p class="lead">心法之忍是本卷精华：结使是<b>内魔贼</b>，引佛苦行六年魔王劝退之变，十军偈历数欲、忧愁、疑悔、瞋恚诸军。最要紧的一转：<b>「应当修忍，不应断结」</b>——断结堕阿罗汉道，与根败无异；无脂肥羊之喻示「遮而不断」的功夫。</p>''')
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(q['trans'])}</p></div>''')
    emit_range(12, 26)
    H.append('</section>')

    # —— 肆 一异三门 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>一异三门 · 观法之网</h2>
    <span class="meta">五目 · 约{chars(27, 34)}千字</span></div>
    <p class="lead">菩萨观法有三张网：<b>一相</b>（可识·可知·可缘故言一）、<b>二门</b>（内外有无）、<b>三门</b>（下中上、善不善无记）——无量门破异相而各不执着。末以<b>三种法印</b>收：未得道而能信受，正是法忍的本色。</p>''')
    emit_range(27, 33)
    H.append('</section>')

    # —— 伍 十四难 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>十四难 · 毒箭之喻</h2>
    <span class="meta">四目 · 约{chars(34, 40)}千字</span></div>
    <p class="lead">世间常无常等<b>十四难</b>，佛置而不答——是斗诤法、是戏论。中夜思惟不能通达的比丘以退师相要挟，佛以<b>毒箭</b>斥之：中箭者当急出箭涂药，何暇先问箭羽出于何山？十四难是心重病，能出能忍，是名法忍。</p>''')
    emit_range(34, 39)
    H.append('</section>')

    # —— 陆 实相之辩 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>实相之辩 · 常无常与有无</h2>
    <span class="meta">五组十三回合 · 约{chars(40, 67)}千字</span></div>
    <p class="lead">本卷义理主战场：<b>云何观诸法实相</b>？四组攻防层层推进——实相不可破；常与无常皆不立（圣人方便语对机）；名字和合之有无俱虚；末破有无二见、归中道实相。一言蔽之：<b>「言语道过，心行处灭」</b>。</p>''')
    emit_range(40, 66)
    H.append('</section>')

    # —— 柒 忍之资粮 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>忍之资粮 · 空而不着</h2>
    <span class="meta">五目 · 约{chars(67, 75)}千字</span></div>
    <p class="lead">凭什么能忍深法？——<b>禅定力</b>故心柔软无疑悔、<b>智慧力</b>故破无明毒。观一切法从本已来常空，能信能受；有人问「观空岂非恶取空」，答曰：<b>取相心着是恶邪见，观空不着即是法忍</b>。末以三轮体空的清净法忍收卷前半。</p>''')
    emit_range(67, 74)
    H.append('</section>')

    # —— 捌 精进波罗蜜义第二十六 ——
    q = blocks[80]
    qtxt = q['orig'].replace('问曰：', '', 1)
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>精进波罗蜜义第二十六</h2>
    <span class="meta">十目 · 约{chars(75, 116)}千字</span></div>
    <p class="lead">卷末转入<b>精进波罗蜜</b>（毗梨耶）：先答「精进是一切善法本，何以居第四」——施戒忍世常有、不须精进，今求禅定智慧故精进为根；福德二喻（顶生王、罗频珠）证福德不能得道。呵懈怠偈直斥<b>「一切诸贼中，无过懈怠贼」</b>。</p>''')
    emit_range(75, 79)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(q['trans'])}</p></div>''')
    emit_range(81, 115)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 法忍总义', CHAIN1), ('sec-2', '贰 外忍·寒热风雨', CHAIN2),
                             ('sec-3', '叁 内忍·结使魔军', CHAIN3), ('sec-4', '肆 一异三门', CHAIN4),
                             ('sec-5', '伍 十四难·毒箭', CHAIN5), ('sec-6', '陆 实相之辩（十三回合）', []),
                             ('sec-7', '柒 忍之资粮·空而不着', CHAIN6), ('sec-8', '捌 精进波罗蜜', CHAIN7)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷十五已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十五）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 15  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十五</b>（羼提·忍辱 + 精进初门）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷十四释「生忍」既毕，本卷释<b>「法忍」</b>：忍恭敬供养与瞋恼淫欲之「法」——从寒热风雨到结使烦恼，从一异三门到实相中道。卷末接<b>「毗梨耶波罗蜜义第二十六」</b>开讲精进，至「精进何以居第四」而止，卷十六续之。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：遮而不断</h3>
    <p>菩萨面对烦恼<b>「应当修忍，不应断结」</b>——断结即堕阿罗汉道、与根败无异：忍辱在此不是压制，而是与烦恼共处而不随的功夫。十四难<b>毒箭喻</b>与「常无常皆方便语」之辩，是本书对待玄问的两种示范。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷「复次」多达六十五处，左侧朱圈进度轨为你防迷路。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰通读（15 分钟）→ ② 叁内忍与十军偈精读（15 分钟）→ ③ 陆实相之辩精读（20 分钟）→ ④ 伍毒箭喻（10 分钟）→ ⑤ 柒空而不着（10 分钟）→ ⑥ 捌精进选读（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">遮而不断，忍而不随</div><div class="sub">结使是内魔贼</div><div class="tap">点击展开</div></div>
    <div class="back">若断结者所失甚多、堕阿罗汉道中与根败无异——故菩萨遮而不断，以修忍辱不随结使。如无脂肥羊：日三以狼怖之，肥而无脂；见无常苦空之狼，令结使脂消、功德肉肥。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">方便语与直语</div><div class="sub">常无常皆对治，非实相</div><div class="tap">点击展开</div></div>
    <div class="back">圣人有二种语：方便语为人对治（说无常为拔三界着乐），直语说实相。实相不受不着——若于非有非无受着，仍是可说可破的斗诤处。「言语道过，心行处灭」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">观空不着，是名法忍</div><div class="sub">诸法性常空，心亦不着空</div><div class="tap">点击展开</div></div>
    <div class="back">若观毕竟空取相心着，是为恶邪见；观空不着、不生邪见，是为法忍。「如是法能忍，是佛道初相」——法忍不是忍住什么，而是于一切见（包括空见）不取不着。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="虽无增损，不忍则自生恼乱忧苦、害菩萨道；且非但杀恼众生故得罪，为恶心作因缘故有罪——寒热风雨虽无增损，然能生恶意故得罪，是故应当忍。"><b>问一</b>寒热风雨对「我」无有增损，菩萨为什么还要忍？</div>
  <div class="qz" data-a="若断结者所失甚多，堕阿罗汉道中，与根败无异——菩萨要的不是自了，而是留惑润生、为众生久住世间；故遮而不断，以忍辱力不随结使。"><b>问二</b>菩萨为什么「应当修忍，不应断结」？</div>
  <div class="qz" data-a="十四难是斗诤法，于法无益，但是戏论。如毒箭喻：中箭者当急出箭涂药，不应先问箭竹何山、箭羽何鸟——若待尽知，此则已死；求之未得则失慧命。"><b>问三</b>佛为何不答「十四难」？毒箭之喻怎么说？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十六</b>　精进波罗蜜续：罗刹粘身「我心终不为汝息」、菩萨天眼观五道轮转与八大地狱（全书最长的地狱描写）、鹿王本生「我实是畜兽，名曰人头鹿」、身心精进之辨——众生无尽，精进亦无尽。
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
<div class="credits">生成自 split/15.md 双语对勘版与 split/15.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十五（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d15-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d15-trans')}catch(e){}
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
<title>大智度论 · 卷十五 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十五：纸面排印风 ============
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
/* 经→论交替（卷十五捌章经论交替型） */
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
  <h1>大智度论<span class="vol">卷第十五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">法忍总义 — 外忍 — 内忍魔军 — 一异三门 — 十四难毒箭 — 实相之辩 — 精进居第四</div>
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
