#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷十六 教学页生成脚本

用法（在项目根目录运行，参数可选）：
    python3 study/build_16.py split/16.md split/16.notes.md study/16.html

数据：
    split/16.md        原文＋白话逐段对照
    split/16.notes.md  ① 术语　释义……（40 条）
输出：
    study/16.html      单文件自包含教学页（一卷一页）

卷十六结构（通读 split/16.md 后手工标注）：
    章壹  精进相 · 罗刹粘身——五事精进相、身心不息；罗刹粘身「我心终不为汝息」；
          心数法、五根五力四正勤诸门摄精进
    章贰  波罗蜜之辩——四连问：名何精进／应说波罗蜜何以说一切善法精进／
          已入一切善法精进中／何以独名菩萨精进为波罗蜜；复次六目申明波罗蜜义
          （无大慈大悲、不休不息、众药和合、不为财利、大悲为首、实相为首）
    章叁  观五道苦 · 兴大悲心——实相无为无作何以精进为首（本卷第一大难）；
          菩萨天眼观三界五道轮转、畜生百千业相，生大悲心当勤精进
    章肆  饿鬼与八大地狱——饿鬼诸苦、八热八寒十六小地狱一一对应宿业；
          菩萨见已兴发大哀增益精进
    章伍  精进遍六度——世世勤修给施、持戒、忍辱、禅定、求法供养法师
    章陆  身精进与心精进——精进满足（生身法性身）、身口精进、种三福入海求宝；
          鹿王本生（人头鹿偈）、爱法梵志剥皮血书、野雉救火以死为期
    章柒  心无厌足 · 众生无尽——无厌足之难（穿井喻）、戒檀相违之难（舍身饲虎、
          世俗般若太子破梵志、出世间般若）、寂灭精进与然灯授记

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan）为手工标注，可复审修订。
机械解析、渲染、CSS、JS 与 skill 模板一致；仅 voice_of 中把「故事区间内的
多行偈颂」仍按偈声部渲染（人头鹿偈、爱法偈不入「缘」声部）。
标注取舍（宁保守）：太子破梵志之问难与叙事首段（「或时行世俗般若」起）
保留「论」声部，仅自「太子知已还宫」起标「缘」；饿虎舍身一节过短不入故事区。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '16'
SRC   = os.path.join(BASE, 'split', '16.md')
NOTES = os.path.join(BASE, 'split', '16.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '16.html')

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

# ---------------- 2. 语义标注层 ◆ 卷十六（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前。

# —— 章壹链：精进相（4 目）——
CHAIN1 = [
    ('精进五相', '答曰：于事必能',
     '于事必能、起发无难、志意坚强、心无疲惓、所作究竟——五事为精进相；佛所说者，身心不息。'),
    ('罗刹粘身：心不息', '譬如释迦牟尼佛，先世',
     '佛前世作贾客主，五事被罗刹粘系而「我心终不为汝息」——初夜中夜后夜诵经坐禅，身心不懈。'),
    ('心数法', '是精进，名心数法',
     '精进是心数法，勤行不住相；随心行、共心生，或有觉有观、或无觉无观——如阿毗昙广说。'),
    ('诸门摄精进', '于一切善法中，勤修不懈',
     '五根名精进根、增长名力、开悟名觉、到涅槃城名正精进；四念处分、四正勤门、四如意足——六度中名精进波罗蜜。'),
]

# —— 章贰链：波罗蜜义（6 目）——
CHAIN2 = [
    ('无大慈大悲故非波罗蜜', '复次，是人无大慈',
     '世间人及声闻辟支佛无大慈大悲、弃舍众生，不求十力四无所畏十八不共法——精进不名波罗蜜。'),
    ('不休不息，一心求佛道', '复次，菩萨精进，不休、不息',
     '如好施菩萨抒大海水求如意珠，筋骨枯尽终不懈废——难为能为，是菩萨精进波罗蜜。'),
    ('以精进为首行五度', '复次，菩萨以精进力为首',
     '如众药和合能治重病；但行精进不能行五波罗蜜，不名菩萨精进波罗蜜。'),
    ('不为财利，但为佛道', '复次，菩萨精进，不为财利',
     '不为富贵力势、不为自己、不为生天与涅槃，但为佛道利益众生。'),
    ('大悲为首', '复次，菩萨精进，修行一切善法',
     '如慈父唯有一子得重病，一心求药救疗——菩萨精进以慈为首，救疗一切心无暂舍。'),
    ('实相智慧为首', '复次，菩萨精进，以实相智慧为首',
     '以实相智慧为首行六波罗蜜，是名菩萨精进波罗蜜——引出「无为无作何以有为为首」之难。'),
]

# —— 章叁链：观五道苦（5 目）——
CHAIN3 = [
    ('实相为首，无作而作', '问曰：诸法实相无为无作',
     '虽知实相无为无作，以本愿大悲欲度众生故，于无作中以精进力度脱一切；实相无一无二，何得言与精进相异。'),
    ('观三界众生各失所乐', '复次，尔时菩萨观三界',
     '无色界天乐定命尽堕禽兽、色界从净处堕还受淫欲、欲界着五欲还堕地狱——人亦苦多乐少。'),
    ('见畜生受苦', '见诸畜生，受诸苦恼',
     '系缚鞭杖故受象马牛羊；淫欲重受百千鸟类；瞋恚多受毒蛇；愚痴多受蚓蛾蜣螂——业相历然。'),
    ('观众生轮转五道', '菩萨得天眼，观众生轮转',
     '天中死人中生、地狱死还生天……五道三界、四生四洲、诸天层层轮转，如旋火轮无有出期。'),
    ('生大悲心，当勤精进', '菩萨见是已，生大悲心',
     '「虽与世乐，乐极则苦；当以佛道涅槃常乐益于一切」——当勤大精进，得实智慧以余波罗蜜助成。'),
]

# —— 章肆链：饿鬼与八大地狱（4 目）——
CHAIN4 = [
    ('饿鬼诸苦', '见饿鬼中饥渴故',
     '两眼陷、毛发长，护水鬼以铁杖逆打、雨化为炭；食屎尿、饮产血、自破头取脑——恶口之报。'),
    ('八大地狱历历', '见八大地狱，苦毒万端',
     '等活互割还活、黑绳量度斫截、众合两山铁轮、叫唤铁屋、热狱铜镬烹煮、阿鼻剥皮钉身——一一对应宿业。'),
    ('十六小地狱眷属', '如是等种种八大地狱',
     '八炎火（炭坑沸屎烧林剑林刀道铁刺咸河铜橛）、八寒冰（頞浮陀至摩诃波头摩）——各配破戒烧林邪淫等业。'),
    ('见已思惟：断众生苦', '菩萨见此，如是思惟',
     '苦业因缘皆无明烦恼所作——「我当精进勤修六度，断除众生五道中苦」；如见父母幽闭囹圄，方便求救心不暂舍。'),
]

# —— 章伍链：精进遍六度（6 目）——
CHAIN5 = [
    ('世世勤修给施', '复次，菩萨精进，世世勤修',
     '生生世世求诸财宝给施众生心无懈废；自有财物能尽施与。'),
    ('精进持戒', '复次，精进持戒',
     '大戒小戒一切能持、不毁不犯；细如毛发有违失即时发露，初不覆藏。'),
    ('勤修忍辱', '复次，勤修忍辱',
     '打骂毁辱与恭敬供养一切能忍、不受不着；于深法中心不没、不疑悔。'),
    ('专修禅定', '复次，专精一心',
     '修诸禅定得五神通、四等心、胜处背舍十一切处，及诸菩萨见佛三昧。'),
    ('精进求法', '复次，菩萨精进求法',
     '供养法师不惜身命；初中后夜诵读问答、筹量分别、选择同异，求其实相——心不没不退。'),
    ('余人不名波罗蜜', '复次，菩萨精进，名为精进波罗蜜',
     '唯菩萨精进名波罗蜜，余人精进但名精进——下起「精进满足」之问。'),
]

# —— 章陆链：身精进与心精进（6 目）——
CHAIN6 = [
    ('精进满足：生身法性身', '问曰：云何为“精进满足',
     '菩萨生身、法性身能具功德，是为精进波罗蜜满足。'),
    ('身精进：从身力出', '问曰：精进是心数法',
     '精进虽是心数法、从身力出故名身精进——如手布施、口诵法言，是身口精进。'),
    ('身心精进分判', '复次，行布施、持戒',
     '施戒是身精进，忍定慧是心精进；外事勤修为身、内自专精为心；粗为身、细为心。'),
    ('求财给施：身精进', '复次，菩萨初发心时',
     '种三福因缘，发大悲「给足于财令其充满」——入海求宝、登山求药、作萨陀婆冒涉险道。'),
    ('难为能为：三大本生', '如是等种种宿世所行',
     '鹿王代孕鹿赴死（人头鹿偈）、爱法梵志剥皮为纸血书一偈、野雉救火以死为期——一日千死千生，是身精进。'),
    ('心精进：如海吞流', '于诸善法修行信乐',
     '修行信乐不生疑悔、不懈怠；从贤圣下至凡人求法无厌，如海吞流——是菩萨心精进。'),
]

# —— 章柒链：心无厌足·众生无尽（8 目）——
CHAIN7 = [
    ('穿井喻：非无水也', '答曰：菩萨精进，不可以世间',
     '穿井力少非无水，此处无水余处必有；至佛无厌、诲人不惓——故言无厌。'),
    ('众生无尽，精进无尽', '复次，菩萨精进，志愿弘旷',
     '誓度一切而众生无尽，故精进不可尽；如火相不灭终不冷——十八不共法中欲精进二事常修。'),
    ('恶中之恶，先誓愿度', '复次，菩萨未得菩萨道',
     '众生反以不善相加：赞美反毁辱、恭敬反轻慢——菩萨发誓「我得佛道，要当度此恶中之恶」；如慈母怜病子。'),
    ('难舍能舍，如须弥山', '复次，行布施波罗蜜时',
     '乞者强索两眼头脑、爱重妻子——其心不动、悭瞋不起，如须弥山四方风吹所不能动。'),
    ('遍行五波罗蜜', '复次，菩萨精进，遍行五波罗蜜',
     '新行菩萨不能一世一时遍行五度——引出「持戒与布施相违，云何遍行」之难。'),
    ('不生不灭中还行菩萨法', '复次，菩萨行精进波罗蜜',
     '观一切法非常非无常……心息无为，念本愿怜愍众生故，还行菩萨法集诸功德。'),
    ('寂灭精进与然灯授记', '如佛所说：“尔时，菩萨精进',
     '不见身、不见心，如梦所为——知一切精进虚妄而常成就不退，是名真实精进；见然灯佛布发掩泥，六波罗蜜满。'),
    ('身平等故心平等', '身精进平等故得心平等',
     '身精进平等得心平等，心平等得一切诸法平等——如是种种因缘相，名为精进波罗蜜。'),
]

CHAIN_TOTAL = len(CHAIN1)+len(CHAIN2)+len(CHAIN3)+len(CHAIN4)+len(CHAIN5)+len(CHAIN6)+len(CHAIN7)

# 嵌套辩诤回合：章贰四连问 + 章柒两难（共六回合）
ROUND_GROUPS = [
    ('波罗蜜之辩', [
        ('问曰：汝先赞精进', '名何精进？',
         '答：是一切善法中精进相——先泛说后别说。'),
        ('问曰：今说摩诃般若波罗蜜论议中', '应说波罗蜜，何以说善法精进？',
         '答：初发心菩萨于一切善法中精进，渐渐次第得精进波罗蜜。'),
        ('问曰：一切善法中精进多', '波罗蜜已入善法精进中？',
         '答：为佛道精进名波罗蜜；诸余善法中精进但名精进。'),
        ('问曰：一切善法中勤', '何以独名菩萨精进为波罗蜜？',
         '答：「波罗蜜」名到彼岸；世间人及声闻辟支佛不能具足行诸波罗蜜。'),
    ], '复次，是人无大慈'),
    ('无厌足之辩', [
        ('问曰：心无厌足，是事不然', '事办应止，何云无厌足？',
         '答：穿井力少非无水，此处无水余处必有；至佛无厌、诲人不惓——众生无尽，精进亦无尽。'),
    ], '复次，菩萨精进，志愿弘旷'),
    ('遍行五度之辩', [
        ('问曰：若行戒波罗蜜时', '戒檀相违，云何遍行五度？',
         '答：新行菩萨不能一世一时遍行；舍身饲虎但欲满檀、摈犯法比丘但欲持戒；行世俗般若则息慈悲（太子破梵志），行出世间般若则于施戒心不染着。'),
    ], '复次，菩萨行精进波罗蜜'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：一切善法中勤',           # 质疑独名菩萨精进
    '问曰：诸法实相无为无作',       # 难实相与精进相违
    '问曰：心无厌足，是事不然',     # 难无厌足之理
    '问曰：若行戒波罗蜜时',         # 难戒檀相违
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('譬如释迦牟尼佛，先世', '身心不懈，是名精进相'),   # 罗刹粘身
    ('复次，身精进者，受诸勤苦', '诸鹿得安，王得仁信'),   # 鹿王本生（人头鹿）
    ('复次，如爱法梵志', '行法者安隐'),                   # 爱法梵志剥皮血书
    ('复次，昔野火烧林', '不为火烧'),                     # 野雉救火
    ('太子知已还宫', '求名故以诳一国'),                   # 太子破梵志（熏花证诈）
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
    # 本卷注释实际 39 条（split/16.notes.md 至㊴无生法忍），按实际值断言
    assert len(TERMS) >= 39, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位 ----
    i_title   = find(blocks, '大智度论释初品中毗梨耶波罗蜜')  # 卷首标题（①前截断）
    i_volend  = find(blocks, '大智度论卷第十六')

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
            if i == i_title or o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if i == i_volend:
                H.append('<div class="caption">—— 大智度论卷第十六 终 ——</div>')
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

    # —— 壹 精进相 · 罗刹粘身 ——
    q = blocks[2]
    qtxt = q['orig'].replace('问曰：', '', 1)
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>精进相 · 罗刹粘身</h2>
    <span class="meta">四目 · 约{chars(0, 7)}千字</span></div>
    <p class="lead">开卷一问：<b>云何名精进相？</b>——于事必能、起发无难、志意坚强、心无疲惓、所作究竟。压轴是罗刹粘身的故事：四肢与头皆被粘住，「<b>我心终不为汝息</b>」——身心不息，是精进的本色。</p>''')
    emit_range(0, 1)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(q['trans'])}</p></div>''')
    emit_range(3, 6)
    H.append('</section>')

    # —— 贰 波罗蜜之辩 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>波罗蜜之辩 · 独名菩萨</h2>
    <span class="meta">四回合 + 六目 · 约{chars(7, 21)}千字</span></div>
    <p class="lead">为何一切善法中勤不名波罗蜜，偏偏<b>独名菩萨</b>？——四回合层层厘清：「波罗蜜」名到彼岸，为佛道精进方名波罗蜜。随后六重复次申其义：无大慈大悲故非、不休不息如抒海求珠、<b>众药和合</b>行五度、大悲为首如慈父救子、实相为首。</p>''')
    emit_range(7, 20)
    H.append('</section>')

    # —— 叁 观五道苦 ——
    H.append(f'''<section class="chapter" id="sec-3">
    <div class="ch-head"><span class="num">叁</span><h2>观五道苦 · 兴大悲心</h2>
    <span class="meta">五目 · 约{chars(21, 30)}千字</span></div>
    <p class="lead">实相无为无作，精进有为有作——<b>云何以实相为首？</b>答：于无作中以本愿大悲力度脱一切。接着菩萨得天眼观众生轮转：天死人生、狱死天生，如旋火轮；业相历历——系缚众生故受马牛之形、淫欲重故受鸟、瞋恚多故受毒蛇。见已生大悲：<b>当勤大精进</b>。</p>''')
    emit_range(21, 29)
    H.append('</section>')

    # —— 肆 饿鬼与八大地狱 ——
    H.append(f'''<section class="chapter" id="sec-4">
    <div class="ch-head"><span class="num">肆</span><h2>饿鬼与八大地狱</h2>
    <span class="meta">四目 · 约{chars(30, 53)}千字</span></div>
    <p class="lead">全书最长的地狱描写：饿鬼饮屎尿产血、咽喉如针孔；八大地狱——<b>等活、黑绳、众合、叫唤、大叫唤、热、大热、阿鼻</b>，外加八炎火八寒冰十六小狱，一一对应宿业（斗秤欺诳、煮生茧、熏杀穴居……）。菩萨见已「兴发大哀，增益精进」。</p>''')
    emit_range(30, 52)
    H.append('</section>')

    # —— 伍 精进遍六度 ——
    H.append(f'''<section class="chapter" id="sec-5">
    <div class="ch-head"><span class="num">伍</span><h2>精进遍六度</h2>
    <span class="meta">六目 · 约{chars(53, 59)}千字</span></div>
    <p class="lead">精进如何在余五度中起用：世世勤修给施、持戒不覆藏、忍辱不着、禅定得五神通、求法供养法师不惜身命——末一句收束：<b>唯菩萨精进名波罗蜜</b>。</p>''')
    emit_range(53, 58)
    H.append('</section>')

    # —— 陆 身精进与心精进 ——
    H.append(f'''<section class="chapter" id="sec-6">
    <div class="ch-head"><span class="num">陆</span><h2>身精进与心精进 · 鹿王本生</h2>
    <span class="meta">六目 · 约{chars(59, 79)}千字</span></div>
    <p class="lead">精进是心数法，经何以名<b>「身精进」</b>？——从身力出故。外事勤修为身、内自专精为心。三大本生压轴：<b>鹿王代孕鹿赴死</b>（王偈「我实是畜兽，名曰人头鹿」）、爱法梵志剥皮为纸血书一偈、野雉救火以死为期——菩萨为诸众生，一日之中千死千生。</p>''')
    emit_range(59, 78)
    H.append('</section>')

    # —— 柒 心无厌足 · 众生无尽 ——
    H.append(f'''<section class="chapter" id="sec-7">
    <div class="ch-head"><span class="num">柒</span><h2>心无厌足 · 众生无尽</h2>
    <span class="meta">八目 · 约{chars(79, 99)}千字</span></div>
    <p class="lead">「心无厌足，是事不然」——事办应止，何云无厌？答：<b>穿井力少非无水</b>；众生无尽，精进无尽，虽得至佛不应休息。继以两难收卷：众生反以不善相加，菩萨誓度「恶中之恶」；戒檀相违，云何遍行五度？——<b>知精进虚妄而常成就不退，是名真实精进</b>。</p>''')
    emit_range(79, 98)
    H.append('</section>')

    H.append(OUTRO_HTML)
    def chain_links(chains, offset):
        return ''.join(f'<a class="ol-ch" href="#ch-{offset+i+1}">{offset+i+1}　{lab}</a>'
                       for i, (lab, _, _) in enumerate(chains))
    off = 0
    sec_links = '<a class="ol-sec" href="#intro">入门层</a>'
    for sid, stitle, chs in [('sec-1', '壹 精进相·罗刹粘身', CHAIN1), ('sec-2', '贰 波罗蜜之辩', CHAIN2),
                             ('sec-3', '叁 观五道苦', CHAIN3), ('sec-4', '肆 饿鬼与八大地狱', CHAIN4),
                             ('sec-5', '伍 精进遍六度', CHAIN5), ('sec-6', '陆 身心精进·鹿王本生', CHAIN6),
                             ('sec-7', '柒 心无厌足·众生无尽', CHAIN7)]:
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

# ---------------- 5. 页面模板（文案 ◆ 卷十六已重写；CSS/JS 沿用模板） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷十六）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 16  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷十六</b>（毗梨耶·精进续）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>卷十五末问「精进何以居第四」，本卷正面作答并<b>通释精进波罗蜜</b>：先立精进相（身心不息），再辨「波罗蜜」何以独名菩萨，继以观五道苦兴大悲、精进遍六度，末辨<b>身精进与心精进</b>——「知精进虚妄而常成就不退，是名真实精进」。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：五道之苦与本生</h3>
    <p>观五道是全书少有的长篇：畜生百千业相、饿鬼饮血食屎、<b>八大地狱与十六小狱</b>一一对应宿业——菩萨见已「兴发大哀，增益精进」。鹿王本生<b>「人头鹿」</b>偈、野雉救火、爱法梵志剥皮血书，皆是全书名篇。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷故事与偈颂都多：罗刹粘身、鹿王七宝色、野雉救火——苔色「缘」段与紫色「偈」段宜换换心情。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹贰通读并精读罗刹粘身（20 分钟）→ ② 叁五道苦选读畜生与轮转（10 分钟）→ ③ 肆地狱选读饿鬼与阿鼻（15 分钟）→ ④ 陆鹿王本生精读（15 分钟）→ ⑤ 柒众生无尽（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">波罗蜜者，到彼岸</div><div class="sub">独名菩萨精进</div><div class="tap">点击展开</div></div>
    <div class="back">为佛道精进名波罗蜜，余人但名精进——世间人及声闻辟支佛无大慈大悲、弃舍众生，不能具足行诸波罗蜜。菩萨以精进力为首行五波罗蜜，如众药和合能治重病。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">一日千死千生</div><div class="sub">人头鹿 · 野雉 · 爱法梵志</div><div class="tap">点击展开</div></div>
    <div class="back">鹿王代孕鹿赴死，王偈「我实是畜兽，名曰人头鹿；汝虽是鹿身，名为鹿头人」——人以慈惠故为人，非以形。野雉救火「以死为期」，爱法梵志剥皮为纸血书一偈：难为能为，是为身精进。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">众生无尽，精进无尽</div><div class="sub">知其虚妄而常成就</div><div class="tap">点击展开</div></div>
    <div class="back">「事办应止」是凡夫见：虽得至佛，众生未尽不应休息——十八不共法中欲精进二事常修。知一切精进皆是虚妄（如梦所为），而常成就不退，是名菩萨真实精进；见然灯佛布发掩泥，六波罗蜜满。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="「波罗蜜」名到彼岸：世人及声闻辟支佛不能具足行诸波罗蜜、无大慈大悲弃舍众生；唯菩萨不休不息一心求佛道、以精进力为首行五波罗蜜，故独名精进波罗蜜。"><b>问一</b>何以独名菩萨的精进为「波罗蜜」？</div>
  <div class="qz" data-a="王自愧长人头而行畜事，赞鹿王虽鹿身而有慈惠——「若能有慈惠，虽兽实是人」；人之所以为人，在理与慈，不在形。王遂誓不食一切肉，以无畏施鹿群。"><b>问二</b>「我实是畜兽，名曰人头鹿」这个偈说什么？</div>
  <div class="qz" data-a="穿井力少则不能得水，非无水也；此处无水余处必有。菩萨必求至佛，至佛无厌、诲人不惓；众生无尽故精进不可尽——如火焰不灭终不冷，未入灭度终不休息。"><b>问三</b>「心无厌足」何以为合理？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷十七</b>　禅波罗蜜——经一句「不乱不味故，应具足禅波罗蜜」贯穿全卷：魔王三女不能动、呵五欲各设故事、除五盖行五法入四禅四无色；一角仙人本生示细滑欲之能坏仙人，增上慢比丘示取定相之患。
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
<div class="credits">生成自 split/16.md 双语对勘版与 split/16.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷十六（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d16-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d16-trans')}catch(e){}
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
<title>大智度论 · 卷十六 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷十六：纸面排印风 ============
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
  <h1>大智度论<span class="vol">卷第十六</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">精进五相 — 罗刹粘身 — 独名菩萨 — 五道轮转 — 八大地狱 — 鹿王本生 — 众生无尽</div>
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
