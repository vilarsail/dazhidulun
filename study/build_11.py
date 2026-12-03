#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十一 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_11.py

数据：
    split/11.md        原文＋白话逐段对照
    split/11.notes.md  ① 术语　释义……（41 条）
输出：
    study/11.html      单文件自包含教学页（一卷一页）

卷十一结构（通读 split/11.md 后手工标注）：
    章壹  舍利弗因缘释论第十六——佛何以告舍利弗；八岁登论座、与目连结誓、
          闻因缘偈得道归佛、名字因缘（舍利·忧波提舍·长爪梵志）、须菩提无诤空三昧
    章贰  释「欲以一切种知一切法」——智慧门为种、识智所缘、诸门摄法、
          「一人何能尽知」之难（钻火喻）
    章叁  舍利弗问法——问而后说佛法应尔；《阿婆檀那经》鸽影与习气、八万大劫智限
    章肆  檀波罗蜜义第十七——般若体相之辩七回合（无漏慧根→相似无漏→有漏→
          不可得相→何者为实→不住法住→不取何以具足六度）
    章伍  赞檀波罗蜜义第十八——檀之种种利益、失火之喻
    章陆  檀相义第十九——檀名三事和合、净不净施、三十二相因缘、画师千那、
          世间出世间檀、韦罗摩大施本生、内布施
    章柒  檀波罗蜜法施义第二十——法施诸说、阿育王口香比丘十果偈、
          财法二施之胜、四种舍

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅 voice_of 中把「故事区间内的
多行偈颂」仍按偈声部渲染（韦罗摩七偈、法施十果偈不入「缘」声部）。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '11'
SRC   = os.path.join(BASE, 'split', '11.md')
NOTES = os.path.join(BASE, 'split', '11.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '11.html')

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

# ---------------- 2. 语义标注层 ◆ 卷十一（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：舍利弗因缘（7 目）——
CHAIN1 = [
    ('智慧第一：佛偈为证', '答曰：舍利弗于一切弟子中',
     '般若是菩萨法，佛何以告声闻舍利弗？——偈云「一切众生智，唯除佛世尊；欲比舍利弗，智慧及多闻，十六分中犹不及一」。'),
    ('八岁登论座', '复次，舍利弗智慧多闻',
     '八岁诵十八部经通解义理；摩伽陀龙王大会敷四高座，升论床结跏趺坐，辞理超绝、愚智大小一切皆伏，王封一聚落给之。'),
    ('与目连结友·从删阇耶', '是时，告占师子',
     '才明相重、行住俱游；师删阇耶自言「不知为有道果无」——二人笔受师语验之不虚，誓「若先得甘露，要毕同味」。'),
    ('闻因缘偈，俱时得道', '是时，佛度迦叶兄弟千人',
     '阿说示偈「诸法因缘生，是法说因缘，是法因缘尽，大师如是说」——舍利弗闻偈即得初道，为目连重说亦得初道；佛遥记「智慧第一、神足第一」，善来比丘须发自落。'),
    ('半月后得阿罗汉', '过半月后，佛为长爪梵志',
     '当作逐佛转法轮师，应在学地现前自入诸法、种种具知——故半月后于佛为长爪梵志说法时证阿罗汉。'),
    ('舍利弗与须菩提：智与无诤', '答曰：舍利弗佛弟子中智慧第一',
     '初少为舍利弗说、后多为须菩提说——舍利弗智慧第一；须菩提无诤三昧第一、常行空三昧：华色比丘尼化转轮王先礼佛，佛言「须菩提观诸法空，是为见佛法身，最初礼我」。'),
    ('名字因缘：舍利·长爪', '答曰：是父母所作名字',
     '母眼似舍利鸟故名舍利；父摩陀罗论败于提舍、以女妻之；舅拘郗罗不剪指爪读十八种经号长爪梵志；本字忧波提舍，众人贵其母聪明第一，共名舍利弗——亦世世本愿作智慧第一弟子。'),
]

# —— 章贰链：一切种 · 一切法（3 目）——
CHAIN2 = [
    ('一切种：智慧门为种', '答曰：智慧门名为“种”',
     '一智慧门乃至恒河沙阿僧祇门观诸法；凡夫三观、佛弟子八种观入四圣谛十六行、出入息十六行、六念与世智出世智——以一切门观一切法。'),
    ('一切法：识智所缘·诸门摄法', '“一切法”者，识所缘法',
     '识所缘、智所缘；二法（色无色等）、三法（善不善无记、五众十二入十八界）、四法五法六法乃至无量门——尽摄一切法。'),
    ('一人何能尽知一切法', '答曰：愚痴闇蔽甚大苦',
     '难者谓如量大地、数海水渧；答：愚痴是苦智慧是乐，菩萨普为众生求大智慧——如医欲治一切病须一切种药；钻木得火、析薪不得：以理求之则无不得。'),
]

# —— 章叁链：问而后说 · 鸽影（2 目）——
CHAIN3 = [
    ('问而后说，佛法应尔', '答曰：问而后说',
     '现神变已应便说，何以令舍利弗问而后说？——佛法应尔；舍利弗知般若甚深难解，自以智力思惟不能自了，故问。'),
    ('鸽影与习气：八万大劫', '如说《阿婆檀那经》中',
     '佛影覆鸽怖畏即除，舍利弗影到便战怖——三毒虽断、习气未尽；入宿命、愿智二种三昧观鸽本末，过八万大劫不能复见；舍利弗自誓「宁入阿鼻地狱，为佛智慧故」。'),
]

# —— 章伍链：赞檀波罗蜜义（2 目）——
CHAIN5 = [
    ('檀之种种利益', '答曰：檀有种种利益',
     '檀为宝藏常随逐人、破苦能与乐、善御开示天道、大将能伏悭敌、涅槃初缘、得道津梁……一长串排比连发，读其铺陈之势即可。'),
    ('失火之喻：火中出物', '复次，譬如失火之家',
     '黠慧之人火未至急出财物，舍虽烧尽财物悉在；愚惑之人但知惜屋，翕响之间荡然夷灭——悭惜之人亦复如是，形与土木同流、财与委物俱弃。'),
]

# —— 章陆链：檀相义（7 目）——
CHAIN6 = [
    ('云何名檀：三事和合', '答曰：檀名布施',
     '心相应善思是名为檀；有信、有福田、有财物，三事和合心生舍法、能破悭贪——如慈法观众生乐而心生慈。'),
    ('净施与不净施', '复次，施有二种',
     '求财、愧人、畏惧、争胜、妒瞋、名誉……十六种不净施；为道故施、净心生、不求报，是净施——如华璎珞初成未坏，香洁鲜明。'),
    ('三十二相与布施', '复次，有人言：布施是得三十二相',
     '施时心坚固得足下安立相、美味饮食施得手足柔软相、病者施药得最上味相、实语施得广长舌相——三十二相一一配布施之业。'),
    ('画师千那：尽施三十两金', '譬如大月氏弗迦罗城中',
     '十二年客作三十两金尽付僧斋；妇缚送官，官赞「谷子未种，牙已得生，大果方在后身」——难得之物尽用布施，其福最多。'),
    ('世间檀与出世间檀', '复次，有世间檀',
     '凡夫施、圣人有漏心施是世间檀；无爱见二种结使、实知法相心不颠倒是出世间檀——声闻檀自求脱老病死，诸佛菩萨檀为众生、为实相、欲具足满。'),
    ('韦罗摩大施：瓶水不下', '是中应说菩萨本生经',
     '十二年大施八万四千象马车床；净居天闭金瓶水——受施者邪见无福田；菩萨誓「假令热铁轮在我头上转，一心求佛道终不怀悔恨」；右手执瓶灌左手自受大施，六返震动。'),
    ('内布施：破肉为灯炷', '云何名内布施',
     '世无佛法国王四出求法，割肉为灯炷、一身遍烧乃与一偈；又作鸽于雪山投火施饥人——头目髓脑给施众生，是名内布施。'),
]

# —— 章柒链：法施义第二十（3 目）——
CHAIN7 = [
    ('云何名法施', '答曰：有人言：常以好语',
     '好语利益、三藏四藏、声闻摩诃衍——诸说并陈；提婆达邪见、呵多妄语虽教人反堕恶道，非法施：须净心善思，不为名闻利养恭敬。'),
    ('阿育王与口香比丘：法施十果', '如说：阿输伽王一日作八万佛图',
     '三藏比丘口出异香——迦叶佛世作说法比丘，世世不绝；法施之果十种：名闻、端正、恭敬、威光、辩才、大智、结尽涅槃……「此名为华，未是果也」。'),
    ('二施之中，法施为胜', '答曰：如佛所言',
     '财施果报在欲界、法施或出三界；财施有尽、法施无尽——如以薪益火其明转多；法施出心不待他；从法施能出生财施及三乘诸佛。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)

# 嵌套辩诤回合：章肆「般若体相之辩」——全书第一次诸家异说并列
ROUND_GROUPS = [
    ('般若体相之辩', [
        ('问曰：“般若波罗蜜”是何等法', '般若究竟是何等法？',
         '一说：无漏慧根是般若相——一切慧中第一是名般若波罗蜜。'),
        ('问曰：若菩萨未断结', '未断结，何能行无漏慧？',
         '答：行「相似无漏」般若——如声闻先修暖、顶、忍、世第一法，后易生苦法智忍。'),
        ('复有人言：菩萨有二种', '断结清净，何以复行般若？',
         '答：十地未满、未庄严佛土、未教化众生；又于菩萨功德果报五欲未能舍离——净爱天女试阿泥卢豆、甄陀罗琴声令大迦叶不能自安为证。'),
        ('复有人言：般若波罗蜜是有漏慧', '又说有漏；又说不可得',
         '诸说并陈：有漏慧、初发意至道树下（成佛转名萨婆若）、有漏无漏总、无漏无为，乃至不可得相——出有无四句，如火焰不可触。'),
        ('问曰：上种种人说般若波罗蜜', '诸说何者为实？',
         '答：末后答者为实——不可破不可坏、寂灭无戏论；如转轮圣王降伏诸敌而不自高，般若能破一切言说戏论亦不有所破。'),
        ('复次，从此已后，品品中种种义门', '不住法住，具足六度',
         '观一切法非常非无常、非空非实……于般若相亦不取，是名不住法住；若取般若相，是住法住。'),
        ('问曰：若不取般若波罗蜜相', '不取不著，何以具足六度？',
         '答：怜愍众生先立誓愿，以精进波罗蜜力，虽知诸法不生不灭、如涅槃相，复行诸功德——是名不住法住般若波罗蜜中。'),
    ], '问曰：若不取般若波罗蜜相'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：诸法甚深微妙不可思议',   # 一人何能尽知一切法之难
    '问曰：如提婆达',               # 提婆达教人反堕地狱之难
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('复次，舍利弗智慧多闻', '十六大国，六大城中无不庆悦'),   # 八岁登论座
    ('是时，告占师子', '若先得甘露，要毕同味'),               # 删阇耶·金地验梦
    ('是时，佛度迦叶兄弟千人', '受成就戒'),                    # 闻因缘偈归佛
    ('复次，是须菩提好行空三昧', '以是故佛命令说般若波罗蜜'),   # 忉利天不见佛·华色比丘尼
    ('于阎浮提中第一安乐', '皆共名之为舍利弗'),                 # 提舍鍱腹·摩陀罗论败·名字
    ('如说《阿婆檀那经》中', '不以为难'),                       # 鸽影与习气
    ('譬如长老阿泥卢豆', '何况菩萨无量功德果报五欲'),           # 净爱天女试阿那律
    ('又如甄陀罗王与八万四千', '如吹烂草'),                     # 甄陀罗弹琴·迦叶不安
    ('譬如大月氏弗迦罗城中', '大果方在后身'),                   # 画师千那
    ('是中应说菩萨本生经', '是为外布施'),                       # 韦罗摩大施本生（七偈）
    ('云何名内布施', '是名檀相'),                               # 破肉灯炷·鸽投火
    ('如说：阿输伽王一日作八万佛图', '名为法施'),               # 阿育王口香比丘（十果偈）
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
    i_title   = find(blocks, '大智度论释初品中舍利弗')        # 释论第十六标题（①前截断）
    i_q1      = find(blocks, '问曰：般若波罗蜜')              # 章壹大问（bigq）
    i_a1      = find(blocks, '答曰：舍利弗于一切弟子中')
    i_jing2   = find(blocks, '“菩萨摩诃萨欲以一切种')         # 章贰首段经文（lemma）
    i_jing3   = find(blocks, '舍利弗白佛言：“世尊')           # 章叁首段经文（lemma）
    i_title17 = find(blocks, '大智度论释初品中檀波罗蜜')  # ㉗截断：檀波罗蜜㉗义第十七
    i_title18 = find(blocks, '大智度论释初品中赞檀波罗蜜义第十八')
    i_title19 = find(blocks, '大智度论释初品中檀相义第十九')
    i_title20 = find(blocks, '大智度论释初品中檀波罗蜜法施义第二十')
    i_volend  = find(blocks, '大智度论卷第十一')

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN1+CHAIN2+CHAIN3+CHAIN5+CHAIN6+CHAIN7:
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
            if i in (i_title, i_title17, i_title18, i_title19, i_title20) \
               or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第十一':
                H.append('<div class="caption">—— 大智度论卷第十一 终 ——</div>')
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

    # —— 壹 舍利弗因缘 ——
    q = blocks[i_q1]
    qtxt = q['orig'].replace('问曰：', '', 1)
    qtr = q['trans'] or ''
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>舍利弗因缘 · 弟子本传</h2>
    <span class="meta">七目 · 约{chars(0, i_jing2 - 1)}千字</span></div>
    <p class="lead">经文正文只有「佛告舍利弗」五字。般若是菩萨法，何以告一位声闻？——答曰智慧第一，佛偈为证。接着是全书最完整的一篇弟子本传：<b>八岁登论座</b>、与目连结「先得甘露要毕同味」之誓、闻<b>诸法因缘生</b>一偈而得道归佛、半月后证阿罗汉；末了是「舍利弗」名字背后的母亲、舅舅与长爪梵志，以及须菩提「无诤三昧·空三昧」的对照。</p>''')
    emit_range(0, i_q1 - 1)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(qtr)}</p></div>''')
    emit_range(i_a1, i_jing2 - 2)
    H.append('</section>')

    # —— 贰 一切种 · 一切法 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>释「欲以一切种知一切法」</h2>
    <span class="meta">三目 · 约{chars(i_jing2 - 1, i_jing3 - 1)}千字</span></div>
    <p class="lead">经文一句「欲以一切种知一切法，当习行般若波罗蜜」。什么是<b>「一切种」</b>？——智慧门为种，凡夫三观、十六行、出入息十六行、六念皆摄其中；什么是<b>「一切法」</b>？——识智所缘，以二、三、四、五、六法乃至无量门摄尽。末答「一人何能尽知」之难：<b>如函大盖亦大</b>，钻木得火、析薪不得。</p>''')
    emit_range(i_jing2 - 1, i_jing3 - 2)
    H.append('</section>')

    # —— 叁 问而后说 · 鸽影 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>舍利弗问法 · 鸽影与习气</h2>
    <span class="meta">二目 · 约{chars(i_jing3 - 1, i_title17)}千字</span></div>
    <p class="lead">舍利弗问：云何习行？佛却先等他发问——<b>问而后说，佛法应尔</b>。《阿婆檀那经》鸽影之喻是本卷最著名的故事：佛影覆鸽、怖畏即除，舍利弗影到、鸽便战怖——<b>三毒已断、习气未尽</b>；宿命、愿智两种三昧只见八万大劫，过此不能复知。</p>''')
    emit_range(i_jing3 - 1, i_title17 - 1)
    H.append('</section>')

    # —— 肆 般若体相之辩 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>释檀波罗蜜义 · 般若体相之辩</h2>
    <span class="meta">七回合 · 约{chars(i_title17, i_title18)}千字</span></div>
    <p class="lead">经文「<b>以不住法住般若波罗蜜中，以无所舍法具足檀波罗蜜</b>」。般若究竟是何等法？——无漏慧根、相似无漏、有漏、有漏无漏总、不可得相，诸说并陈七回合；末后「<b>不可破不可坏</b>」者为实。「不住法住」者：于般若相亦不取——不取而以誓愿精进具足六度，是全书六度的总开关。</p>''')
    emit_range(i_title17, i_title18 - 1)
    H.append('</section>')

    # —— 伍 赞檀波罗蜜义 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>赞檀波罗蜜义 · 失火之喻</h2>
    <span class="meta">二目 · 约{chars(i_title18, i_title19)}千字</span></div>
    <p class="lead">「檀有何等利益？」——宝藏、破苦、善御、大将、涅槃初缘、得道津梁……一长串排比连发。压轴是全书有名的<b>失火之喻</b>：火中出物者更修室宅，但知惜屋者荡然夷灭——悭惜之人的镜子。</p>''')
    emit_range(i_title18, i_title19 - 1)
    H.append('</section>')

    # —— 陆 檀相义 · 韦罗摩大施 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>檀相义 · 从净施到韦罗摩大施</h2>
    <span class="meta">七目 · 约{chars(i_title19, i_title20)}千字</span></div>
    <p class="lead">檀是<b>心相应善思</b>，信、田、财三事和合；净施不净施十六对举；布施为<b>三十二相</b>之因缘一一配业；画师千那尽施三十两金。压轴是韦罗摩菩萨十二年的大布施——净居天<b>闭瓶水不下</b>：受施者邪见无福田；「假令热铁轮在我头上转，一心求佛道终不怀悔恨」。末以破肉灯炷、鸽投火收<b>内布施</b>。</p>''')
    emit_range(i_title19, i_title20 - 1)
    H.append('</section>')

    # —— 柒 法施义第二十 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>法施义第二十 · 法施为胜</h2>
    <span class="meta">三目 · 约{chars(i_title20, i_volend)}千字</span></div>
    <p class="lead">什么是法施？——<b>净心善思，不为名闻利养</b>；提婆达多教人反堕地狱为反证。阿育王座下口出异香的比丘：迦叶佛世作说法比丘，<b>法施十果</b>偈世世不绝。末辨财法二施：「二施之中，<b>法施为胜</b>」——如以薪益火，其明转多。</p>''')
    emit_range(i_title20, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 舍利弗因缘', CHAIN1), ('sec-2', '贰 一切种·一切法', CHAIN2),
                             ('sec-3', '叁 问而后说·鸽影', CHAIN3), ('sec-4', '肆 般若体相之辩（七回合）', []),
                             ('sec-5', '伍 赞檀·失火之喻', CHAIN5), ('sec-6', '陆 檀相·韦罗摩大施', CHAIN6),
                             ('sec-7', '柒 法施·法施为胜', CHAIN7)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷十一已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十一）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 11  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十一</b>（舍利弗因缘 · 檀波罗蜜四品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷十末十方菩萨云集，本卷起正式说法：<b>「佛告舍利弗」</b>——先问一句「何以告舍利弗」，再叙智慧第一者的本传；之后经文一句「欲以一切种知一切法，当习行般若波罗蜜」收束般若名义，即转入<b>六度第一度「檀波罗蜜」四品连释</b>（十七义、十八赞、十九相、二十法施）。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：本传与诸说并陈</h3>
    <p>壹章是全书少有的<b>弟子本传</b>（八岁登座、因缘偈、长爪梵志之甥）；肆章「般若体相之辩」是全书第一次<b>诸家异说并列</b>——无漏慧根、相似无漏、有漏、不可得相七回合，以「不可破不可坏」收束；「<b>不住法住</b>」由此成为六度的总开关。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷故事与偈颂都多：鸽影、韦罗摩大施七偈、法施十果偈——紫色「偈」段可当韵文慢读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹 本传精读（25 分钟）→ ② 贰叁快读（10 分钟，<b>鸽影</b>精读）→ ③ 肆 般若体相之辩精读（20 分钟）→ ④ 伍陆选读失火喻与韦罗摩大施（20 分钟）→ ⑤ 柒 法施十果偈（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">不住法住</div><div class="sub">于般若相亦不取</div><div class="tap">点击展开</div></div>
    <div class="back">观一切法非常非无常、非苦非乐、非空非实、非我非无我，于般若波罗蜜相亦不取，是名不住法住；若取般若相，是住法住。虽知诸法不生不灭、如涅槃相，以精进波罗蜜力、为誓愿故复行诸功德——不取而能具足六度。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三毒已断，习气未尽</div><div class="sub">鸽影 · 八万大劫</div><div class="tap">点击展开</div></div>
    <div class="back">佛影覆鸽怖畏即除，舍利弗影到便战怖——三毒虽断、习气未尽；入宿命、愿智三昧观鸽本末，过八万大劫不能复知。舍利弗自誓：「为佛智慧故，宁入阿鼻地狱受无量劫苦，不以为难。」</div></div>
  <div class="fn-card"><div class="front"><div class="cn">二施之中，法施为胜</div><div class="sub">如以薪益火，其明转多</div><div class="tap">点击展开</div></div>
    <div class="back">财施果报在欲界，法施或出三界；财施有尽，法施无尽；法施出心不待他。法施须净心善思、不为名闻利养——提婆达多教人反堕地狱为反证；从法施中能出生财施及声闻、辟支佛、菩萨与佛。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="舍利弗于一切弟子中智慧最第一——「一切众生智，唯除佛世尊；欲比舍利弗，智慧及多闻，于十六分中犹尚不及一」；且众生信敬阿罗汉诸漏已尽，命之说者众得净信。"><b>问一</b>般若是菩萨法，佛何以告声闻舍利弗？</div>
  <div class="qz" data-a="于般若波罗蜜相亦不取，是名不住法住；取相即是住法住。不取不著，仍以怜愍众生先立誓愿、精进波罗蜜力，复行诸功德，故能具足六波罗蜜。"><b>问二</b>何谓「不住法住般若波罗蜜中」？不取不著，何以反而能具足六度？</div>
  <div class="qz" data-a="净居天以神力闭金瓶水不下——受施婆罗门皆邪见不净，无有福田；非施主不办。菩萨右手执瓶灌左手、自立愿一人应受如是大施，水踊虚空从上来下。"><b>问三</b>韦罗摩菩萨大施时「瓶水不下」是什么缘故？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十二</b>　「云何名檀波罗蜜满？」——渡布施河得到彼岸：舍利弗六十劫行施、乞眼者得眼嫌臭唾弃，遂于菩萨道退（不到彼岸）；《毒蛇喻经》四蛇空聚、缚筏渡河，喻出三界患难、到安乐彼岸。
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
<div class="credits">生成自 split/11.md 双语对勘版与 split/11.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十一（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d11-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d11-trans')}catch(e){}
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
<title>大智度论 · 卷十一 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十一：纸面排印风 ============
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
/* 经→论分隔条与经文声部（卷十一：经论交替型） */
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
  <h1>大智度论<span class="vol">卷第十一</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">舍利弗因缘 — 一切种一切法 — 鸽影习气 — 般若体相之辩 — 檀波罗蜜四品 — 法施为胜</div>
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
