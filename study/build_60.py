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
else:  # 无参默认构建本卷（apply_fix 门以无参方式调用，卷 6/62 先例）
    SRC = os.path.join(_BASE, 'split', '60.md')
    NOTES = os.path.join(_BASE, 'split', '60.notes.md')
    OUT = os.path.join(_BASE, 'study', '60.html')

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
    lines = [l.replace('◎', '') for l in open(SRC, encoding='utf-8').read().split('\n')]
    # 段首「◎【经】」与段尾「◎」（分段工具残留）统一剥除（卷 31/34/50/56/57 先例）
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

# ---------------- 2. 语义标注层 ◆ 每卷重写（通读原文后手工标注） ----------------
# 锚点规则：取原文段首 6–15 字，必须截在该段首个术语角标（①等）出现之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。
# 本卷单元链（一品两段经论交替，逐单元领读）：（标签, 锚点, 领读）
CHAIN = [
    # —— 壹 书经与人 · 十善初校（经）——
    ('佛问·教十善福多不', '佛告释提桓因',
     '教一阎浮提人行十善道得福多不？帝释答甚多——佛言：不如书般若经卷与他人令读诵说。'),
    ('般若广说无漏法', '“何以故？是般若波罗蜜中',
     '般若中广说无漏法：三乘贤圣已今当学、已今当入、已今当得——四念处乃至十八不共法。'),
    ('教一人得初果·离三涂', '“憍尸迦！若有善男子',
     '教一人得须陀洹，胜教一阎浮提人行十善——十善不离三恶道苦，初果已离。'),
    ('教阎浮提得二乘·不如发无上心', '“憍尸迦！若善男子、善女人，教一阎浮提人',
     '教一阎浮提人得二乘果，不如教一人发无上菩提心——以菩萨因缘故生三乘、生诸佛。'),
    ('书经与人·得福多', '“以是因缘故，憍尸迦',
     '书经与人令书持读诵说得福多——般若中广说诸善法：从刹利大姓、诸天到四念处、须陀洹乃至诸佛。'),
    ('置一阎浮提·教四天下', '“憍尸迦！置一阎浮提人',
     '校量境递增：教四天下众生行十善，仍不如书经与人。'),
    ('佛印定·不如书经者', '佛言：“不如是善男子',
     '佛印定：不如书般若经卷与他人令书持读诵者——余如上说。'),
    ('递增至恒河沙世界', '“憍尸迦！置四天下世界中众生',
     '小千、二千中、三千大千乃至恒河沙等世界——校量层层增广，结论如一。'),
    ('教立四禅五通', '“复次，憍尸迦！有人教一阎浮提',
     '教一阎浮提众生立四禅、四无量心、四无色定、五神通，亦不如书经与人。'),
    ('置五重世界·教十方恒沙立禅通', '“憍尸迦！置阎浮提众生',
     '递增至十方恒河沙世界众生立禅通，仍不如书经与人——般若广说诸善法故。'),
    # —— 贰 自修与演说之胜（经）——
    ('自受持胜教十善禅通', '“复次，憍尸迦！若有善男子、善女人，受是',
     '受持般若书持读诵正忆念，胜教阎浮提人行十善、立四禅五通。'),
    ('正忆念·非二非不二', '“正忆念者：受持、亲近',
     '正忆念之相：受持亲近六度乃至一切种智，不以二法、不以不二法。'),
    ('演说般若义·开示分别', '“复次，憍尸迦！若有善男子、善女人，为他人',
     '何等是般若义？不应以二相观、不以不二相观——非有相无相、不入不出、不垢不净、不生不灭。'),
    ('演说胜自受持', '“憍尸迦！若善男子、善女人能',
     '以般若义为他人种种因缘演说、开示分别令易解，胜自受持亲近读诵。'),
    ('自行兼化他·功德甚多', '“复次，憍尸迦！善男子、善女人自受持',
     '自受持般若，又为他人演说其义——所得功德甚多。'),
    ('帝释印请·应如是演说', '释提桓因白佛言：“世尊！善男子',
     '帝释请印；佛可之：如是演说得无量无边阿僧祇福德。'),
    ('供恒沙佛·不如演说', '“若有善男子、善女人供养十方',
     '尽形寿供养十方诸佛，不如为他人广说般若义——三世诸佛皆从般若中学。'),
    ('无量劫行檀·不如演说', '“复次，憍尸迦！若善男子、善女人于',
     '无量阿僧祇劫行檀波罗蜜，不如为人演说般若义——以无所得故；云何名有所得？'),
    # —— 叁 有所得与相似般若（经）——
    ('有所得·得檀不得波罗蜜', '“憍尸迦！若菩萨摩诃萨用',
     '用有所得故布施：「我与、彼受、物」——是名得檀，不得波罗蜜；六度皆然。'),
    ('如是行者·不具足六度', '“憍尸迦！是善男子、善女人',
     '如是行者，不得具足檀乃至般若六波罗蜜。'),
    ('云何具足·三轮不可得', '释提桓因白佛言：“世尊！菩萨',
     '布施时不得与者、受者、所施物——是名具足檀波罗蜜，乃至般若。'),
    ('当演说其义·防相似般若', '“善男子、善女人如是行',
     '如是无所得行般若，当为他人演说其义——未来世有说相似般若者，令发心者失正道。'),
    ('何等相似般若', '释提桓因白佛言：“世尊！何等',
     '说有所得般若波罗蜜，即是相似般若。'),
    ('说色无常·是相似行', '佛言：“善男子、善女人说有所得',
     '着心取相说色无常乃至意触因缘生受无常苦无我——求之者即行相似般若。'),
    ('行六度时为说无常苦无我', '“行者行檀波罗蜜时',
     '行六度、四禅、四念处乃至萨婆若时为说无常苦无我——如是教者名相似般若。'),
    ('当得初地十地·总相修', '“复次，憍尸迦！若善男子、善女人当',
     '说「修行般若当得初地十地」——以相似有所得、总相修，亦是相似。'),
    ('当得功德·合集回向', '“复次，憍尸迦！善男子、善女人为',
     '说当得无量功德、合集三世佛善本回向菩提——有所得心，皆堕相似。'),
    ('云何不说相似·莫观色无常', '释提桓因白佛言：“世尊！云何',
     '色色性空，是色性非法，若非法即名为般若——色尚不可得，何况常无常！'),
    ('莫有所过·莫有所住', '“复次，憍尸迦！善男子、善女人，为求佛道者',
     '一切法自性空，般若中无法可过可住、可入可出生可灭——与相似相违，名不说相似。'),
    ('应如是演说·胜于前者', '“如是，憍尸迦！善男子',
     '应如是演说般若义——如是说者，功德胜前。'),
    # —— 肆 演说之释（论）——
    ('异门明般若胜', '者言：佛更欲',
     '佛以异门再明般若胜，故问帝释：教十善福多不？——如经广说。'),
    ('胜之因缘·无漏与有漏', '此中说所以胜因缘',
     '般若广说无漏法成三乘道不复还；十善但有漏，受世间福还复堕苦。'),
    ('四重对比·凡圣共别', '复次，先是世间法',
     '世间与出世间、生死与涅槃、无常乐与常乐、凡圣共法与圣人法——四重差别。'),
    ('更说因缘·教一人得初果', '欲令是事了了易解故',
     '教一人得须陀洹胜教阎浮提行十善——虽行十善，未免三恶道故。'),
    ('般若中种种说佛道因缘', '是般若波罗蜜中，种种',
     '书般若经卷与人，胜以十善教四天下乃至恒河沙等世界。'),
    ('四禅是离欲·与十善别', '复次，教阎浮提人，乃至',
     '教立四禅五通亦如是胜——四禅是离欲人，与十善有差别。'),
    ('自受持·与上为异', '复次，若有人教一阎浮提人',
     '教恒河沙世界行十善四禅，不如自受持般若读诵正忆念——上与他人，今自行，是为异。'),
    ('合说·但解正忆念', '先十善道，乃至五神通别说',
     '何以但解正忆念？——受持读诵说福德多，正忆念能具福德智慧二事，如服药病愈。'),
    ('正忆念相·非二非不二', '正忆念相，所谓非二',
     '正忆念之相：非二、非不二行般若波罗蜜。'),
    ('三段校量总括', '初以书经卷胜舍利',
     '总括三段：初书经胜舍利、中与人胜教十善五通、今演说正义胜自行正忆念。'),
    ('尽形寿供佛·不如演说', '是时，佛欲广分别福德故',
     '胜之因缘：三世诸佛皆学是般若，成无上道。'),
    ('有所得·以我心取相', '复次，“若菩萨于无量劫',
     '有所得者：以我心，于诸法中取相故。'),
    ('具足即般若正义', '佛更欲说般若正义',
     '以无所得行六波罗蜜则得具足——具足即是般若正义。'),
    ('相似般若之由·怜愍未来', '“有人未来世说相似般若',
     '会中人间说正忆念，故说相似相令知邪正；怜愍未来众生但见经书随音声说——名字同而心义异。'),
    ('着心取相·真实般若', '如以着心取相',
     '着心取相说五众无常是相似；不着心不取相、但为破常倒是真实般若——教舍相似修真实，名胜前功德。'),
    # —— 伍 重校 · 出生贤圣（经）——
    ('教阎浮提得须陀洹·不如演说', '“复次，憍尸迦！阎浮提中',
     '教阎浮提众生皆得须陀洹，不如为一人演说般若义劝其受持修行——般若中出生诸须陀洹。'),
    ('置五重世界·教恒河沙得初果', '“憍尸迦！置阎浮提中众生',
     '递增至十方恒河沙世界众生皆得初果，仍不如演说般若。'),
    ('教得斯陀含阿那含阿罗汉', '“复次，憍尸迦！若有善男子、善女人教',
     '教得二三果与阿罗汉亦然——般若中生诸斯陀含、阿那含、阿罗汉。'),
    ('教得辟支佛道', '“复次，憍尸迦！若善男子、善女人，教一阎浮提中',
     '教得辟支佛道亦不如演说——般若中生诸辟支佛道。'),
    ('教令发无上心', '“复次，憍尸迦！善男子、善女人教一阎浮提中众生令发',
     '教令发菩提心不如演说——般若中生初发意菩萨。'),
    ('教令住阿鞞跋致', '“复次，憍尸迦！善男子、善女人教一阎浮提中众生令住',
     '教令住不退地亦然——般若中生阿鞞跋致菩萨。'),
    ('为发意者与为近佛者说', '“复次，憍尸迦！一阎浮提中众生发意',
     '为一阎浮提发心者说，不如为一阿鞞跋致菩萨演说。'),
    ('为疾成佛者说·功德最多', '“复次，憍尸迦！若有一阎浮提',
     '众生皆得不退，不如为一疾近佛道菩萨说——功德最多。'),
    ('帝释·转转教化供养', '释提桓因白佛言：“世尊！如菩萨',
     '帝释总括：菩萨转转近菩提，应转转教六度诸法、财法二施供养——功德胜前。'),
    ('须菩提赞·菩萨生诸佛', '尔时，慧命须菩提语',
     '须菩提赞：汝为圣弟子安慰诸菩萨——菩萨中生诸佛圣众；不发心则无六度，无六度则无声闻辟支佛。'),
    ('三宝从菩萨立', '“以是故，憍尸迦！诸菩萨',
     '菩萨学六度得菩提故，三恶道断、刹利大姓乃至声闻辟支佛佛乘皆现于世。'),
    # —— 陆 福田之释（论）——
    ('贤圣从般若出', '者言：教阎浮提人',
     '教得声闻辟支佛道不如演说——诸贤圣皆从般若波罗蜜中出。'),
    ('般若是诸法实相', '般若波罗蜜是诸法实相',
     '正遍知名为佛，小不如是大菩萨乃至须陀洹——供养知实相者，是人天福德。'),
    ('二种说般若正义者', '问曰：上说凡夫法',
     '教人发无上道何故不如？——说般若正义有二种：生死肉身菩萨、法性生身菩萨；法性生身说过阿鞞跋致事。'),
    ('法性生身·近佛道者', '为是一人说法',
     '从阿鞞跋致以上至佛道，中间更有一人近佛疾欲成佛——教是人正义，其福最多。'),
    ('太子国王喻·福田深厚', '譬如供养一切十方',
     '供恒沙圣人不如供一佛；犯太子得罪过犯一切人，供国王胜供太子——福田深厚故。'),
    ('帝释白佛·须菩提赞', '尔时，帝释知是法力大故',
     '帝释白佛：转转近道应转转教化供养；须菩提赞其财法二施。'),
    ('财施与法施', '“财施”者，供养具',
     '财施是衣食等供养具；法施是教六波罗蜜等——帝释得道名圣弟子，法应劝进菩萨。'),
    ('圣众从菩萨出·教近佛道福最大', '是中说因缘：“是诸圣众',
     '圣众皆从菩萨中出：菩萨不行六度则无三乘——说般若正义教近佛道者，福德最大。'),
]
CHAIN_TOTAL = len(CHAIN)   # rail 标题用，勿硬编码

# 本卷论中两处设问升级为问卡（其余问答皆经文对话或行文内嵌）
QCARD_ANCHORS = [
    '问曰：何以不解', '问曰：上说凡夫法',
]
ROUND_GROUPS = []

# 问难（代难者质疑）：教人发无上道何故不如
NANnan = {
    '问曰：上说凡夫法',
}

# 本卷经文皆佛与帝释对话场景，无本生叙事
STORIES = []
CUES = ()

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
        rail = (f'<span class="rail" title="因缘 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{kind}{has_trans}"{chain_attr}>'
            f'{rail}<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard_html(b, chain_no=None, chain_label=None, note=''):
    """小问卡：与大问卡同族样式的细粒度问题卡（本卷问卡即链条单元，带 rail）"""
    inner = mark_inline(termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    chain_attr, rail = '', ''
    if chain_no:
        chain_attr = f' id="ch-{chain_no}"'
        rail = (f'<span class="rail" title="因缘 {chain_no}/{CHAIN_TOTAL} · {chain_label}">'
                f'<i>{chain_no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="qcard{nan} has-trans"{chain_attr}><span class="qk">{qk}</span>{rail}'
            f'{note_html}<p class="orig">{inner}</p>'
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
    assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}（本卷注释 ①–㊵ 共 40 条）'

    # —— 卷内定位：两组【经】/【论】标记（挍量法施品，两段经论交替）——
    jing_mk = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【经】']
    lun_mk  = [i for i, b in enumerate(blocks) if b['orig'].strip() == '【论】']
    assert len(jing_mk) == 2 and len(lun_mk) == 2, f'经论标记数异常: {len(jing_mk)}/{len(lun_mk)}'
    i_end = len(blocks) - 1
    assert blocks[i_end]['orig'].strip() == '大智度论卷第六十', blocks[i_end]['orig'][:30]

    chain_idx = [find(blocks, a) for _, a, _ in CHAIN]
    qcard_set = {find(blocks, a) for a in QCARD_ANCHORS}

    # 大节边界：壹/贰分界于「自受持」段，贰/叁分界于「有所得」段
    i_self  = find(blocks, '“复次，憍尸迦！若有善男子、善女人，受是')
    i_udek  = find(blocks, '“复次，憍尸迦！若善男子、善女人于')

    round_spans = []
    for gname, rounds, gend in ROUND_GROUPS:
        e = find(blocks, gend)
        starts = [find(blocks, a) for a, _, _ in rounds]
        for k, (a, lab, lead) in enumerate(rounds):
            s = starts[k]
            en = starts[k + 1] if k + 1 < len(starts) else e
            round_spans.append((s, en, gname, lab, lead, k + 1))
    round_spans.sort(key=lambda r: r[0])

    def voice_of(i, b):
        o = b['orig']
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, chain_map=None):
        chain_map = chain_map or {}
        lr = [r for r in round_spans if s <= r[0] <= e]
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        jing_next = False   # 【经】后持续为经声部，直至【论】才复位（本卷经文多段连排）
        open_stack = []  # 已开回合栈（open-stack 保证回合不嵌套，勿回退）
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
            if o.strip() == '【经】':
                H.append('<div class="divider d-jing"><span>经文</span></div>')
                jing_next = True
                continue
            if o.strip() == '【论】':
                H.append('<div class="divider d-lun"><span>论释</span></div>')
                jing_next = False
                continue
            if jing_next:
                no, lab, note = chain_map.get(i, (None, None, ''))
                if len(o) <= 60 and not no:
                    H.append(lemma_card_html(b))
                else:
                    H.append(seg_html(b, 'jing', no, lab, note))
                continue
            if o.startswith('大智度论释') or o.startswith('圣者龙树造') \
               or o.startswith('后秦龟兹国') or o.strip() == '大智度论卷第六十':
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i in qcard_set and b['orig'].startswith('问曰：'):
                no, lab, note = chain_map.get(i, (None, None, ''))
                H.append(qcard_html(b, no, lab, note))
                continue
            v = voice_of(i, b)
            no, lab, note = chain_map.get(i, (None, None, ''))
            H.append(seg_html(b, v, no, lab, note))
        while open_stack:
            H.append('</div></div>'); open_stack.pop()

    chain_map = {idx: (n + 1, lab, lead) for n, ((lab, _, lead), idx) in enumerate(zip(CHAIN, chain_idx))}
    assert len(chain_map) == CHAIN_TOTAL, '链锚点指向同一块，请检查'

    H.append(HTML_HEAD)
    H.append(MAP_HTML)
    H.append(INTRO_HTML)

    # 卷题 + 造译者行
    emit_range(0, jing_mk[0] - 1)

    SECS = [
        ('sec-1', '壹', '书经与人 · 十善初校', '经文 · 挍量法施品', jing_mk[0], i_self - 1,
         '佛以十善道为底：教一阎浮提人行十善，不如书般若经卷与他人令读诵说——校量境由四天下递增至恒河沙等世界，又及四禅五通；般若广说无漏法，出生三乘圣果。'),
        ('sec-2', '贰', '自修与演说之胜', '经文 · 挍量法施品', i_self, i_udek - 1,
         '自受持般若胜教十善禅通；正忆念之相非二非不二；为他人开示分别般若义，胜自受持——尽形寿供恒沙佛，亦不如演说其义。'),
        ('sec-3', '叁', '有所得与相似般若', '经文 · 挍量法施品', i_udek, lun_mk[0] - 1,
         '有所得者「得檀不得波罗蜜」；三轮不可得方名具足。未来世相似般若诸相——说色无常、当得十地、合集回向——云何不说相似：色性空非法，即是般若。'),
        ('sec-4', '肆', '演说之释', '论释 · 龙树', lun_mk[0], jing_mk[1] - 1,
         '龙树释胜之因缘：无漏与有漏、世间与出世四重对比；但解正忆念，如服药病愈；三段校量总括——着心取相是相似，不着心破常倒是真实。'),
        ('sec-5', '伍', '重校 · 出生贤圣', '经文 · 挍量法施品', jing_mk[1], lun_mk[1] - 1,
         '重校再起：教阎浮提众生皆得须陀洹乃至辟支佛、发心、住不退，不如为一人演说般若义——为疾近佛道者说功德最多；帝释言财法二施，须菩提赞菩萨中生诸佛。'),
        ('sec-6', '陆', '福田之释', '论释 · 龙树', lun_mk[1], i_end,
         '般若是诸法实相，正遍知名为佛；说般若正义者有生死肉身、法性生身二种菩萨；太子国王喻明福田深厚——圣众从菩萨出，教近佛道者福德最大。'),
    ]
    for sid, num, title, meta, s, e, lead in SECS:
        H.append(f'<section class="chapter" id="{sid}">'
                 f'<div class="ch-head"><span class="num">{num}</span><h2>{title}</h2>'
                 f'<span class="meta">{meta}</span></div>'
                 f'<p class="lead">{lead}</p>')
        emit_range(s, e, chain_map)
        H.append('</section>')

    H.append(OUTRO_HTML)
    chain_links = ''.join(
        f'<a class="ol-ch" href="#ch-{n+1}">{n+1}　{lab}</a>'
        for n, (lab, _, _) in enumerate(CHAIN))
    H.append(FOOT_HTML.replace('OL_CHAIN', chain_links))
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 60  # ◆ 每卷重写：当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷六十</b>（挍量法施品）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在讲什么？</h3>
    <p>本页为<b>卷六十 · 挍量法施品</b>。一句话：教一阎浮提人行十善，不如书般若经卷与他人令读诵说——<b>法施胜于世间教化</b>。校量由一阎浮提递增至恒河沙世界，层层皆然；末后更辨「相似般若」，教人演说般若正义。</p>
  </div>
  <div class="icard">
    <h3>怎么读这一卷？</h3>
    <p>本卷经文几乎全是<b>佛与帝释的校量对话</b>：「教某某得某果，得福多不？」「不如书经与人」——句式重复而基数递增，左侧编号轨即校量的阶梯。朱色「论释」是龙树的义疏，解释<b>何以胜</b>：无漏与有漏、无所得与有所得。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-jing"></i>经 · 经文</span><span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹节校量阶梯速读，看「递增—结论如一」的结构（15 分钟）→ ② 精读叁节：<b>得檀不得波罗蜜</b> 与 <b>相似般若</b> → ③ 肆节两喻：<b>服药喻</b>、<b>着心与不着心</b> → ④ 伍陆节：福田之辨——为疾近佛道者说法，功德最多。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">般若广说无漏法</div><div class="sub">十善有漏 · 般若出生贤圣</div><div class="tap">点击展开</div></div>
    <div class="back">十善道但有漏，受世间福乐还复堕苦；般若广说无漏法，须陀洹乃至辟支佛、菩萨、诸佛皆从中出——故书经与人令读诵说，胜教满阎浮提乃至恒河沙世界人行十善。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无所得是正义</div><div class="sub">得檀不得波罗蜜</div><div class="tap">点击展开</div></div>
    <div class="back">用有所得心布施：「我与、彼受、所施物」——是名得檀，不得波罗蜜；不得与者、受者、所施物（三轮体空），方名具足。无量劫有所得行六度，不如为人演说般若义。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">相似与真实</div><div class="sub">名字语言同，而心义异</div><div class="tap">点击展开</div></div>
    <div class="back">着心取相说五众无常苦无我、当得十地功德回向——是相似般若，令闻者失正道；不着心不取相、但为破常倒是真实般若。莫观色无常：色性空非法，若非法即名为般若。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="十善但有漏，不离三恶道苦；般若广说无漏法——须陀洹乃至辟支佛、诸佛皆从般若中生，以菩萨因缘故生三乘、生诸佛。"><b>问一</b>教一阎浮提人行十善，何以不如书经与人？</div>
  <div class="qz" data-a="用有所得故布施：「我与、彼受、所施物」——三轮不空但得名檀；不得与者受者所施物，方名具足檀波罗蜜。"><b>问二</b>何谓「得檀，不得波罗蜜」？</div>
  <div class="qz" data-a="说有所得般若：着心取相说五众无常苦无我、说当得初地十地、合集三世佛善本回向——名义同而心义异，能令发心者失正道。"><b>问三</b>何谓「相似般若波罗蜜」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六十一「随喜回向品」</b>　随喜福德与回向菩提：一念随喜胜于布施——般若行的方便将在下一卷展开。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 书经与人 · 十善初校</a>
  <a class="ol-sec" href="#sec-2">贰 自修与演说之胜</a>
  <a class="ol-sec" href="#sec-3">叁 有所得与相似般若</a>
  <a class="ol-sec" href="#sec-4">肆 演说之释</a>
  <a class="ol-sec" href="#sec-5">伍 重校 · 出生贤圣</a>
  <a class="ol-sec" href="#sec-6">陆 福田之释</a>
  OL_CHAIN
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/60.md 双语对勘版与 split/60.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷六十</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d60-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d60-trans')}catch(e){}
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
<title>大智度论 · 卷六十 · 对话流剧场</title>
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
.sw-q{background:var(--indigo)}.sw-jing{background:var(--bronze)}.sw-a{background:var(--cinnabar)}.sw-lun{background:#9a8f7c}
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
  <h1>大智度论<span class="vol">卷第六十</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">十善初校 — 正忆念 — 相似般若 — 重校出生贤圣 — 财法二施 — 福田</div>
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
