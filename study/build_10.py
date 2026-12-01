#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_10.py

数据：
    split/10.md        原文＋白话逐段对照
    split/10.notes.md  ① 术语　释义……（50 条）
输出：
    study/10.html      单文件自包含教学页（一卷一页）

卷十结构（通读 split/10.md 后手工标注）：
    本卷为「十方菩萨来释论之余」：普明菩萨从多宝世界出发，受千叶金莲，
    率四众俱来，中道供养、到已问讯、散华供佛、世界变宝、十方云集。
    全卷以「经一句→论一节」的短对节奏推进（15 组【经】【论】），
    唯一的大攻防是章柒「方」之辩（外道六法藏立方实有 → 日绕须弥破之）。
    分八章：壹佛答普明／贰普明来意／叁千叶金莲／肆四众俱来／伍问讯之法／
    陆散华供佛·十号偈／柒「方」之辩／捌变为宝·十方云集。

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅 voice_of 中把「故事区间内的
多行偈颂」仍按偈声部渲染（罗睺罗四偈、富那婆薮偈不入「缘」声部）。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '10'
SRC   = os.path.join(BASE, 'split', '10.md')
NOTES = os.path.join(BASE, 'split', '10.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '10.html')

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

# ---------------- 2. 语义标注层 ◆ 卷十（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前；
# 个别段首个角标位置太靠前（如「如手居士⑥」），锚点截在角标之前即可。

# —— 章壹链：佛答普明（5 目）——
CHAIN1 = [
    ('佛应答问：须弥山之难', '答曰：佛虽入深禅定',
     '佛如须弥山小风不动，然大慈悲风至则散身无数入五道；又实不动常入禅定——身边出声应物如响，如摩尼珠随欲而与。'),
    ('三密：身·语·意', '如说《密迹金刚经',
     '一会众生或见金身或见丈六，或闻布施或闻般若——各各随心所闻；身密语密，凡夫二乘皆不能测。'),
    ('目连寻声不得边', '是时目连心念',
     '目连以神足过无量千万亿佛世界而息，闻佛音声如近不异；彼佛告言：过无量亿劫不能得其边际。'),
    ('不应问佛何以答', '复次，佛出世，为断众生疑',
     '佛出世为断众生疑而说法——如不应问灯何以除闇，不应问佛何以答。'),
    ('「是彼神力」与等觉', '答曰：示无吾我',
     '诸佛平等何以言「是彼神力」？示无吾我、灭嫉慢故；亦破梵王毗纽「天地我化作」之慢——诸佛实语不破因缘法相。'),
]

# —— 章贰链：普明来意（3 目）——
CHAIN2 = [
    ('三事无厌足', '答曰：诸菩萨常欲见佛',
     '见佛无厌、听法无厌、见菩萨僧无厌——手居士身微细没失如消苏不得立地，三事无厌生净居天；声闻尚尔，何况法性身菩萨。'),
    ('二种三昧：佛与菩萨', '答曰：有二种三昧',
     '佛三昧、菩萨三昧二种——诸菩萨于菩萨三昧中得自在，非佛三昧中。'),
    ('文殊不能觉，弹指即觉', '如说《诸佛要集经',
     '文殊动三千大千世界不能令入定女起，弃诸盖菩萨一弹指便觉——法缘深浅、于佛三昧功德未满。'),
]

# —— 章叁链：千叶金莲 · 一心敬慎（7 目）——
CHAIN3 = [
    ('「欲往随意」六义', '答曰：佛于弟子爱断故',
     '爱断心不着；未得佛眼少疑故任往；遥见佛身小生慢故诫「但听法」；闻法相正同增益大信；先世因缘如绳系雀；此间菩萨见远来者自励——六义答「欲往随意」。'),
    ('以华为信', '答曰：随世间法行故',
     '二国王力势虽同亦相赠遗；示善软心故；诸佛恭敬法故供养于法——三世诸佛皆以诸法实相为师。'),
    ('佛亦爱福德：纴针', '如佛在时，有一盲比丘',
     '盲比丘纴针，佛自言「我是爱福德人」为纴针——功德虽满，深知功德恩；如百岁老翁而舞，为教子孙。'),
    ('莲华三品：人·天·菩萨', '答曰：如《华手经》中说',
     '十方佛皆以华供养释迦文佛；莲华三种：人华十余叶、天华百叶、菩萨华千叶——娑婆唯有化华千叶，故遣千叶金莲。'),
    ('三业供养', '答曰：手自供养是身业',
     '手自供养身业、软言问讯口业、能起二业意业——三业得功德牢固，与佛道作因缘。'),
    ('一心敬慎：娑婆菩萨难近', '答曰：佛、辟支佛、阿罗汉',
     '魔与结使皆贼，入贼中行应自慎护；优波鞠多六通大德，犹被百二十岁比丘尼以一钵麻油试出惭愧——六群比丘入户不令油弃，威仪胜汝。'),
    ('娑婆利智：利刀喻', '答曰：实如所言',
     '多宝菩萨远来见此世界不如必生轻慢，故佛诫一心敬慎；乐处生人多不勇猛——娑婆三恶道老病死故易得厌心，如利刀着好饮食则生垢，石磨之垢除刀利。'),
]

# —— 章肆链：四众俱来 · 中道供养（5 目）——
CHAIN4 = [
    ('四种力俱来', '答曰：尽是四种人力',
     '自力、普明力、宝积佛力、释迦光明力——如转轮圣王飞行，四种兵营一切皆飞从；力势薄者以普明菩萨力故得来。'),
    ('何不独来·佛弟子七众', '答曰：翼从所宜故',
     '翼从所宜如王出有营从；七众——二在家五出家，各分大小；童子能来者「在功德，不在大小」：佛法无大小贵贱，如服药以除病为主。'),
    ('菩萨供养法：龙王喻', '答曰：是诸菩萨非作人',
     '非人天法供养——身入禅定、身边出无量身化作供养具满诸佛世界，如龙王行时从身出水普雨天下；中道供养以诸佛是第一福田。'),
    ('药王菩萨：以身供养', '复次，菩萨常敬重于佛',
     '蒙佛说法得三昧陀罗尼，知恩故广供养；《法华经》药王菩萨千二百岁服香饮油、缠身而烧——以身供养是为第一。'),
    ('头面礼足 · 一面立', '答曰：人身中第一贵者头',
     '头最贵足最贱，以所贵礼所贱；下中上礼中头面礼足是上供养；坐者不重、立者恭敬——五众身心属佛故立，得道阿罗汉听坐。'),
]

# —— 章伍链：问讯之法（3 目）——
CHAIN5 = [
    ('知而故问', '答曰：诸佛法尔',
     '宝积一切智何必问讯？诸佛法尔知而故问——达贰迦瓦窟佛明知故问，为遮外道之讥；佛人中生受人法，问讯法亦应等。'),
    ('少恼少患：二种病', '答曰：有二种病',
     '外因缘病名恼、内因缘病名病；身为苦本，四大性不相宜如疽疮无不痛时——故问「少」不问「无」；兴居轻利问病差未复，气力安乐分问身心。'),
    ('佛身二种，如人问讯', '答曰：佛身二种',
     '变化身、父母生身——生身受人法故如人法问讯；贤圣不贪身何用问讯？随世界法故。'),
]

# —— 章陆链：散华供佛 · 十号偈（7 目）——
CHAIN6 = [
    ('佛以法为师：好坚树', '答曰：佛虽无上',
     '佛初得道自念「谁可尊事」，梵天白佛「无过佛者」——佛以般若为师；好坚树出地求荫，诸树皆在其荫中。供养三等：诸佛供养是中供养。'),
    ('唯佛能供养佛', '以是故，虽不求果而行等供养',
     '大爱道涅槃佛自擎香炉，是下供养；唯佛应供养佛，余人不知佛德——「智人能敬智，如蛇知蛇足」。'),
    ('七住被摩顶：诸佛劝助', '如七住菩萨',
     '七住菩萨观诸法空欲入涅槃，如梦中作筏中流梦觉；十方诸佛放光摩顶：「汝当念汝本愿」——佛初得道分一法为三乘，十方诸佛亦皆劝助。'),
    ('四种布施·施福不受报', '以华供养十方佛',
     '佛自供养佛，二俱清净是福最大；然圣人不领受——如烧金丸不可触、无疮药无用，诸佛舍身疮故不受报药。'),
    ('以小华满无量世界', '答曰：佛神通力故',
     '华少世界多云何满？八种自恣变化法——大小轻重自在无碍；亦为示未来福报、劝东方菩萨欢喜。'),
    ('华上坐菩萨', '答曰：上是佛所化华',
     '上佛化华故有坐佛，此普明所供华故有坐菩萨；所应得度者或见佛、或见菩萨。'),
    ('佛十号偈', '如说偈：',
     '多陀阿伽度、阿罗诃、三藐三佛陀……十号一偈一一释——忍铠精进弓智慧箭、正知四谛、三世诸法道树下悉知。'),
]

# —— 章捌链：变为宝 · 十方云集（9 目）——
CHAIN8 = [
    ('变宝庄严为说般若', '答曰：是佛无量神力',
     '谁神力令地为宝？余人咒术幻法能变少物，三千大千世界为宝唯佛能之；如请贵客一家庄严一家——为说般若、为十方菩萨客来故庄严。'),
    ('三种宝：人·天·菩萨', '宝有四种',
     '金银毗琉璃颇梨四种、七宝、更诸异宝；人宝天宝菩萨宝三品——菩萨宝能出法音、雨供养具、照见死此生彼因缘如明镜。'),
    ('华积世界：譬喻以小喻大', '答曰：彼世界常有净华',
     '彼界常有净华，此界变化一时，故以为喻；阿弥陀佛安乐世界不如华积世界——法藏比丘功德力薄不能得见上妙净土。'),
    ('文殊有迹，遍吉无住', '答曰：是遍吉菩萨',
     '何以不言维摩观音遍吉在彼住？遍吉毛孔常出诸佛世界、无适住处；文殊过去作龙种尊佛、七十二亿世辟支佛——是可言可说。'),
    ('不应尽来：十方各说般若', '答曰：不应尽来',
     '尽来则世界有边；十方面各千佛现皆说般若——各听各法；七现神力为令新发意者信乐，如贵人语人必信受。'),
    ('天·魔·梵三主', '答曰：诸天有天眼',
     '天世界、魔世界、梵世界何以别说？天中三大主：帝释、魔王、梵王；魔常娆佛今来听般若，余人增益信。'),
    ('沙门婆罗门·揵闼婆', '答曰：智慧人有二分',
     '出家名沙门、在家名婆罗门；揵闼婆天伎、甄陀罗属天；阿修罗恶心斗诤而不破戒，大修施福生大海边。'),
    ('罗睺罗放月', '如说：一时，罗睺罗阿修罗王',
     '罗睺罗欲啖月，佛一偈敕之即放——「世尊以偈而敕我，我不放月头七分」；诸佛难值，清净偈出罗睺即放月。'),
    ('五道六道与恶道受道', '答曰：地狱大苦心乱',
     '地狱心乱、畜生痴覆、饿鬼饥渴故不说；然鬼神中有得道者——密迹金刚、甄陀罗弹琴三千世界震动；说五道者一切有部，犊子部说六道。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN8)

# 嵌套辩诤回合（本卷唯一的大攻防：方之辩）
ROUND_GROUPS = [
    ('「方」之辩', [
        ('问曰：如佛法中，实无诸方名', '佛法无「方」，经何以说十方？',
         '问：「方」于五众十二入十八界所不摄、四法藏中亦无，因缘求亦不可得——今何以说十方诸佛菩萨来？答：随世俗法所传故说「方」。'),
        ('问曰：何以言无方', '外道立宗：六法藏有「方」',
         '他宗：我六法藏中说方、陀罗骠中摄方，日常有相故「方」是实——「日出处是东方，日没处是西方」。'),
        ('答曰：不然！须弥山', '日绕须弥：一切方皆东方',
         '答：须弥山在四域之中，日绕须弥照四天下——郁怛罗越日中是弗婆提日出，于彼人即是东方；一切方皆可为东西南北。'),
        ('问曰：我说一国中“方相”', '退一步：一国之内总有东方？',
         '答：若一国内日与东方合是有边，有边故无常，无常故不遍——「方」但有名而无实。'),
    ], '问曰：我说一国中“方相”'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：佛譬如须弥山',            # 开卷之难：佛应不动，何以答普明
    '问曰：何以言无方',              # 外道六法藏立「方」实有
    '问曰：我说一国中“方相”',        # 外道退守一国方相
    '问曰：佛无胜如，今何以故向东方诸佛散华供养',  # 佛无上何以供他佛
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('是时目连心念', '不能得其边际'),                    # 目连寻佛声
    ('如手居士', '何况法性身菩萨'),                       # 手居士三事无厌
    ('如说《诸佛要集经', '而未得自在故耳'),            # 文殊与弃诸盖菩萨
    ('如佛在时，有一盲比丘', '但欲教子孙故耳'),            # 纴针·百岁老翁
    ('如佛般涅槃后一百岁', '优波鞠闻是语，大自惭愧'),       # 优波鞠多问威仪
    ('复次，菩萨常敬重于佛', '于千二百岁，身然不灭'),       # 药王菩萨以身供养
    ('诸佛供养，是中供养', '是为下供养'),                  # 大爱道涅槃佛自擎香炉
    ('如七住菩萨', '知恩重故'),                            # 七住被摩顶·分一法为三乘
    ('如说：一时，罗睺罗阿修罗王', '罗睺即放月'),           # 罗睺罗欲啖月（四偈）
    ('如《杂阿含．天品》中说', '汝亦当得必如我'),           # 富那婆薮鬼神母
]
CUES = ()

PREF_LEADS = {}

# 手工升级为问卡的节内之问（回合首块之问自动升级，不在此列）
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

    # ---- 卷内定位（各章以【经】块起，章首取其前一块【经】标记）----
    i_title  = find(blocks, '大智度初品中十方菩萨来释论第十五之余')
    i_baoji   = find(blocks, '宝积佛报普明言')               # 章壹首段经文
    i_q1     = find(blocks, '问曰：佛譬如须弥山')            # 章壹大问（bigq）
    i_a1     = find(blocks, '答曰：佛虽入深禅定')
    i_puming  = find(blocks, '是时，普明菩萨白宝积佛言')      # 章贰首段经文
    i_gaosu   = find(blocks, '佛告普明：“欲往随意')          # 章叁首段经文
    i_fayin   = find(blocks, '尔时，普明菩萨从宝积佛受千叶金色莲花')  # 章肆首段经文
    i_wenxun  = find(blocks, '白佛言：“宝积如来致问')         # 章伍首段经文
    i_shouhua = find(blocks, '尔时，释迦牟尼佛受是千叶金色莲华已')    # 章陆首段经文
    i_nanfang = find(blocks, '南方度如恒河沙等诸佛世界')      # 章柒首段经文
    i_bianbao = find(blocks, '尔时，是三千大千世界，变成为宝')  # 章捌首段经文
    i_volend  = find(blocks, '大智度论卷第十')

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN1+CHAIN2+CHAIN3+CHAIN4+CHAIN5+CHAIN6+CHAIN8:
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

    jing_after = {i for i in range(1, len(blocks))
                  if blocks[i - 1]['orig'].strip() == '【经】'}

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
                H.append('<div class="divider d-jing"><span>经文</span></div>'); continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>'); continue
            if i in jing_after:
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if i == i_title or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第十':
                H.append('<div class="caption">—— 大智度论卷第十 终 ——</div>')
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

    # —— 壹 佛答普明 ——
    q = blocks[i_q1]
    qtxt = q['orig'].replace('问曰：', '', 1)
    qtr = q['trans'] or ''
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>佛答普明 · 三密与目连寻声</h2>
    <span class="meta">五目 · 约{chars(i_baoji, i_puming)}千字</span></div>
    <p class="lead">普明问「此何神力」，宝积佛答：是释迦牟尼神力。论主先面对一重质疑：<b>佛如须弥山不动，何以开口答话？</b>——大慈悲风来则散身入五道，实不动而身边出声、应物如响；再以《密迹金刚经》三密与目连寻声不得边际的故事，显佛语密无边。</p>''')
    emit_range(0, i_q1 - 1)
    H.append(f'''<div class="bigq"><span class="bq-tag">问难</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(qtr)}</p></div>''')
    emit_range(i_a1, i_puming - 2)
    H.append('</section>')

    # —— 贰 普明来意 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>普明来意 · 三事无厌与二种三昧</h2>
    <span class="meta">三目 · 约{chars(i_puming - 1, i_gaosu)}千字</span></div>
    <p class="lead">普明欲来见释尊、见此间补处菩萨。诸佛平等，何以来见？——菩萨于<b>见佛、听法、见僧</b>三事无厌足；「于诸三昧得自在」则分<b>佛三昧</b>与<b>菩萨三昧</b>：《诸佛要集经》里文殊震动大千不能觉一入定女人，弃诸盖菩萨一弹指便觉。</p>''')
    emit_range(i_puming - 1, i_gaosu - 2)
    H.append('</section>')

    # —— 叁 千叶金莲 · 一心敬慎 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>千叶金莲 · 一心敬慎</h2>
    <span class="meta">七目 · 约{chars(i_gaosu - 1, i_fayin)}千字</span></div>
    <p class="lead">宝积佛授千叶金莲，嘱「欲往随意」「一心敬慎」。「欲往随意」有<b>六义</b>，「以华为信」有三义；佛功德已满仍自纴针——「我是爱福德人」；莲华三品人天菩萨，娑婆唯有化华千叶。优波鞠多被百二十岁比丘尼以一钵麻油试出惭愧——<b>一心敬慎，善人相也</b>。</p>''')
    emit_range(i_gaosu - 1, i_fayin - 2)
    H.append('</section>')

    # —— 肆 四众俱来 · 中道供养 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>四众俱来 · 中道供养</h2>
    <span class="meta">五目 · 约{chars(i_fayin - 1, i_wenxun)}千字</span></div>
    <p class="lead">普明率出家在家菩萨、童男童女俱来——<b>四种力</b>俱足；童子何以能来？在功德不在大小。中道供养东方诸佛用「菩萨供养法」，如龙王行时从身出水普雨天下；药王菩萨以身供养为第一；到已<b>头面礼足、一面而立</b>。</p>''')
    emit_range(i_fayin - 1, i_wenxun - 2)
    H.append('</section>')

    # —— 伍 问讯之法 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>问讯之法</h2>
    <span class="meta">三目 · 约{chars(i_wenxun - 1, i_shouhua)}千字</span></div>
    <p class="lead">「宝积如来致问世尊：少恼少患不？」一切智何必问？<b>诸佛法尔知而故问</b>。一串问讯语拆到底：外恼内病、身为苦本——故问「少」不问「无」；佛身二种，生身受人法，故如人法问讯。</p>''')
    emit_range(i_wenxun - 1, i_shouhua - 2)
    H.append('</section>')

    # —— 陆 散华供佛 · 十号偈 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>散华供佛 · 佛赞十号</h2>
    <span class="meta">七目 · 约{chars(i_shouhua - 1, i_nanfang)}千字</span></div>
    <p class="lead">释尊受莲华，转向东方诸佛散华供养——佛无胜者，何以供养？<b>佛以法为师</b>（好坚树喻）；诸佛供养是中供养，<b>唯佛能供养佛</b>；七住菩萨欲入涅槃，十方诸佛摩顶劝回。末以一偈遍释佛之十号，紫色偈段可当韵文慢读。</p>''')
    emit_range(i_shouhua - 1, i_nanfang - 2)
    H.append('</section>')

    # —— 柒 「方」之辩 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>「方」之辩 · 四回合</h2>
    <span class="meta">四回合 · 约{chars(i_nanfang - 1, i_bianbao)}千字</span></div>
    <p class="lead">经文列举南西北方上下诸佛菩萨，论主却先自设一问：佛法中实无「方」名，何以说十方？外道举<b>六法藏、陀罗骠、日出定方</b>来攻——须弥山在四域之中，日绕须弥：一切方皆可为东方。<b>「方」但有名而无实。</b></p>''')
    emit_range(i_nanfang - 1, i_bianbao - 2)
    H.append('</section>')

    # —— 捌 变现为宝 · 十方云集 ——
    H.append(f'''<section class="chapter" id="sec-8">
    <div class="ch-head"><span class="num">捌</span><h2>变为宝 · 十方云集</h2>
    <span class="meta">九目 · 约{chars(i_bianbao - 1, i_volend)}千字</span></div>
    <p class="lead">三千大千世界变为宝地——唯佛神力能之；宝分人、天、菩萨三品；华积世界喻以小喻大。十方云集有「尽来之难」：十方各各千佛现说般若，<b>不应尽来</b>。天、魔、梵三主别说，乃至罗睺罗欲啖月、佛一偈敕令放月；五道六道之辨收卷。</p>''')
    emit_range(i_bianbao - 1, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 佛答普明', CHAIN1), ('sec-2', '贰 普明来意', CHAIN2),
                             ('sec-3', '叁 千叶金莲·一心敬慎', CHAIN3), ('sec-4', '肆 四众俱来·中道供养', CHAIN4),
                             ('sec-5', '伍 问讯之法', CHAIN5), ('sec-6', '陆 散华供佛·十号偈', CHAIN6),
                             ('sec-7', '柒 「方」之辩（四回合）', []), ('sec-8', '捌 变为宝·十方云集', CHAIN8)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷十已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 10  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十</b>（十方菩萨来 · 余义）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷九末普明菩萨从东方多宝世界出发；本卷「十方菩萨来释论之余」记其全程：<b>授千叶金莲 → 四众俱来 → 中道供养 → 到已问讯 → 散华供佛 → 世界变宝 → 十方云集</b>。全卷十五组「经文／论释」分隔条，节奏是经一句、论一节——释论文体的呼吸最直观的一卷。</p>
  </div>
  <div class="icard">
    <h3>本卷特色与读法</h3>
    <p>处处是「表面矛盾」：佛如须弥山不动何以答问？诸佛平等何以言「是彼神力」？娑婆世界最劣，佛何以诫「一心敬慎」？——答案常落在<b>二种身、方便、随世俗法</b>几个关键词上。本卷唯一的大攻防是柒章<b>「方」之辩</b>：外道以六法藏立方实有，论主以日绕须弥破之。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷故事多：目连寻声、纴针、优波鞠多问威仪、药王自烧、罗睺罗放月——苔色「缘」段可当叙事读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰（20 分钟：三密、目连寻声、二种三昧）→ ② 叁（20 分钟：纴针与优波鞠多两则故事精读）→ ③ 肆伍陆快读（20 分钟：药王、问讯、十号偈选读）→ ④ 柒「方」之辩精读（10 分钟）→ ⑤ 捌 罗睺罗放月收卷。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">佛不动而应</div><div class="sub">大慈悲风 · 应物如响</div><div class="tap">点击展开</div></div>
    <div class="back">佛如须弥山，小风不能动，随蓝风至则大动散——大慈悲风来，怜愍心动，散身无数入五道教化。又实不动常入禅定，先世福德故身边出声应物如响，如摩尼珠随欲而与——身密语密意密，诸天人不解不知。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">娑婆利智</div><div class="sub">利刀着好饮食则生垢</div><div class="tap">点击展开</div></div>
    <div class="back">乐处生人多不勇猛少智慧，如郁怛罗越人以大乐故无出家受戒；娑婆乐因缘少、有三恶道老病死，易得厌心故智慧根利——如利刀着好饮食中生垢，以石磨之垢除刀利。宝积故诫普明「一心敬慎，娑婆菩萨难及难胜」。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">方但有名无实</div><div class="sub">日绕须弥 · 一切方皆东方</div><div class="tap">点击展开</div></div>
    <div class="back">「日出处是东方」不成立：须弥山在四域之中，日绕须弥照四天下——郁怛罗越日中是弗婆提日出，于彼人即是东方；一切方皆可为东西南北。若一国中日与东方合是有边，有边故无常，无常故不遍——「方」但有名而无实。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="大慈悲风来故怜愍心动，散身无数入五道；又佛实不动常入禅定，身边出声应物如响——如不应问灯何以除闇，不应问佛何以答。"><b>问一</b>佛如须弥山不动，何以答普明、何以说法？</div>
  <div class="qz" data-a="佛深知功德恩、果报、功德力，令佛于一切众生中得第一；虽无所须，为教化弟子故示现供养——如百岁老翁而舞，「我不须舞，但欲教子孙故耳」。"><b>问二</b>佛功德已满，何以仍言「我是爱福德人」为盲比丘纴针？</div>
  <div class="qz" data-a="四种布施中二俱清净福最大；但圣人知有为法无常空故舍福入涅槃——如烧金丸不可触、无疮则药无用，诸佛舍身疮故不受果报之药。"><b>问三</b>佛供养十方佛「是福最大」，何以又说圣人不领受果报？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十一</b>　「皆供养恭敬尊重赞叹」之后，经文转向佛弟子中的第一智慧——舍利弗。「舍利弗因缘释论」将讲他八岁登论座、七日七夜通达佛法、与目犍连寻友归佛的因缘；般若会上，智慧第一者何以为问主？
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
<div class="credits">生成自 split/10.md 双语对勘版与 split/10.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d10-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d10-trans')}catch(e){}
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
<title>大智度论 · 卷十 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十：纸面排印风 ============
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
/* 经→论分隔条与经文声部（卷十：经论交替型） */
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
  <h1>大智度论<span class="vol">卷第十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">佛答普明·三密 — 千叶金莲·一心敬慎 — 四众俱来·问讯 — 散华供佛·十号 — 「方」之辩 — 十方云集</div>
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
