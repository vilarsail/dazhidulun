#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对话流剧场 · 《大智度论》卷五 教学页生成脚本

用法（无参数即可运行，在项目根目录或任意目录均可）：
    python3 study/build_5.py

数据：
    split/5.md        原文＋白话逐段对照（古文/白话均已在源文件中，本脚本不翻译）
    split/5.notes.md  ① 术语　释义……（40 条）
输出：
    study/5.html      单文件自包含教学页

卷五结构（通读 split/5.md 后手工标注）：
    章壹  摩诃萨埵释论第九——经文正文只「摩诃萨埵」四字，论以五重义展开
         （大勇心四义／破大惑／众生如海一滴之喻／《不可思议经》沤舍那对话／大事大处）；
    章贰  菩萨功德释论第十——全书典型的「经→论交替」卷：17 组【经】【论】标记，
         经文每推进短短一句（皆得陀罗尼……无数亿劫说法巧出），龙树就着一句开解一节。

语义层（CHAIN / ROUND_GROUPS / STORIES / NANnan / QCARD_ANCHORS）为手工标注，
可复审修订；机械解析、渲染、CSS、JS 与模板一致（另补 divider/v-jing 样式）。
"""
import re, os, html, sys

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE_DIR)
VOL = '5'
SRC   = os.path.join(BASE, 'split', '5.md')
NOTES = os.path.join(BASE, 'split', '5.notes.md')
OUT_PATH = os.path.join(BASE, 'study', '5.html')

# ---------------- 1. 解析正文块 ----------------
def split_qa_pairs(orig, trans):
    """把 问曰…答曰… 合写的段切成声部片段；译文按 问：/答： 对位，数量不合则全文挂各段"""
    pieces = [p for p in re.split(r'(?=(?:问曰：|答曰：))', orig) if p]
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

# ---------------- 2. 语义标注层 ◆ 卷五（通读原文后手工标注） ----------------
# 锚点规则：取段首 6–15 字，必须截在该段首个术语角标（①—㊿）之前；
# 问/答起头的段直接以 问曰：/答曰： 开头写锚点。

# —— 章壹链：摩诃萨埵名义五重（大心之义）——
CHAIN1 = [
    ('大心五义', '答曰：“摩诃”者大',
     '「摩诃」者大；「萨埵」名众生、或名勇心——首答四义连发：大勇心不退不还、多众生中上首、大慈大悲成立大乘、成就大人相。'),
    ('破大邪见·大爱慢·大我', '复次，必能说法破',
     '「大」也显在所破之惑：必能说法，破自他之大邪见、大爱慢、大我心等烦恼。'),
    ('众生如海·一滴之喻', '复次，众生如大海',
     '十方世界合为一水，众生各持一发取一渧而去，水尽而众生不尽——能尽度此无边众者，名摩诃萨埵。'),
    ('《不可思议经》证', '如《不可思议经》中',
     '沤舍那答须达那：不为一人、百千、阿由他……乃至不可说不可说众生发心——大心无量，方是菩萨实道（长排比观其「无尽」之意即可）。'),
    ('大事·大处', '以是诸菩萨生大愿',
     '收束：生大愿、欲得大事、欲至大处；《般若经》中摩诃萨埵相，佛与舍利弗等诸大弟子各各说之。'),
]

# —— 章贰链：菩萨功德十九目（每段经文一目）——
CHAIN2 = [
    ('陀罗尼：能持能遮', '答曰：“陀罗尼”，秦言能持',
     '能持者集善不散如完器盛水，能遮者恶不生如父护子；下分闻持、分别知、入音声等五百门。'),
    ('三三昧：空无作无相', '“诸三昧”者',
     '三三昧两解互陈；独称之故：思惟近涅槃、心不高不下平等不动——是诸禅定中的三解脱门。'),
    ('行空无相无作：实相', '“行空、无相、无作”者',
     '重辨：前说三昧之名，今说其相——能行此三者，名得实相三昧。'),
    ('已得等忍：二等二忍', '“已得等忍”者',
     '等有众生等、法等，忍有众生忍、法忍；极处曰无生忍，是助佛道初门。'),
    ('无碍陀罗尼：最大重说', '答曰：无碍陀罗尼最大故',
     '如三昧中三昧王、如人中之王——小陀罗尼余人亦有，无碍陀罗尼唯大菩萨独有，是说法教化之根本。'),
    ('五通：一一释相', '如意、天眼、天耳',
     '如意有能到、转变、圣如意三种；天眼有三种天，天耳、宿命、他心各释其相与修得。'),
    ('言必信受：不绮语报', '天、人、龙、阿修罗等',
     '天人龙阿修罗皆信受其语，是生生不绮语之报；绮语者虽实语人亦不信——饿鬼火口偈为证。'),
    ('无复懈怠', '懈怠法，破在家人',
     '懈怠是在家人的大失大贼，破财利福利；亦破出家人生天乐、涅槃乐。'),
    ('已舍利养、名闻', '是利养法如贼',
     '天雹伤五谷、毛绳断肤截骨——利养坏功德本；栴檀林中但取其叶，提婆达多为利养自没。'),
    ('说法无所悕望', '大慈怜愍，为众说法',
     '不为衣食名声势力故说——大慈悲、心清净、得无生法忍故；大云雷雨四喻叹真法师。'),
    ('度甚深法忍', '云何“甚深法”',
     '甚深法四重：十二因缘、永离六十二见、三解脱门、诸法实相不可破不可动；热气水精喻明「度」义。'),
    ('得无畏力：四无所畏', '诸菩萨四无所畏',
     '无畏有二种：菩萨无畏与佛无畏——闻能持、知根欲、不见难问、巧断疑，四者具足于众说法无所畏。'),
    ('过诸魔事：四魔', '魔有四种',
     '烦恼、阴、死、他化自在天子四魔各配有对治；更彻底者：除诸法实相，余残一切法尽名为魔——魔军十支偈。'),
    ('业障悉得解脱', '一切恶业得解脱',
     '三障中业力最大：百千万劫不失不坏，诸佛如须弥山王尚不能转——业力偈：「直至无失时，如星流趣月」。'),
    ('巧说因缘法', '十二因缘生法',
     '十二支配三世、摄烦恼业苦三事展转互为因缘；观实相还灭，为人演说不着邪见，是名为「巧」。'),
    ('阿僧祇劫·大誓愿', '“阿僧祇”义',
     '劫量：石山百年一拂、大城芥子百年一取，尽而劫犹未尽；愿名大心要誓——必度一切众生、断诸结使、成菩提。'),
    ('颜色和悦·常先问讯', '瞋恚本拔故',
     '瞋恚本拔、嫉妒除、常修慈悲喜、断四种邪语——果报是颜色和悦、所语不粗。'),
    ('于大众中得无所畏', '大德故，坚实功德',
     '内智德厚、外以法言，如妙金刚中外力具足；少德处高座者，如豺见师子窜伏不敢出。'),
    ('无数亿劫说法巧出', '不放逸等诸善根',
     '无量劫集功德智慧，闻义得三种解；「出」字之辩：善论议众中说法难——能于难中脱颖，如日月光明映夺诸天。'),
]

CHAIN_TOTAL = len(CHAIN1) + len(CHAIN2)

# 章贰小节 → 链归属（侧栏分组用：sub id, 小节题, CHAIN2 起止下标[起,止)）
SUB_CHAIN_GROUPS = [
    ('sub-tml',     '总持 · 陀罗尼',              0, 1),
    ('sub-sanmei',  '三昧 · 三解脱门',            1, 3),
    ('sub-dengren', '等忍 · 二种平等',            3, 4),
    ('sub-wutong',  '无碍总持 · 五神通',          4, 6),
    ('sub-kouye',   '口业 · 懈怠 · 利养 · 无悕望', 6, 10),
    ('sub-deep',    '深法 · 无畏 · 魔事 · 业障',  10, 14),
    ('sub-yinuan',  '因缘 · 誓愿',                14, 16),
    ('sub-fengyi',  '威仪 · 巧说',                16, 19),
]

# 嵌套辩诤回合（真正的多轮攻防；孤立问答一律保持问卡）
ROUND_GROUPS = [
    ('不瞋不喜之辩', [
        ('问曰：菩萨诸漏未尽', '漏未尽，何能久忍恶骂？',
         '答：陀罗尼力故；复以思惟除遣——耳根不执、骂声直过、语声无定、诸法性空如梦如化。'),
        ('问曰：已知菩萨种种不瞋因缘', '实赞实供，何以亦不喜？',
         '答：赞叹供养皆无常；所叹是功德非叹我；彼自求果报；应喜者唯佛一人——功德满故。'),
    ], '复有名寂灭陀罗尼'),
    ('等观之辩', [
        ('问曰：慈悲力故', '等观众生，岂非颠倒？',
         '难者：牛相牛中住、马相马中住——善恶人畜各住其相，云何一等观？答：诸相非实，汝难非也；「八不偈」：不生不灭，不断不常，不一不异，不去不来。'),
    ], '云何名法等忍'),
    ('天眼之辩', [
        ('问曰：是诸菩萨功德', '何故赞小天眼不赞佛眼？',
         '答：天有三种——假号天、生天、清净天；此赞清净天所修天眼：阿罗汉用心见量有限，佛与法身菩萨所得非凡夫所共。'),
    ], '云何名天耳通'),
]

# 他宗问难（非论主设问，虚线边 + 问难签）
NANnan = {
    '问曰：菩萨诸漏未尽',     # 代怀疑者问：漏未尽何能久忍
    '问曰：慈悲力故',         # 质疑等观即颠倒
    '问曰：是诸菩萨功德',     # 质疑经文赞叹不当
    '问曰：如菩萨所作未办',   # 质疑未得一切智何得四无畏
}

# 故事/对话区间（起锚点，止锚点；止点允许落在段中）
STORIES = [
    ('如《不可思议经》中', '是菩萨道法甚深，我云何能尽知'),
]
CUES = ()

# 序/导言内插领读（卷五无序，留空）
PREF_LEADS = {}

# 手工升级为问卡的节内之问（回合首块之问自动升级，不在此列）
QCARD_ANCHORS = [
    '问曰：何以故以此三事次第赞菩萨摩诃萨',
    '问曰：已知次第义',
    '问曰：是陀罗尼有几种',
    '问曰：有种种禅定法',
    '问曰：前言菩萨得诸三昧',
    '问曰：云何“等”？云何“忍”？',
    '问曰：前已说诸菩萨得陀罗尼',
    '问曰：如菩萨所作未办',
    '问曰：何等为菩萨四无所畏',
    '问曰：何处说欲缚等诸结使名为魔',
    '问曰：五众、十八界、十二入',
    '问曰：何以名魔',
    '问曰：若三种障',
    '问曰：应言无数亿劫巧说法',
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

# ---------------- 4. 渲染 ----------------
def mark_inline(t):
    t = re.sub(r'^(复次，|又如|更有人言，?)', r'<span class="fu">\1</span>', t, count=1)
    t = re.sub(r'(问曰：)', r'<span class="mk mk-q">\1</span>', t)
    t = re.sub(r'(答曰：)', r'<span class="mk mk-a">\1</span>', t)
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
    vtag = VOICE[voice]
    kind = ' nan' if (voice == 'q' and b['orig'].startswith(tuple(NANnan))) else ''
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
    """小问卡：与大问卡同族样式的细粒度问题卡；他宗问难加虚线顶边与「问难」章"""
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
    assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

    # ---- 卷内定位（锚点一律截在术语角标之前）----
    i_title1 = find(blocks, '大智度初品中摩诃萨埵')           # 释论第九标题（①前截断）
    i_q1     = find(blocks, '问曰：云何名“摩诃萨埵”')         # 章壹大问
    i_a1     = find(blocks, '答曰：“摩诃”者大')               # 章壹链1
    i_sec2   = find(blocks, '大智度初品中菩萨功德释论第十')    # 章贰标题
    i_volend = find(blocks, '大智度论卷第五')
    # 章贰各经文 lemma（其前一块即【经】标记）
    i_lm_ji    = find(blocks, '皆得陀罗尼')        # 皆得陀罗尼及诸三昧，行空无相无作，已得等忍
    i_lm_wuai  = find(blocks, '得无碍陀罗尼')
    i_lm_yan   = find(blocks, '言必信受')
    i_lm_du    = find(blocks, '度甚深法忍')
    i_lm_qiao  = find(blocks, '巧说因缘法')
    i_lm_yanse = find(blocks, '颜色和悦')
    # 小节边界
    i_zhusanmei = find(blocks, '“诸三昧”者')       # 三昧节起点
    i_dengren   = find(blocks, '“已得等忍”者')     # 等忍节起点

    chain_map, n = {}, 0
    for lab, anc, lead in CHAIN1 + CHAIN2:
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
        if i in story_set: return 'story'
        if o.startswith(CUES): return 'cue'
        if '\n' in o: return 'verse'
        if o.startswith('问曰：'): return 'q'
        if o.startswith('答曰：'): return 'a'
        return 'lun'

    H = []

    def emit_range(s, e, cmap=None):
        cmap = cmap or chain_map
        lr = [r for r in round_spans if s <= r[0] <= e]
        # 回合区间必须单调不重叠——否则出现容器嵌套，直接报错
        for a, b2 in zip(lr, lr[1:]):
            assert b2[0] >= a[1], f'回合区间重叠: [{a[2]}]{a[3]} 与 [{b2[2]}]{b2[3]}'
        k = 0
        open_stack = []  # 已开启回合的 lr 索引（关闭检查针对已开回合本身，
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
            for pa, lead in PREF_LEADS.items():
                if o.startswith(pa):
                    H.append(f'<div class="leadnote">{lead}</div>')
                    break
            # —— 经→论交替（本卷 17 组）——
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
            if i in (i_title1, i_sec2):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.startswith('龙树菩萨造') or o.startswith('后秦龟兹国'):
                H.append(f'<div class="caption">{termify(html.escape(o), TERMS)}</div>')
                continue
            if o.strip() == '大智度论卷第五':
                H.append('<div class="caption">—— 大智度论卷第五 终 ——</div>')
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

    n1 = sum(len(blocks[k]['orig']) for k in range(i_a1, i_sec2))
    n2 = sum(len(blocks[k]['orig']) for k in range(i_sec2, i_volend))

    # —— 壹 释「摩诃萨埵」 ——
    q = blocks[i_q1]
    qtxt = q['orig'].replace('问曰：', '', 1)
    qtr = q['trans'] or ''
    H.append(f'''<section class="chapter" id="sec-1">
    <div class="ch-head"><span class="num">壹</span><h2>释「摩诃萨埵」· 大心之义</h2>
    <span class="meta">五重名义 · 约{n1 // 1000}千字</span></div>
    <p class="lead">经文正文至此只有四个字：「摩诃萨埵」。龙树先拆字——摩诃名大，萨埵名众生、或名勇心——再以五重义铺开「大」之所在：大勇心、破大惑、度无边众生、得大事大处。中段引《不可思议经》：那串著名的「非为一众生故发心……非为不可说不可说众生故发心」排比，正是「大心」的极限书写，读其「无尽」之意即可。</p>''')
    emit_range(i_title1, i_q1 - 1)
    H.append(f'''<div class="bigq"><span class="bq-tag">问</span><p>{termify(html.escape(qtxt), TERMS)}</p>
    <p class="trans">{html.escape(qtr)}</p></div>''')
    emit_range(i_a1, i_sec2 - 1)
    H.append('</section>')

    # —— 贰 菩萨功德：十七组经→论 ——
    H.append(f'''<section class="chapter" id="sec-2">
    <div class="ch-head"><span class="num">贰</span><h2>菩萨功德 · 十七段经文逐一开解</h2>
    <span class="meta">十七组经论 · 约{n2 // 1000}千字</span></div>
    <p class="lead">下半卷换一种节奏，也是全书最典型的释论节奏：经文每推进短短一句——「皆得陀罗尼」「悉是五通」「言必信受」——龙树就着这一句展开一整节论释。页面里的「经文／论释」分隔条共十七组：每次先读一小句经文，再看论主如何逐句拆解，你会直观看到一部释论的呼吸。左侧编号轨即这份功德清单的进度。</p>''')
    emit_range(i_sec2, i_sec2)

    SUBS = [
        ('sub-tml', '总持 · 陀罗尼', i_lm_ji - 1, i_zhusanmei - 1,
         '「皆得陀罗尼」一句引出全卷最长的义理段。陀罗尼秦言「能持」「能遮」——集善不散如完器盛水，遮恶不生如父护子；下分闻持、分别知、入音声等，略说五百门。中段「不瞋不喜之辩」两回合，是入音声陀罗尼的实战场。'),
        ('sub-sanmei', '三昧 · 三解脱门', i_zhusanmei, i_dengren - 1,
         '空无作无相三三昧独称于诸禅定之上——思惟近涅槃、心不高不下平等不动；大乘复有无量三昧，首楞严第一。末节「行空无相无作」重辨：前说其名，今说其相。'),
        ('sub-dengren', '等忍 · 二种平等', i_dengren, i_lm_wuai - 2,
         '「已得等忍」拆作二等二忍：于众生等心等爱、于诸法入不二法门。中段「等观之辩」是全卷义理高点——牛马各住其相，等观岂非颠倒？八不偈即是答案。'),
        ('sub-wutong', '无碍总持 · 五神通', i_lm_wuai - 1, i_lm_yan - 2,
         '无碍陀罗尼于诸陀罗尼中最大，如三昧中三昧王、如人中之王；五通一一释相——如意有三，天眼有三种天（附「何故赞小天眼」之辩），天耳、宿命、他心各有修相。'),
        ('sub-kouye', '口业 · 懈怠 · 利养 · 无悕望', i_lm_yan - 1, i_lm_du - 2,
         '四段短经连发：言必信受（不绮语之报，饿鬼火口偈）、无复懈怠（大失大贼）、已舍利养名闻（天雹、毛绳、栴檀林喻）、说法无所悕望（大云雷雨四喻）——说的是菩萨说法者的口业与离染。'),
        ('sub-deep', '深法 · 无畏 · 魔事 · 业障', i_lm_du - 1, i_lm_qiao - 2,
         '四段硬核义理：度甚深法忍（十二因缘、六十二见、三解脱门、水精喻）；得无畏力（菩萨四无所畏）；过诸魔事（四魔对治、魔军十支偈、除实相外尽名为魔）；一切业障解脱（业力最大，佛亦不能转）。'),
        ('sub-yinuan', '因缘 · 誓愿', i_lm_qiao - 1, i_lm_yanse - 2,
         '巧说因缘法——十二支配三世、烦恼业苦三事展转互为因缘；从阿僧祇劫已来发大誓愿——劫如石山百年一拂、大城芥子百年一取，尽而劫犹未尽。'),
        ('sub-fengyi', '威仪 · 巧说', i_lm_yanse - 1, i_volend - 1,
         '收卷三段：颜色和悦常先问讯（拔瞋恚本、断四种邪语）；于大众中得无所畏（内德外辩，三偈相赞）；无数亿劫说法巧出——「出」字何义？善论议众中说法难，能于难中脱颖而出。'),
    ]
    for sid, stitle, s, e, lead in SUBS:
        H.append(f'<div class="subsec" id="{sid}"><div class="sub-head">{stitle}</div>'
                 f'<p class="lead">{lead}</p>')
        emit_range(s, e)
        H.append('</div>')
    H.append('</section>')

    # —— 卷尾 ——
    emit_range(i_volend, len(blocks) - 1)

    H.append(OUTRO_HTML)
    g1 = ''.join(f'<a class="ol-ch" href="#ch-{i+1}">{i+1}　{lab}</a>'
                 for i, (lab, _, _) in enumerate(CHAIN1))
    parts = []
    for sid, stitle, a, b in SUB_CHAIN_GROUPS:
        parts.append(f'<a class="ol-sub" href="#{sid}">· {stitle}</a>')
        for j in range(a, b):
            lab = CHAIN2[j][0]
            parts.append(f'<a class="ol-ch" href="#ch-{len(CHAIN1)+j+1}">{len(CHAIN1)+j+1}　{lab}</a>')
    H.append(FOOT_HTML.replace('OL_C1', g1).replace('OL_SUBS', ''.join(parts)))
    html_out = ''.join(H)
    open(OUT_PATH, 'w', encoding='utf-8').write(html_out)
    n_no_trans = sum(1 for b in blocks if not b['trans'])
    print(f'OK -> {OUT_PATH}  ({len(html_out)//1024} KB, blocks={len(blocks)}, terms={len(TERMS)}, 无译文块={n_no_trans})')

# ---------------- 5. 页面模板（文案 ◆ 卷五已重写；CSS/JS 沿用模板并补 divider/v-jing） ----------------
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

ZONES = [('z0', '卷一 · 纲领'), ('z1', '卷2–34 · 初品：大乘义理大厦（你在卷五）'),
         ('z2', '卷35–70 · 般若正说：逐品释'), ('z3', '卷71–100 · 深行与付嘱')]

map_ticks = ''.join(
    f'<i class="tk {zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(VOL_TITLES, 1))
HERE = 5  # ◆ 当前卷号
map_ticks = map_ticks.replace(f'tk {zone_of(HERE)}" title="卷{HERE} ·', f'tk {zone_of(HERE)} on" title="卷{HERE} ·')
map_legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in ZONES)

MAP_HTML = f'''
<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷五</b>（摩诃萨埵·菩萨功德）</div>
  <div class="ticks">{map_ticks}</div>
  <div class="map-legend">{map_legend}<span class="you"><i class="lg z0 here"></i>当前</span></div>
</div>'''

INTRO_HTML = '''
<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>本卷在全书哪里？</h3>
    <p>《大智度论》是<b>龙树</b>为《摩诃般若波罗蜜经》所作的注释，后秦时<b>鸠摩罗什</b>译出。卷四释「菩萨」，本卷接着释<b>「摩诃萨埵」</b>——菩萨中的「大」者：大心、大愿、大人相；下半卷转入<b>「菩萨功德释论」</b>，把经首一句「皆得陀罗尼及诸三昧……」拆成一份逐项注解的菩萨功德清单。</p>
  </div>
  <div class="icard">
    <h3>本卷特色：经→论交替</h3>
    <p>页面里成对出现<b>「经文」「论释」分隔条</b>（铜色／朱色，共十七组）：铜条后是一小句经文原文，朱条后是龙树的论释。先读那一句经文，再看论主逐句拆解——这是释论文体的呼吸，也是本卷最值得直观感受的节奏。<b>问曰</b>多为龙树自设的引导之问，代怀疑者发出的<b>问难</b>以虚线边标注；<span class="fu-demo">复次</span>表示「再补一条理由」。</p>
  </div>
  <div class="icard">
    <h3>六种声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 发问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 论主述释</span><span><i class="sw sw-verse"></i>偈 · 诗体颂文</span>
      <span><i class="sw sw-story"></i>缘 · 故事叙事</span><span><i class="sw sw-cue"></i>对 · 对话引文</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。本卷偈颂极多（魔军偈、业力偈、云雷喻偈），紫色「偈」段可当韵文慢读。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 壹 摩诃萨埵（15 分钟：重点一滴之喻与沤舍那对话）→ ② 总持陀罗尼（15 分钟：重点<b>不瞋不喜之辩</b>）→ ③ 三昧与等忍（15 分钟：重点<b>等观之辩</b>八不偈）→ ④ 选读「五通」「过诸魔事」「业障解脱」（魔军偈与业力偈，20 分钟）→ ⑤ 威仪巧说速览收卷。</p>
  </div>
</div>
</details>'''

OUTRO_HTML = '''
<section class="chapter" id="sec-end">
<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 & 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">「摩诃萨埵」＝大心众生</div><div class="sub">一滴之喻 · 不为限量发心</div><div class="tap">点击展开</div></div>
    <div class="back">摩诃名大，萨埵名众生、或名勇心。菩萨不为一人、百千、阿由他……乃至不可说不可说众生发心，而尽度十方、尽供诸佛、尽净佛土——十方世界合为一水，众生各取一渧，水尽而众生不尽；有此大心，名摩诃萨埵。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">陀罗尼＝能持·能遮</div><div class="sub">完器盛水 · 慈父护子</div><div class="tap">点击展开</div></div>
    <div class="back">能持者集种种善法，持令不散不失，如完器盛水；能遮者恶不善根心生，遮令不生，如慈父持子不令堕坑。得陀罗尼者，魔王魔民无能动无能胜——如须弥山，凡人口吹不能令动。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">等观不是颠倒</div><div class="sub">牛马之辩 · 八不偈</div><div class="tap">点击展开</div></div>
    <div class="back">牛相牛中住、马相马中住——善人恶人各住其相，云何一等观？答：诸法非实善相、非实不善相，非一非异；等观正是破相之观。「不生不灭，不断不常，不一不异，不去不来；因缘生法，灭诸戏论。」</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="萨埵名众生、或名勇心。摩诃萨埵即「大心众生」：大勇心不退不还、多众生中最上首、起大慈大悲成立大乘、成就大人相——一言蔽之，不为限量众生发心，尽度十方。"><b>问一</b>「萨埵」何义？菩萨何以名「摩诃萨埵」？</div>
  <div class="qz" data-a="能持者集种种善法，持令不散不失，如完器盛水；能遮者恶不善根心生，遮令不生，若欲作恶罪持令不作——持善遮恶，是陀罗尼义。"><b>问二</b>陀罗尼的「能持」「能遮」各指什么？</div>
  <div class="qz" data-a="诸法非实善相、非实不善相，非一非异——相本不实，等观正为破相，故非颠倒。八不偈：不生不灭、不断不常、不一不异、不去不来，因缘生法灭诸戏论。"><b>问三</b>善人恶人、人及畜生各住其相，菩萨「等观」为何不是颠倒？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷六</b>　释「十喻」：如幻、如焰、如水中月、如虚空、如响、如犍闼婆城、如梦、如影、如镜中像、如化——十个譬喻，把「解了诸法」的空观变成一眼可感的图像。
</div>
</section>'''

FOOT_HTML = '''
</main>
<aside class="outline" id="outline">
  <div class="ol-head">本卷骨架</div>
  <a class="ol-sec" href="#intro">入门层</a>
  <a class="ol-sec" href="#sec-1">壹 摩诃萨埵 · 大心之义</a>
  OL_C1
  <a class="ol-sec" href="#sec-2">贰 菩萨功德 · 逐句开解</a>
  OL_SUBS
  <a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>
</aside>
</div>
<div id="tpop"></div>
<div class="credits">生成自 split/5.md 双语对勘版与 split/5.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷五（依 dialogue-theater-page skill）</div>
<script>
(function(){
  var bt=document.getElementById('btn-trans');
  function setTrans(on){document.body.classList.toggle('show-trans',on);bt.classList.toggle('on',on);
    try{localStorage.setItem('d5-trans',on?'1':'0')}catch(e){}}
  var saved=null;try{saved=localStorage.getItem('d5-trans')}catch(e){}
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
<title>大智度论 · 卷五 · 对话流剧场</title>
<style>
/* ============ 大智度论·卷五：纸面排印风 ============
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
/* ---- 经→论分隔条与经文声部（卷五：经论交替型） ---- */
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
  <h1>大智度论<span class="vol">卷第五</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">摩诃萨埵大心五义 — 陀罗尼·三昧·等忍 — 五通·四无畏 — 过诸魔事·业障解脱 — 巧说因缘·大誓愿</div>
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
