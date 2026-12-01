#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 问答体古文教学页生成模板（以《大智度论》卷一为完整工作样例）

用法：
    python3 build_template.py <原文双语md> <词语注释md> <输出html>
    例：python3 build_template.py split/1.md split/1.notes.md study/1.html

输入格式（双语对勘 markdown）：
    原文段（一段一行；偈颂为多行块）
    （允许空行）
    > 白话译文
    词语注释 md：`① 术语　释义……`（编号与正文中行内角标对应）

每处理一部新文本需要重写的四处（均已用「◆ 每卷重写」标出）：
    1. 语义标注层：CHAIN / ROUND_GROUPS / STORIES / PREF_LEADS / NANnan
    2. 页面文案层：INTRO_HTML / OUTRO_HTML / 副标题等
    3. 全书地图：VOL_TITLES / ZONES / HERE（当前卷号）
    4. main() 中的卷内锚点（章节边界、经文 lemma、小节切分）
机械解析、渲染、CSS、JS 无需改动。

粒度铁律：本模板一次只生成**一卷**的页面。多卷任务 = 逐卷复制本模板、
逐卷生成 study/N.html（语义层可外置为 study/sem_N.json，一卷一个），
最后另写 study/index.html 目录页——绝不把多卷渲染进同一个输出文件。
"""
import re, os, html, sys

_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) >= 4:
    SRC, NOTES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用）
    SRC = os.path.join(_BASE, 'split', '8.md')
    NOTES = os.path.join(_BASE, 'split', '8.notes.md')
    OUT = os.path.join(_BASE, 'study', '8.html')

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

# ---------------- 2. 语义标注层 ◆ 卷八（通读原文后手工标注） ----------------
# 锚点规则：取原文段首 6–15 字，必须截在该段首个术语角标（①等）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 本卷链＝放光之余的八幕 + 九难得解的九项（1–8 幕，9–17 难，18 等心）
CHAIN = [
    ('幕一 · 常光照十方', '问曰：上已举身微笑及放毛孔光明',
     '前卷毛孔光已放，何复放常光？——常光一丈是三十二相之丈光相；五浊众生目不堪明，故释迦常光唯丈。'),
    ('幕二 · 广长舌·化佛说法', '问曰：如佛世尊大德尊重',
     '出广长舌遍覆三千大千世界为般若作证——舌相如是语必真实；舌根放光化千叶宝华，化佛一时皆说六波罗蜜。'),
    ('幕三 · 师子游戏·六种震动', '问曰：此三昧何以名“师子游戏”',
     '如师子搏鹿自在戏乐——入此三昧能种种回转大地，令三恶众生一时得息；下接六种震动的方位分解。'),
    ('幕四 · 地柔软·恶道生天', '问曰：地动，云何能令众生',
     '心随身故，身得乐事心则欣悦——如三十三天欢乐园；地狱饿鬼畜生及八难处即时解脱生天。'),
    ('幕五 · 自识宿命·来集佛所', '问曰：诸天生时，有三事自知',
     '诸天化生即时长大、或报得神通、或假佛神力，故能来诣佛所——四生（卵湿化胎）逐一道出。'),
    ('幕六 · 十方恒沙皆动', '问曰：三千大千世界无量无数',
     '佛力无量，度一三千大千世界犹以为少——众生不一时熟、因缘各各不同，故十方无量世界诸佛应度。'),
    ('幕七 · 九难悉除（总起）', '问曰：众生苦患有百千种',
     '盲聋哑狂乱裸饥渴病形残——一切皆救，略说粗者，如诸结使略为三毒。下分九难一一释因。'),
    ('难一 · 生盲得视', '问曰：但言“盲者得视”',
     '生盲是先世重罪——破众生眼、破正见眼言无罪福；连重罪之盲尚得愈，何况轻者。'),
    ('难二 · 聋者得听', '问曰：若有生盲，何以不说生聋',
     '生盲多、生聋少故不说；聋因师父教训不受反瞋、盗塔中揵稚铃贝鼓——先世业与今世病打各各有因。'),
    ('难三 · 哑者能言', '问曰：哑者不能言',
     '先世截他舌、塞他口、与恶药；闻师教断其语、破正语——地狱罪出生为人故哑。'),
    ('难四 · 狂者得正', '问曰：“狂者得正”，云何为狂',
     '破他坐禅、咒人令瞋；婆罗门失福田丧妇而狂、比丘尼七子皆死失心——狂相种种，见佛即正。'),
    ('难五 · 乱者得定', '问曰：“乱者得定”，狂则是乱',
     '不狂而心多散乱、志如猕猴名乱；不观无常、外求乐事故乱——得见佛故其心得定。'),
    ('难六 · 裸者得衣', '问曰：先言“狂者得正”',
     '狂有二种：恶邪自裸人不知狂——南天竺法师一指答王难，外道灰涂裸形卧刺皆狂相；亦有贫穷无衣蒙佛得衣。'),
    ('难七 · 饥渴得饱', '问曰：“饥者得饱，渴者得饮”',
     '福德薄、先世夺圣者食故饥渴；黑蛇抱摩尼珠、迦叶佛二兄弟（一持戒得道乞食难得、一布施作象饮食丰足）——因缘各各不同。'),
    ('难八 · 病者得愈', '“病者得愈”，病有二种',
     '先世行业报与今世冷热风发；内病五藏不调、外病奔车逸刀——佛亲手摩病比丘除其苦痛为证。'),
    ('难九 · 形残具足', '“形残者得具足”，云何名“形残者”',
     '先世破他身、破坏佛像故形不具足；祇洹奴犍抵遭节节解身，佛光照之身体平复——蒙佛光明即时平复。'),
    ('幕八 · 等心相视·十善梵行', '问曰：是诸众生未离欲',
     '非禅中等，是于一切众生无怨无恚；无量世中无非父母——相视如亲亲非妄语；等行十善、净修梵行、惔然快乐如第三禅。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 嵌套辩诤回合：组名 -> [(锚点, 回合题, 领读), ...]；组终点自组首起向前找
ROUND_GROUPS = [
    ('化佛之辩', [
        ('问曰：释迦文尼佛化作无量千万亿诸佛', '一时无二心，云何皆说？',
         '难：如《阿毗昙》说一时无二心，化语主应默。答：佛变化无量三昧力不可思议——化复作化、灭后留化；当化语时佛不有心，心念化语即便皆语。'),
        ('问曰：佛今欲说般若波罗蜜', '说般若何以令说六度？',
         '答：六波罗蜜与般若一法无异——五度不得般若，没在世界有尽法中；得般若共合，能至佛道。'),
    ], '如是东方如恒河沙等世界'),
    ('度尽之辩', [
        ('问曰：若佛有如是大神力', '神力普度，何有残者？',
         '答：有三障——三恶道不解、老病幼稚、无色无想不能闻知。'),
        ('问曰：诸能闻、能知者', '能闻能知，何不皆道？',
         '答：结使业障故不尽得道——结使重者常覆其心。'),
        ('问曰：当令十方诸佛', '十方常化，我何不闻？',
         '答：生在恶世则入三障——如日出盲不见、雷鸣聋不闻，日与声有何过！罪欲灭福将生，乃得见佛闻法。'),
    ], '【经】'),
    ('震地之辩', [
        ('问曰：此三昧何以名“师子游戏”', '何以名师子游戏？',
         '答：师子搏鹿自在戏乐、诸兽安隐——佛入此定震动大千，令三恶众生一时得息，是名为戏。'),
        ('问曰：佛何以故入此三昧', '佛何以入此三昧？',
         '答：欲动大千出三恶道众生着二道中；前三种变化出自佛身或信心不深，动大地令知神力无量。'),
        ('问曰：有诸阿罗汉及诸天亦能动地', '罗汉天神亦动地？',
         '答：阿罗汉及诸天不能具足动——唯佛世尊能令大地六种震动。'),
        ('问曰：佛何以故震动三千大千世界', '震动何义？',
         '答：欲令众生知一切皆空无常——如染衣先去尘土，先令见神力敬心柔软，然后说法。'),
        ('问曰：何以故正有六种动', '何以正有六种？',
         '答：地动有上中下——下二、中四、上六；八因八缘令地震动，星宿地动另有其说。'),
    ], '【经】'),
    ('得度之辩', [
        ('问曰：若佛入师子游戏三昧', '既得解脱，何用修福？',
         '难：恶道即解脱生天，何用修福行善？答：福熟者见光得度、罪深者地动乃悟——如日照莲池熟者先开、摇树果熟先堕。'),
        ('问曰：何以故善心因缘生欲界天', '何故不生色无色界？',
         '答：无色界无身不可为说；色界无厌心、禅乐多故慧钝——又未修四禅四空定故。'),
        ('云何生天人中？谁死谁生者', '五蕴无我，谁生谁死？',
         '难：五众无常空无我，谁死谁生？答：般若中五众无有常无常；世界法中实有生死、实相法中无有生死——如幻人相杀，生死名字有而无实。'),
    ], '【经】'),
    ('宿命之辩', [
        ('问曰：诸天生时，有三事自知', '生来无三知，云何识宿命？',
         '答：人道不定或有识者；假佛神力则识宿命。'),
        ('问曰：诸天有报得五神通', '人远云何能至佛所？',
         '答：或生报得神通如转轮王圣人；或假佛神力。'),
        ('问曰：人生十月', '人身未成，云何得来？',
         '答：五道生法各各不同——天人地狱皆化生，化生人即时长大，故能到佛所。'),
    ], '【经】'),
    ('十方之辩', [
        ('问曰：三千大千世界无量无数', '度一世界已多，何及十方？',
         '答：佛力无量，虽度三千大千世界犹以为少，故复及十方。'),
        ('问曰：若释迦文尼佛以大神力广度十方', '佛能普度，何须余佛？',
         '答：众生无量不一时熟、因缘各各不同——舍利弗因缘弟子除舍利弗诸佛尚不能度。'),
    ], '【经】'),
    ('等心之辩', [
        ('问曰：是诸众生未离欲', '未离欲，云何得等心？',
         '答：非禅中等——是于一切众生中无怨无恚；经言相视如父母是名等心。'),
        ('问曰：视一切众生便是父母', '众生便是父母吗？',
         '答：不也！老者如父母、长者如兄、少者如弟——等心力故皆如亲亲。'),
        ('问曰：云何非父母言父母', '非亲言亲，不堕妄语？',
         '答：无量世中无非父母兄弟；实法相中无父母兄弟，人着吾我颠倒计故——以义相亲非父事之为父，非妄语也。'),
    ], '是时，众生等行十善业道者'),
    ('三禅乐之辩', [
        ('问曰：此乐何界系', '此乐系于哪一界？',
         '答：欲界系亦不系，非色无色界系——若是色界系不应言「譬如」；欲界心生喜乐满身，如暖苏渍身。'),
        ('问曰：佛言涅槃第一乐', '涅槃第一乐，何言三禅？',
         '答：乐有受乐受尽乐——受尽乐是无余涅槃；能除忧恼心欢喜的乐受满足在三禅。'),
        ('问曰：初禅、二禅亦有乐受', '初二禅亦有乐？',
         '答：乐分上中下——初二禅五识相应乐根与意识相应喜根；三界中除三禅更无意识相应乐根，故三禅乐最满足。'),
    ], '一切众生“皆得好慧'),
]

# 问难（非论主设问）锚点
NANnan = {
    '问曰：释迦文尼佛化作无量千万亿诸佛',
    '问曰：若佛有如是大神力', '问曰：诸能闻、能知者', '问曰：当令十方诸佛',
    '问曰：若佛入师子游戏三昧', '问曰：五众',
    '问曰：云何非父母言父母',
}

# 故事/对话区间（起锚点，止锚点，均含；止点可在段中）
STORIES = [
    ('如昔一时佛于舍婆提国受岁竟', '是婆罗门王亦共臣民归命佛法'),
    ('是时诸外道辈言', '是名为裸形狂'),
    ('又如迦叶佛时', '虽值佛世，犹故饥渴'),
    ('如说：佛在舍婆提国', '佛以神力令病者得愈'),
    ('譬如祇洹中奴，字犍抵', '蒙佛光明即时平复'),
]
CUES = ()

# 本卷无序文，序内插领读为空
PREF_LEADS = {}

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

def find_from(blocks, anchor, frm):
    """自 frm 块起向后找段首锚点（用于【经】等重复标记、回合组终点）"""
    for i in range(frm, len(blocks)):
        o = blocks[i]['orig']
        for pre in ('', '问曰：', '答曰：'):
            if o.startswith(pre + anchor) or (pre + anchor) in o[:60]:
                return i
    raise SystemExit(f'锚点未找到(自块{frm}起): ' + anchor)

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
        rail = (f'<span class="rail" title="幕/难 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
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
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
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
    assert len(TERMS) >= 38, f'注释解析异常: {len(TERMS)}'  # 本卷注释共 39 条（①—㊴）

    i_title  = find(blocks, '大智度初品中放光释论第十四之余')
    i_ts     = find(blocks, '后秦龟兹国三藏法师鸠摩罗什奉')
    i_jing1  = find(blocks, '◎【经】')                       # 常光 经（标记与经文同行）
    i_volend = find(blocks, '大智度论卷第八')

    chain_idx  = [find(blocks, a) for _, a, _ in CHAIN]
    # 本卷【经】序列：◎常光 / 广长舌 / 师子游戏 / 东涌西没 / 地柔软 / 恶道解脱 /
    # 自识宿命 / 十方亦尔 / 九难 / 等心
    jing_marks = [i for i in range(len(blocks))
                  if blocks[i]['orig'].startswith('【经】') or blocks[i]['orig'].startswith('◎【经】')]
    i_j2 = jing_marks[1]   # 广长舌 经
    i_j3 = jing_marks[2]   # 师子游戏 经
    i_j4 = jing_marks[4]   # 地皆柔软 经（跳过东涌西没，其属叁节）
    i_j5 = jing_marks[8]   # 九难 经（生盲者得视）
    i_j6 = jing_marks[9]   # 等心 经

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        starts = [find(blocks, a) for a, _, _ in rounds]
        e = find_from(blocks, gend, starts[-1])
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, k + 1))
    story_set = set()
    for s_anchor, e_anchor in STORIES:
        s, e = find(blocks, s_anchor), find_sub(blocks, e_anchor)
        for x in range(s, e + 1):
            story_set.add(x)

    # 小问卡：非回合的节开篇之问 + 每个以「问曰」起头的回合首块
    qcard_set = {find(blocks, '问曰：云何为“常光”')}
    for r in round_spans:
        if blocks[r[0]]['orig'].startswith('问曰：'):
            qcard_set.add(r[0])

    def voice_of(i, b):
        o = b['orig']
        if i in story_set and '\n' not in o: return 'story'
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or {}
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 上一块是否为【经】标记（其后的短经文渲染为经文卡）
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
            if i == i_jing1:   # ◎【经】与经文同行的块：拆为分隔条 + v-jing 段
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                no, lab, note = cmap.get(i, (None, None, ''))
                H.append(seg_html({'orig': o[len('◎【经】'):], 'trans': b['trans']},
                                  'jing', no, lab, note))
                continue
            if o.startswith('【经】'):
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True
                continue
            if o.startswith('【论】'):
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False
                continue
            if jing_next and not (o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国')):
                if len(o) <= 60:
                    H.append(lemma_card_html(b))
                else:
                    no, lab, note = cmap.get(i, (None, None, ''))
                    H.append(seg_html(b, 'jing', no, lab, note))
                jing_next = False
                continue
            for pa, lead in PREF_LEADS.items():
                if o.startswith(pa):
                    H.append(f'<div class="leadnote">{lead}</div>')
                    break
            if o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第八':
                H.append('<div class="caption">—— 大智度论卷第八 终 ——</div>')
                continue
            if i in qcard_set and i not in cmap and b['orig'].startswith('问曰：'):
                H.append(qcard_html(b))
                continue
            v = voice_of(i, b)
            no, lab, note = cmap.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    chain_map = {idx: (n + 1, lab, lead) for n, ((lab, _, lead), idx) in enumerate(zip(CHAIN, chain_idx))}
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    def nchars(a, b):
        return sum(len(blocks[k]['orig']) for k in range(a, b)) // 1000

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    H.append(f'''<div class="caption">{termify(html.escape(blocks[i_title]["orig"]), TERMS)}</div>
<div class="caption">{termify(html.escape(blocks[i_ts]["orig"]), TERMS)}</div>''')

    # —— 壹 常光 ——
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>常光照十方 · 丈光相</h2>
    <span class="meta">约{nchars(i_jing1, i_j2)}千字</span></div>
    <p class="lead">放光之余从「常光」开始：毛孔光已放，何复放常光？常光一丈是三十二相之一——五浊众生福薄目不堪明，故释迦受一丈光；众生利根福重，佛则现无量光明。</p>''')
    emit_range(i_jing1, i_j2 - 1, chain_map)
    H.append('</section>')

    # —— 贰 广长舌 · 化佛说法 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>广长舌相 · 化佛说法</h2>
    <span class="meta">约{nchars(i_j2, i_j3)}千字</span></div>
    <p class="lead">般若甚深难信，佛出广长舌遍覆三千大千世界为作证——「舌相如是，语必真实」。中段老女人施食的故事（婆罗门城禁令、尼拘卢陀树喻、因少报多）是全卷的叙事核心；末尾两场攻防（化佛一时说法、神力普度何有残者）以「日盲」「雷聋」二喻收束。</p>''')
    emit_range(i_j2, i_j3 - 1, chain_map)
    H.append('</section>')

    # —— 叁 师子游戏 · 六种震动 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>师子游戏三昧 · 六种震动</h2>
    <span class="meta">约{nchars(i_j3, i_j4)}千字</span></div>
    <p class="lead">如师子搏鹿自在戏乐——佛入此定能种种回转大地：令三恶众生一时得息、令知无常、如染衣先去尘土。六种震动（东涌西没……）的方位分解与星宿地动说，是古代宇宙论的一段趣闻。</p>''')
    emit_range(i_j3, i_j4 - 1, chain_map)
    H.append('</section>')

    # —— 肆 地柔软 · 恶道生天 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>地柔软 · 恶道生天 · 宿命来集</h2>
    <span class="meta">约{nchars(i_j4, i_j5)}千字</span></div>
    <p class="lead">大地变柔软令心和悦（欢乐园与粗涩园之喻）；地狱饿鬼畜生及八难处即时解脱生天——「何用修福」的诘难以莲池日照、摇树果堕作答；诸天化生即时长大、假佛神力来集佛所。</p>''')
    emit_range(i_j4, i_j5 - 1, chain_map)
    H.append('</section>')

    # —— 伍 九难悉除 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>九难悉除 · 盲聋哑狂裸饥病残</h2>
    <span class="meta">九难 · 约{nchars(i_j5, i_j6)}千字</span></div>
    <p class="lead">佛光神力之下，盲者得视、聋者得听、哑者能言、狂者得正、乱者得定、裸者得衣、饥渴者得饱满、病者得愈、形残者得具足。每难一问「作何等罪／何等因缘」，答以先世业与今世缘——南天竺法师一指答王难、佛手摩病比丘、犍抵节节解身蒙光平复，三则故事嵌在其中。左侧编号轨即九难进度。</p>''')
    emit_range(i_j5, i_j6 - 1, chain_map)
    H.append('</section>')

    # —— 陆 等心相视 · 十善梵行 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>等心相视 · 十善梵行</h2>
    <span class="meta">约{nchars(i_j6, i_volend)}千字</span></div>
    <p class="lead">收卷于众生脸色：「如父如母、如兄如弟」的等心相视——非禅中等，是于一切众生无怨无恚；无量世中无非父母，故非妄语。等行十善、净修梵行、惔然快乐如第三禅，末答「呵好持戒」之诤——放光一场至此功德圆满。</p>''')
    emit_range(i_j6, i_volend, chain_map)
    H.append('</section>')

    H.append(OUTRO_HTML)
    g1 = ''.join(f'<a class="ol-ch" href="#ch-{i+1}">{i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN[:7]))
    g2 = ''.join(f'<a class="ol-ch" href="#ch-{len(CHAIN[:7])+i+1}">{len(CHAIN[:7])+i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN[7:]))
    H.append(FOOT_HTML.replace('OL_C1', g1).replace('OL_C2', g2))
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷八）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 8  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八</b>（放光之余·九难悉除）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>《大智度论》是<b>龙树</b>为《摩诃般若波罗蜜经》所作的注释，后秦时<b>鸠摩罗什</b>译出。本卷是<b>「放光释论」的下半场</b>：常光一丈、广长舌相遍覆三千大千世界、化佛一时皆说六波罗蜜、师子游戏三昧六种震动、大地柔软、三恶八难解脱生天——最后以「九难悉除」（盲聋哑狂乱裸饥渴病形残）与众生等心相视共行十善收束整个放光场面。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：问答最密 + 九难链</h3>
    <p>本卷是初品中问答最密集的一卷（五十余个问曰）：放光的每个神迹都会被追问「凭什么」「为什么只这样」。左侧编号轨前七号是场面八幕（常光→等心），8–16 号是<b>九难</b>的逐项进度——每难一问「作何等罪」，答以先世业与今世缘。<b>问·难</b>（虚线边）是代怀疑者发出的诘难。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷故事多（老女人施食、外道裸形、白象与阿罗汉、佛看病比丘、犍抵复原），绿色「缘」段可当叙事读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹常光（5 分钟）→ ② 贰广长舌（20 分钟：老女人施食故事必读，末尾日盲雷聋二喻）→ ③ 叁肆（15 分钟：六种震动、何用修福之辩）→ ④ 伍九难（25 分钟：重点南天竺法师指答王难、迦叶佛二兄弟白象）→ ⑤ 陆等心十善（10 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">舌相如是，语必真实</div><div class="sub">广长舌为般若作证 · 因少报多</div><div class="tap">点击展开</div></div>
    <div class="back">般若甚深难信难解，佛出广长舌遍覆三千大千世界为作证。老女人施臭烂淀食，佛授记十五劫天人受福终成辟支佛——如尼拘卢陀树，荫覆五百乘车而种子大如芥子三分之一：如来福田良美，因少报多。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">日盲雷聋，佛有何过</div><div class="sub">十方常化，我何不闻</div><div class="tap">点击展开</div></div>
    <div class="back">十方诸佛常说经法、常遣化佛说六波罗蜜，众生罪业盲聋故不闻法声——如日出盲人不见便谓无日月、雷震聋人不闻岂声之过！罪欲灭、福将生者，乃得见佛闻法。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">等心相视，如父如母</div><div class="sub">非禅中等 · 无量世中无非父母</div><div class="tap">点击展开</div></div>
    <div class="back">这种平等不是禅定中的深层平等，而是于一切众生无怨无恚；无量世中无非父母兄弟，实法相中本无父母，人着吾我颠倒计故有此称——以义相亲，非父事之为父，非妄语也。等行十善、净修梵行，惔然快乐如第三禅。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="常光是三十二相之一的丈光相。诸佛常光无量常照十方；释迦于五浊世为众生少德少智故受一丈——若受多光，薄福钝根众生目不堪其明，如人见天身眼则失明。"><b>问一</b>诸佛常光无量，释迦牟尼佛为何常光只有一丈？</div>
  <div class="qz" data-a="佛有神力普度而众生未尽度，因有三障：三恶道不能解知；人中天上若小若老若病；及无色无想天不能闻知。能闻能知者又因结使业障不尽得道。"><b>问二</b>化佛十方说法，为何众生未尽得度？</div>
  <div class="qz" data-a="震地为出三恶道众生着二道中、令知无常（如染衣先去尘土，先令见神力敬心柔软然后说法）；唯佛能「具足」六种震动，罗汉与诸天不能。"><b>问三</b>佛入师子游戏三昧震动大地，用意何在？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九</b>　放光场面功德圆满后，经文转入「释论」的义理长廊：十八不共法以前的诸德目将逐一展开——初品义理大厦的下一层即将砌起。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 常光照十方</a>
  <a class="ol-sec" href="#sec-2">贰 广长舌 · 化佛说法</a>
  <a class="ol-sec" href="#sec-3">叁 师子游戏 · 六种震动</a>
  <a class="ol-sec" href="#sec-4">肆 地柔软 · 恶道生天</a>
  <a class="ol-sec" href="#sec-5">伍 九难悉除</a>
  OL_C1
  <a class="ol-sec" href="#sec-6">陆 等心相视 · 十善梵行</a>
  OL_C2
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/8.md 双语对勘版与 split/8.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d8-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d8-trans')}catch(e){}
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
<title>大智度论 · 卷八 · 对话流剧场</title>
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
  <h1>大智度论<span class="vol">卷第八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">常光 — 广长舌·化佛说法 — 师子游戏三昧·六种震动 — 地柔软·恶道生天 — 九难悉除 — 等心相视·十善梵行</div>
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
