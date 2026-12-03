#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷九 教学页生成脚本

用法（在项目根目录运行）：
    python3 study/build_9.py

数据：
    split/9.md        原文＋白话逐段对照
    split/9.notes.md  ① 术语　释义……（40 条）
输出：
    study/9.html      单文件自包含教学页（一卷一页）

卷九结构（通读 split/9.md 后手工标注）：
    章壹  放光释论之余（上）——佛德特尊 → 九罪报之辩（二种身·方便受罪·维摩诘故事）
    章贰  放光释论之余（下）——常身示现六种神力 → 诸天释名与须弥山宇宙 →
          散华·化台·金色·各各见佛·口光互见（后半为全书典型的「经一句→问一答」短对）
    章叁  十方诸菩萨来释论第十五——多宝世界宝积佛 → 十方佛之辩（十回合，
          本卷义理主战场）→ 普明菩萨问缘收卷

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅 voice_of 中把「故事区间内的
多行偈颂」仍按偈声部渲染（莲华偈、鬼神王赞偈不入「缘」声部），属语义微调。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '9'
SRC   = os.path.join(BASE, 'split', '9.md')
NOTES = os.path.join(BASE, 'split', '9.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '9.html')

# ---------------- 1. 解析正文块（与模板一致） ----------------
PUNCT_TURN = '。？！；：”'

def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段"""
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

# ---------------- 2. 语义标注层 ◆ 卷九（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：佛德特尊 → 九罪报方便（6 目）——
CHAIN1 = [
    ('众星与日光：因缘大故果报大', '答曰：此诸贤圣虽有',
     '转轮圣王、诸天圣人亦有威德，但有量有限——如众星遇日光即没；佛从无量阿僧祇劫集大功德，因缘大故果报亦大。'),
    ('佛有二种身', '复次，佛有二种身',
     '法性身满十方虚空、常度众生无须臾息；受诸罪报者是父母生身，次第说法如人法——二身不杂，受罪无咎。'),
    ('示现受罪的「方便」', '复次，佛即得道时',
     '得道时一切不善尽断，实无罪可受；怜愍未来世薄福弟子，方便示现受罪。'),
    ('对白衣的话术', '诸白衣言：“汝衣食',
     '弟子答白衣的现成话术：「大师尚且空钵而还，何况我等薄福下人」——瞋心息、供养至，故知非实受罪。'),
    ('《维摩经》证：佛疾是方便', '如《毗摩罗诘',
     '维摩诘喝止阿难乞乳：「佛为何疾」——佛实无病；这段对话正为后世病比丘预备应对白衣的方便轨范。'),
    ('结：诸罪因缘皆亦如是', '以是故知佛为方便',
     '收束章壹：佛非实病、非实受罪——故经言佛「其德特尊，光明色像，威德巍巍」。'),
]

# —— 章贰链：常身示现 → 天华供养（13 目）——
CHAIN2 = [
    ('六种神力', '答曰：佛欲说摩诃般若',
     '欲说般若故入三昧王三昧：足下相轮光明、毛孔微笑、常光面各一丈、舌相遍覆大千、师子游戏六反震动、现最胜身——说经前六神力。'),
    ('疑者见常身得信解', '以此神力感动众生',
     '有信者见神力毕竟至菩提；疑者示常身便得信解——「此真是佛身」。'),
    ('净居天 · 梵世天', '答曰：第四禅有八种',
     '净居是第四禅五种阿那含住处（过此更有十住菩萨住处号大自在天王）；梵世三天——梵众、梵辅、大梵，随禅定上下而分。'),
    ('离欲同，何有贵贱', '答曰：初禅三种',
     '初禅下中上品各生梵众、梵辅、大梵；妙眼师「不应与弟子同处，当修上慈」故生大梵——清净心亦有高下。'),
    ('四禅但说初后', '答曰：初门离欲难故',
     '初门离欲难、最后微妙难得，中间易入故不说；又二禅大喜、三禅大乐，喜乐放逸故不说。'),
    ('欲界诸天释名', '答曰：此天夺他所化',
     '他化自在夺他所化而自娱乐；化自乐自化五尘；兜率知足、夜摩善分；三十三天在须弥山顶，四天王居由揵陀罗山四头之城。'),
    ('天人供具：天华璎珞', '如是诸天见佛身清净',
     '水陆诸华、璎珞、泽香、末香诣佛供养；天华芬熏香气逆风；天莲华无黄色——黄属火，火非水华所宜。'),
    ('人非人云何得天华', '答曰：佛以神足放大光明',
     '佛神足雨华满大千，人非人取之以供；又天竺国法好物皆名天物——「人非人持天华」无咎。'),
    ('散华三问', '问曰：何以以华散佛身上',
     '恭敬供养、遥见佛心大欢喜、佛是三界第一福田——散华三义。'),
    ('华台：因少果多', '问曰：何以化作此台在虚空中',
     '散华少而化大台——示因少果多；台住虚空不堕落——示佛福田得报不失，乃至成佛其福不灭。'),
    ('供养变现：令人心信清净', '问曰：若佛自有神力',
     '佛自有神力，何须借散华变台？令人见自供养变现而心大欢喜，因欢喜故得大福德。'),
    ('金色世界：佛为一切世界主', '有人言：“转轮圣王四世界主',
     '有人言佛唯三千大千世界主——是语非实；佛所变化乃至十方恒河沙等诸佛世界。'),
    ('各各见佛在前说法', '答曰：佛有二种神力',
     '一者一处坐而远处皆见闻；二者一处说法而一一众生各各见佛在前——如日出影现众水；众生根机不同，所见亦异。'),
]

# —— 章叁链：辩外单元（辩内回合见 ROUND_GROUPS）——
CHAIN3 = [
    ('多宝世界 · 宝积佛释名', '答曰：二种皆有',
     '财宝、法宝二种皆多，故名多宝；宝积佛以无漏根力觉道等法宝集故得名——如弥勒名慈氏、燃灯生时身边如灯。'),
    ('释「普明」名', '“菩萨”义，如〈赞菩萨品〉',
     '普明者，其明常照一切世界故。'),
    ('大菩萨何以问佛', '地动、佛身光明如先说',
     '普明最尊第一何以还问佛？月光虽大、日出则灭；亦是代怖难未除的小菩萨发问——如大象劈树，令小象得食枝叶。'),
]

CHAIN_TOTAL = len(CHAIN1) + len(CHAIN2) + len(CHAIN3)

# 嵌套辩诤回合（真正的多轮攻防；孤立问答保持普通声部）
ROUND_GROUPS = [
    ('罪报之辩', [
        ('问曰：若佛神力无量，威德巍巍', '受九罪报，何容威德？',
         '他宗列账单：孙陀利谤、旃遮系盂、推山伤足、马麦、脊痛、六年苦行、空钵而还……更有寒风索三衣、患热须扇——神力无量何以受报？'),
        ('若佛神力无量，三千大千世界', '生身可受，法身无患',
         '答：佛在人中生、受人父母之身，一指节力胜千万亿白象；不可思议法中何有寒热诸患——受罪报者生身佛，次第说法如人法。'),
    ], '诸白衣言：“汝衣食'),
    ('互见之辩', [
        ('问曰：佛上已多放光明', '前光有事故，今复放何光？',
         '答：先放光各各有事如先说；今因彼此两土众会未相见故，以光明神力令两得相见。'),
        ('问曰：如弟子中天眼第一', '阿罗汉尚有限，凡人云何见十方？',
         '答：是佛神力非众生力——如轮王飞行、营从象马皆随去；又如般舟三昧不见天眼而见十方佛。'),
        ('问曰：此间众生远见彼方', '彼见此方，是谁之力？',
         '答：亦是释迦牟尼佛力——令彼见此间大千世界及释尊众会；南西北方四维上下亦复如是。'),
    ], '问曰：此间众生远见彼方'),
    ('十方佛之辩', [
        ('问曰：如佛所说“一切世界', '「最在边」岂非世界有边？',
         '难：佛说世界无量，经却言多宝世界「最在边」——若有边则众生应尽。以佛语攻经文。'),
        ('答曰：佛经虽言“世界无量”', '方便说非实教',
         '答：世界有边无边俱堕邪见（十四难）；「最在边」就释迦可度众生而言——如一国最在边，不言阎浮提最在边。'),
        ('问曰：若尔者，一切佛皆应号宝积', '诸佛皆有宝，何以独称？',
         '答：彼佛即以此宝为名——弥勒名慈氏、宝华佛生时身边有华、燃灯佛生时身边如灯。'),
        ('问曰：唯有释迦牟尼一佛', '立宗：一佛度一切，无十方佛',
         '他宗立宗：释尊神通无量能度一切，更无余佛。阿难疑「恶世短寿岂能度尽」——佛入日出三昧，脐中出莲华，化佛满十方（莲华偈）。'),
        ('若有十方佛，何以故言', '「余劫无佛」与十方佛矛盾？',
         '答：一佛化现不能度尽众生——度尽则堕有边、无未来佛；「世无二佛」是《多持经》方便说，只限一佛世界。'),
        ('如佛欲入涅槃时', '四依与指月之喻',
         '依法不依人、依义不依语、依智不依识、依了义经不依未了义——语为义指，语非义也；「世无二佛」是未了义。'),
        ('复次，如汝言：“佛言：一事难值', '「佛世难值」为谁而说？',
         '为重罪不种见佛善根者说：舍卫九亿家三亿不见；贫老母四向背佛——无因缘者虽近不见，如优昙华时时一有。'),
        ('以是故知有十方佛', '声闻法中亦有十方佛',
         '《杂阿含》明言东方无量世界成住坏；老病死、淫瞋痴处处有，佛为断此苦出世——一切世界皆有佛出因缘；鬼神王偈礼「现在诸佛」。'),
        ('问曰：若有十方无量诸佛及诸菩萨', '有佛何以不来救？',
         '答：众生罪重故虽来不见——日出盲者不见、雷霆聋者不闻、镜垢无所见；弥勒近而不来不以为怪，十方佛远何足怪？'),
        ('如大月氏西佛肉髻住处国', '今世现事三证',
         '遍吉菩萨宝光摩身愈癞病、诵《法华》感金色人骑白象、诵《般若》舌根不烧——今世现事，证十方佛菩萨实有。'),
    ], '此皆今世现事'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：若佛神力无量，威德巍巍',      # 罪报之难：神力无量何受九罪报
    '问曰：如佛所说“一切世界',          # 世界有边之难
    '问曰：唯有释迦牟尼一佛',           # 无十方佛之立宗
    '问曰：若有十方无量诸佛及诸菩萨',    # 有佛何以不来之难
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如《毗摩罗诘', '汝且默然，持钵取乳'),           # 维摩诘止阿难乞乳
    ('如说：阿难一心思惟', '现化十方，无异佛也'),      # 阿难疑佛·日出三昧·莲华偈
    ('复次，《长阿含》中有经言', '亦如恭敬三世尊'),     # 鬼神王赞佛偈
    ('复次，如释迦牟尼佛在阎浮提', '不可以不见十方佛'), # 佛迹：降龙·佛影·仙人山
    ('如大月氏西佛肉髻住处国', '灰中见舌不烧'),        # 遍吉菩萨·法华白象·舌不烧
]
CUES = ()

# 序/导言内插领读（卷九无序，留空）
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

    # ---- 卷内定位（锚点一律截在术语角标之前）----
    i_title  = find(blocks, '大智度初品中放光释论之余')
    i_q1     = find(blocks, '问曰：佛以何力故')            # 章壹大问（bigq）
    i_a1     = find(blocks, '答曰：此诸贤圣虽有')           # 章壹链1（大问之答起）
    i_jing2  = find(blocks, '尔时，世尊以常身示')           # 章贰首段经文
    i_q2     = find(blocks, '问曰：佛何以故以常身示')       # 章贰大问（bigq）
    i_a2     = find(blocks, '答曰：佛欲说摩诃般若')         # 章贰链1
    i_title15 = find(blocks, '大智度初品中十方诸菩萨来释论第十五')  # 章叁标题
    i_volend = find(blocks, '大智度论卷第九')

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN1 + CHAIN2 + CHAIN3:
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

    # 【经】标记后紧邻的经文段（短→lemma-card，长→v-jing 声部段）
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
        open_stack = []  # 已开启回合的 lr 索引（关闭检查针对已开回合本身）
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
            if i == i_title or i == i_title15 or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第九':
                H.append('<div class="caption">—— 大智度论卷第九 终 ——</div>')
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

    n1 = sum(len(blocks[k]['orig']) for k in range(i_title, i_jing2 - 1))
    n2 = sum(len(blocks[k]['orig']) for k in range(i_jing2 - 1, i_title15))
    n3 = sum(len(blocks[k]['orig']) for k in range(i_title15, i_volend))

    # —— 壹 放光之余（上）：佛德特尊与九罪报 ——
    q = blocks[i_q1]
    qtxt = q['orig'].replace('问曰：', '', 1)
    qtr = q['trans'] or ''
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>佛德特尊 · 九罪报之辩</h2>
    <span class="meta">罪报之辩二回合 · 约{n1 // 1000}千字</span></div>
    <p class="lead">佛放光动地、德特尊贵，论主先答第一问：佛的威德何以「特尊」？——因缘大故果报亦大，本是常谈；难者立刻递上一份<b>九罪报清单</b>：谤佛、伤足、食马麦、空钵而还……神力无量何以受报？论主三层作答：先分<b>法性身／父母生身</b>二身，再立「<b>方便示现</b>」非实受罪，最后引《维摩经》佛疾为证。这是《大智度论》化解经文矛盾的第一个标准操作。</p>''')
    emit_range(0, i_q1 - 1)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(qtr)}</p></div>''')
    emit_range(i_a1, i_jing2 - 2)
    H.append('</section>')

    # —— 贰 放光之余（下）：常身示现与天华供养 ——
    q = blocks[i_q2]
    qtxt = q['orig'].replace('问曰：', '', 1)
    qtr = q['trans'] or ''
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>常身示现 · 天华供养与十方互见</h2>
    <span class="meta">十三目 · 约{n2 // 1000}千字</span></div>
    <p class="lead">经文转向诸天持华供养。论主先释「佛以常身示现」的<b>六种神力</b>，再逐一解释净居、梵世、他化自在诸天之名与须弥山宇宙；后半是全书最典型的释论节奏——经文每推进一句（散华、化台、金色、各各见佛），龙树就着这一句问一答。留意「互见之辩」：天眼第一的阿罗汉尚且看不过二千世界，凡人凭什么看见恒河沙佛土？</p>''')
    emit_range(i_jing2 - 1, i_q2 - 1)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(qtr)}</p></div>''')
    emit_range(i_a2, i_title15 - 1)
    H.append('</section>')

    # —— 叁 十方诸菩萨来 · 十方佛之辩 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>十方诸菩萨来 · 十方佛之辩</h2>
    <span class="meta">十回合 · 约{n3 // 1000}千字</span></div>
    <p class="lead">东方多宝世界宝积佛处的普明菩萨即将率众而来，经文却先撞上全书最著名的论题之一：<b>究竟只有释迦一佛，还是十方有无数佛？</b>他宗立「一佛度一切」，论主以十回合应战：世界有边无边之难、世无二佛的方便说、四依与指月之喻、佛世难值的真义、声闻法中的证据，最后以三件「今世现事」收束。这是理解全书「会通矛盾」方法的最佳教材。</p>''')
    emit_range(i_title15, len(blocks) - 1)
    H.append('</section>')

    H.append(OUTRO_HTML)
    g1 = ''.join(f'<a class="ol-ch" href="#ch-{i+1}">{i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN1))
    g2 = ''.join(f'<a class="ol-ch" href="#ch-{len(CHAIN1)+i+1}">{len(CHAIN1)+i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN2))
    g3 = ''.join(f'<a class="ol-ch" href="#ch-{len(CHAIN1)+len(CHAIN2)+i+1}">{len(CHAIN1)+len(CHAIN2)+i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN3))
    H.append(FOOT_HTML.replace('OL_C1', g1).replace('OL_C2', g2).replace('OL_C3', g3))
    html_out = ''.join(H)
    open(OUT_PATH, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT_PATH}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

# ---------------- 5. 页面模板（文案 ◆ 卷九已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷九）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 9  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九</b>（放光余义 · 十方菩萨来）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>《大智度论》是<b>龙树</b>为《摩诃般若波罗蜜经》所作的注释，后秦时<b>鸠摩罗什</b>译出。卷八末佛放光动地、十方世界皆明；本卷「放光释论之余」续释<b>佛德何以特尊</b>，再释诸天持华供养与十方互见；下半「十方诸菩萨来释论」为十方菩萨云集作引——途中弹出全书最著名的论题：<b>十方有佛，还是唯有一佛？</b></p>
  </div>
  <div class="icard">
    <h3>本卷特色：两场硬辩</h3>
    <p>九罪报之辩与十方佛之辩，展示了《大智度论》化解表面矛盾的常用工具——<b>二种身</b>（法性身／父母生身）、<b>方便</b>（示现非实）、<b>了义／未了义</b>（依了义经不依未了义，指月之喻）。他宗举难以虚线边「问难」签标出，论主回合作答；<span class="fu-demo">复次</span>表示「再补一条理由」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷有铜色「经文」分隔条与经文卡：先读那一句经，再看论主如何拆解。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹 九罪报之辩精读（20 分钟：二种身、维摩诘故事）→ ② 贰可快读（15 分钟：六种神力、诸天释名，留意「各各见佛」）→ ③ 叁 十方佛之辩精读（30 分钟：十回合，重点四依指月与「有佛何以不来」）→ ④ 普明问缘收卷（5 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">佛有二种身</div><div class="sub">法性身 · 父母生身</div><div class="tap">点击展开</div></div>
    <div class="back">法性身满十方虚空、常度众生无须臾息；受九罪报、寒热诸患者是父母生身，次第说法如人法。二身不杂，故「受诸罪无咎」——这是论中处理「佛亦是人」一类难题的第一把钥匙。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">依了义经不依未了义</div><div class="sub">指月之喻 · 语非义</div><div class="tap">点击展开</div></div>
    <div class="back">佛经有易了义与深远难解义：「世无二佛」「佛世难值」皆是对机方便，如「说法得富」是转因的未了义。语为义指，语非义也——读经勿视指而不视月。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">不见故言无，不可</div><div class="sub">盲者不见日 · 镜垢无所见</div><div class="tap">点击展开</div></div>
    <div class="back">众生罪重，佛菩萨虽来不见——日出盲者不见、镜垢则无所见；弥勒近而不来不以为怪，十方佛远何足怪？若实有而言无，得破十方佛无量重罪；信净不疑，必得见佛。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="三层：①佛有法性身与父母生身，受罪报者是生身佛，次第说法如人法；②得道时不善尽断，实无罪可受，怜愍未来薄福弟子方便示现；③引《维摩经》佛疾为证——为后世病比丘预备应对白衣的话术。"><b>问一</b>佛神力无量，何以受九罪报、寒热诸患？论主如何分层作答？</div>
  <div class="qz" data-a="「世无二佛」是《多持经》方便说，只限一佛世界（四天下无二转轮圣王同理）；一佛化现亦不能度尽众生——度尽则堕有边、无未来佛；佛经有易了义与深远难解义，应依了义经。"><b>问二</b>「世无二佛」与「十方有佛」如何会通？</div>
  <div class="qz" data-a="不可。众生罪重故虽来不见：法身常放光常说法而罪垢厚者不闻不见，如日出盲者不见、明镜垢翳无所见；贫老母四向背佛——无因缘者虽近不得见，故不可以不见故言无。"><b>问三</b>为什么不能因为「看不见十方佛」就说没有十方佛？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十</b>　十方诸菩萨来释论之余：普明菩萨率众从多宝世界而来，诸天雨华、大地震动；「十方菩萨来」的排场如何释？——见十方佛世界的菩萨众，皆以神力集此一处。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 佛德特尊 · 九罪报之辩</a>
  OL_C1
  <a class="ol-sec" href="#sec-2">贰 常身示现 · 天华供养</a>
  OL_C2
  <a class="ol-sec" href="#sec-3">叁 十方诸菩萨来 · 十方佛之辩</a>
  OL_C3
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/9.md 双语对勘版与 split/9.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d9-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d9-trans')}catch(e){}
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
<title>大智度论 · 卷九 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷九：纸面排印风 ============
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
/* 经→论分隔条与经文声部（卷九：经论交替型） */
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
  <h1>大智度论<span class="vol">卷第九</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">佛德特尊·九罪报方便 — 常身示现·天华供养 — 十方佛之辩 — 普明问缘</div>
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
