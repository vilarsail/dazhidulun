#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第八十八 · 六喻品 + 四摄品 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / lemma-card / v-jing，SEC_JING 跨节持久（build_85 先例）。
特例：block 1「◎【经】须菩提白佛言…」——经标记与经文粘连一段，拆为 d-jing divider
+ v-jing 声部渲染（build_86 换题粘连先例的变体）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/88.md')
NOTES = os.path.join(ROOT, 'split/88.notes.md')
OUT = os.path.join(ROOT, 'study/88.html')

sys.argv = ['build_88.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷二十四重推进 ----------------
# (标签, 锚点, 期望块号, 领读)
CHAIN = [
    ('住六喻行六度', '佛告须菩提：“菩萨摩诃萨住五阴', 2,
     '佛答：住五阴如梦如响如影如焰如幻如化而行六度——法无自性故无相，一相所谓无相。'),
    ('无相布施具足万行', '能如是知布施，是能具足檀波罗蜜', 3,
     '如是知布施则具足六度、三十七品、诸空三昧、五百陀罗尼乃至十八不共法，飞到东方供养诸佛。'),
    ('不住二乘果', '知须陀洹果亦不于中住', 5,
     '知一切法无相故，于须陀洹乃至辟支佛道皆不于中住——用一切种智知一切法，不与二乘共。'),
    ('无相尸罗·不作愿生', '能具足无相尸罗波罗蜜', 6,
     '住五阴六喻具足无相尸罗：不缺不破不杂不着；入菩萨位得无生法忍，虽入五道生死业报不能染污。'),
    ('化王与须扇多佛喻', '譬如化转轮圣王，虽坐卧行住', 9,
     '化转轮圣王无来去住处而能利益众生；须扇多佛化佛度生——菩萨行无相尸罗摄取一切善法。'),
    ('二忍·生忍法忍', '具足无相羼提波罗蜜', 10,
     '住二忍具足羼提：众生骂詈刀杖不生一念恶——「骂我者谁？害我者谁？」'),
    ('无生法忍何所断知', '云何为无生法忍', 12,
     '得法忍乃至不生少许不善法，是名无生法忍；断一切烦恼名断，知一切法不生名知。'),
    ('身精进·心精进', '行身精进、心精进', 15,
     '身精进起神通到十方国土供养诸佛；心精进圣无漏入八圣道分——具足无相精进波罗蜜。'),
    ('无相禅·不受味', '能具足禅波罗蜜', 18,
     '入诸禅三昧不受味不受果——不随禅定力生色无色界；不见二界，不见禅、入禅者。'),
    ('位与非位', '云何菩萨摩诃萨位？云何非位', 21,
     '一切有所得是非菩萨位，一切无所得是菩萨位；菩萨位者，诸法不可示、不可说。'),
    ('不见六喻', '不见梦、不见见梦者', 26,
     '不见梦与见梦者——六喻皆是凡夫愚人颠倒法；一切法无所有性，不生、不定。'),
    ('不着诸地', '不着故，能具足菩萨初地', 29,
     '不着色识三界诸地；不得般若而一切法入般若中，诸法入如、法性、实际故无分别。'),
    ('云雾之喻', '住五众如幻、如梦空法中', 38,
     '以空问以空答——凡夫远实相故见诸佛，如云雾远视则见、近之则无所见。'),
    ('住二空说法', '凡夫愚人得梦、得见梦者', 51,
     '换题〈四摄品〉：菩萨住毕竟空、无始空为众生说法——色是梦响影焰幻化，无阴入界可得。'),
    ('等一布施', '见乞丐者，若生是心', 58,
     '「佛是福田、禽兽非福田」是非菩萨法；等一布施得无分别报——所谓一切种智。'),
    ('空相法无与无夺', '是中谁与谁受？所施何物', 61,
     '谁与谁受？所施何物？——毕竟空中空相法无与无夺，住是诸空布施具足檀波罗蜜。'),
    ('入狱三事教化', '我以佛眼见东方如恒河沙', 62,
     '佛眼所见：恒河沙菩萨入大地狱令火灭汤冷，以神通、知他心、说法三事教化。'),
    ('四摄·财施法施', '以四事摄取众生', 68,
     '四事摄取众生：布施、爱语、利益、同事；财施教三归五戒，法施有世间出世间二种。'),
    ('菩萨与佛之辨', '菩萨摩诃萨得一切种智不', 75,
     '菩萨得一切种智时名为佛——菩萨心与佛心无有异；因世间法施得出世间法施。'),
    ('出世间法·佛十力', '云何为佛十力', 86,
     '四念处、三三昧、八背舍、九次第定、十力、四无所畏、四无碍智、十八不共法——一一名相。'),
    ('三十二相·八十随形好', '云何三十二相', 90,
     '三十二相、八十随形好，佛身成就；光明遍照三千大千世界，佛音声遍满十方。'),
    ('方便拔出·破着', '悭贪是颠倒，以布施破悭贪法', 98,
     '以布施破悭贪，复说布施果报无常实空——从布施拔出令持戒，从持戒拔出令禅定，次第拔出。'),
    ('割截不动·四家异说', '菩萨久修羼提波罗蜜故', 111,
     '割截不生异心：久修羼提血皆为乳、深修慈悲如草木、般若果报空心、法性生身如木石。'),
    ('是处非处力·度众生事办', '是十力，可度众生事办', 143,
     '佛用是处非处力定知因果，筹量十方六道可度不可度——如良医观病，可活则治。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
# 本卷问答多为龙树自设（自问自答）；唯「三恶道」「啖肉得度」二问以他人立场反证发难，标问难。
ROUND_GROUPS = [
    ('空问空答之辩', [
        ('问曰：须菩提问佛',
         '以空问以空答，云何得别异？',
         '答：凡夫远实智慧取相故见作佛；菩萨近实相见皆空——不妨于空，一念具诸善法。'),
    ], 38),
    ('无相具行之辩', [
        ('问曰：若诸法空无相，云何分别',
         '空无相云何知行檀各各具足？',
         '答：行者不自分别，而诸佛菩萨说其行檀——如入见谛，圣人亦数其所入法。'),
        ('问曰：上品中以一波罗蜜具诸波罗蜜',
         '与上品「一念具万行」何别？',
         '答：上以一念中能具诸波罗蜜，此以诸法虽空无相而能具——为异。'),
    ], 48),
    ('重问之辩', [
        ('问曰：上来已，处处说',
         '品品重问，义无异何故？',
         '答：众生着心深难解；佛灭五百年后像法众生堕着法中——怜愍未来钝根故重问。'),
    ], 103),
    ('生身化身之辩', [
        ('问曰：经中教令布施、持戒、禅定',
         '今复更说，有何差别？',
         '答：先说生身菩萨，今说变化身；先说一国土，今说无量世界。'),
    ], 105),
    ('等观之辩', [
        ('问曰：若菩萨知佛是福田、众生非福田',
         '菩萨以何力令佛与畜生等？',
         '答：般若力修毕竟空心——佛亦善法和合假名；无相中不分别是佛是畜生。'),
    ], 110),
    ('割截之辩', [
        ('问曰：菩萨身非木石',
         '众生割截，云何不生异心？',
         '答：四家异说——久修羼提血皆为乳；深修慈悲如草木；般若果报空心；法性生身如木石。'),
        ('问曰：若尔者，不应有三恶道',
         '菩萨入狱，何故仍有三恶道？',
         '答：众生倍多无量；重罪者不见菩萨——如大赦，及者得脱，不及者不蒙。'),
        ('问曰：若众生割截菩萨，或食其肉',
         '食菩萨肉应有罪，云何得度？',
         '答：菩萨本愿——啖我肉者当令得度；非以啖肉故得度，以起发慈心故。'),
    ], 120),
    ('广说之辩', [
        ('问曰：何以略说余四道',
         '何以略说余四道、广说人道？',
         '答：三恶道苦多少疑直信得度；人多三毒邪见、肉眼不见罪福——难度故多说。'),
        ('问曰：若尔者，于四事中何以多说布施',
         '四摄何以多说布施？',
         '答：布施中摄三事——财施法施教化众生，则无所不摄。'),
        ('问曰：若尔者，何以略说财施',
         '何以略说财施、广说法施？',
         '答：财施有量果报欲界系；法施无量，能与涅槃常乐——财施从法施生。'),
    ], 129),
    ('种智之辩', [
        ('问曰：经中，须菩提何以故言',
         '何故问「菩萨得一切种智不」？',
         '答：今得名为菩萨，已得名为佛；真实之言——菩萨不得，佛亦不得，第一义中无一切法。'),
    ], 133),
    ('不共法之辩', [
        ('问曰：九次第定、三十二相',
         '世间共有法，何以名「不共法」？',
         '答：灭受定但圣人得；佛相自在无量无边，轮王相福德有量有限——提婆达唯三十相。'),
    ], 138),
    ('相好重说之辩', [
        ('问曰：从初来，处处说诸法五众',
         '今经欲竟，何故品品说相好？',
         '答：佛有二身，法身为大，上来广说；今经欲讫，生身义应当说。'),
        ('问曰：“佛十力”者，若总相说则一力',
         '十力总相别相云何？',
         '答：佛实有无量智力，众生不能得、不能行故不说。'),
    ], 144),
    ('性欲之辩', [
        ('问曰：若尔者，何以不皆令作净业',
         '何不皆令作净业？',
         '答：以众生根有利、钝故。'),
        ('问曰：众生何因缘故有利、钝',
         '利钝从何因缘？',
         '答：以有种种欲力故——恶欲常入恶故钝，善欲乐道修助道法故利。'),
        ('问曰：众生何以不皆作善欲',
         '何不皆作善欲？',
         '答：佛说世间种种性——如火热性、水湿性，不应责其所以。'),
        ('问曰：恶欲即是恶性',
         '性与欲有何差别？',
         '答：性先有，欲得因缘而生；性在内欲在外、性重欲轻、性难除欲易舍。'),
    ], 159),
    ('道力之辩', [
        ('问曰：“一切到处道力”',
         '道力与天眼力何别？',
         '答：天眼但见生死时；此力未死时知、见因知果。'),
        ('问曰：声闻、辟支佛亦得涅槃',
         '二乘何以无此力？',
         '答：后三力三世遍知——如舍利弗舍人，佛以宿命力见八万劫因缘而度。'),
    ], 167),
    ('相好不定之辩', [
        ('问曰：佛智慧无量，身相亦应无量',
         '佛身何以同轮王三十二相？',
         '答：相不定，随众生所好而现——或现金色银色，或千万相、无量相。'),
    ], 174),
]

PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：若尔者，不应有三恶道', '问曰：若众生割截菩萨，或食其肉'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 175, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
pin_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').startswith('大智度论释四摄品')]
jing_glued = [i for i, b in enumerate(BLOCKS)
              if b['orig'].lstrip('◎').startswith('【经】') and len(b['orig'].lstrip('◎')) > 3]
assert jing_mk == [49] and lun_mk == [35, 92] and pin_mk == [48] and jing_glued == [1], \
    f'经论标记异常: {jing_mk}/{lun_mk}/{pin_mk}/{jing_glued}'

CHAIN_MAP = {}
for n, (lab, anchor, exp, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i == exp, f'链{n}锚点错位: {anchor} -> {i} (期望 {exp})'
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    assert isinstance(gend, int)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else gend
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = {s for s, _, _, _, _, _ in ROUND_SPANS if BLOCKS[s]['orig'].startswith('问曰：')}
assert len(QCARD) == 23, f'问卡数异常: {len(QCARD)}'
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}异常'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk + pin_mk + jing_glued for i in QCARD | set(CHAIN_MAP)), \
    '锚落在分隔条/品题上'

CAPTION = {0, 48, 174}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has = ' has-trans' if t else ''
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{has}"{attrs}>{rail}'
            f'<span class="who">{VOICE[voice]}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card(b):
    inner = bt.termify(html.escape(b['orig']), TERMS)
    t = html.escape(b['trans']) if b['trans'] else ''
    return ('<div class="lemma-card"><span class="lk">经文</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def emit_range(s, e, covered, jing=False):
    lr = [r for r in ROUND_SPANS if s <= r[0] <= e]
    assert all(b2[0] >= a[1] for a, b2 in zip(lr, lr[1:])), '回合区间重叠'
    k = 0
    jing_mode = jing
    open_stack = []
    for i in range(s, e + 1):
        b = BLOCKS[i]
        o = b['orig']
        o0 = o.lstrip('◎')
        while open_stack and lr[open_stack[-1]][1] <= i:
            H.append('</div></div>'); open_stack.pop()
        while k < len(lr) and lr[k][0] == i:
            _, _, gname, lab, lead, rno = lr[k]
            H.append(f'<div class="round"><div class="rtag"><span class="rg">{gname}</span>'
                     f'<span class="rl">回合 {rno} · {lab}</span>'
                     + (f'<em class="rn">{lead}</em>' if lead else '')
                     + '</div><div class="rbody">')
            open_stack.append(k); k += 1
        if o0 == '【经】':
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if o0 == '【论】':
            H.append('<div class="divider d-lun"><span>论释</span></div>')
            jing_mode = False; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
        if i in CAPTION:
            t = html.escape(b['trans']) if b['trans'] else ''
            H.append(f'<div class="caption">{bt.termify(html.escape(o0), TERMS)}'
                     + (f'<span class="ctrans">{t}</span>' if t else '') + '</div>')
            covered.add(i); RENDER_LOG.append((i, 'caption')); continue
        if i in QCARD:
            H.append(qcard(b)); covered.add(i); RENDER_LOG.append((i, 'qcard')); continue
        # 经标记与经文粘连一段：divider + 去前缀后的经文声部
        if o0.startswith('【经】') and len(o0) > 3:
            H.append('<div class="divider d-jing"><span>经文</span></div>')
            jing_mode = True
            no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
            t = b['trans'][3:] if b['trans'].startswith('【经】') else b['trans']
            H.append(seg_block({'orig': o0[3:], 'trans': t}, 'jing', no, lab, note))
            covered.add(i); RENDER_LOG.append((i, 'seg')); continue
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if no:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            elif len(o0) <= 60:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            covered.add(i); continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note)); RENDER_LOG.append((i, 'seg'))
        covered.add(i)
    while open_stack:
        H.append('</div></div>'); open_stack.pop()

H = []
RENDER_LOG = []

# ---------------- 章节结构 ----------------
def chat(s, e):
    return sum(len(BLOCKS[i]['orig']) for i in range(s, e + 1))

def zishu(s, e):
    n = chat(s, e)
    return f'约{n // 1000}千字' if n >= 1000 else f'约{n}字'

a1 = idx('具足无相羼提波罗蜜')
a2 = idx('能具足禅波罗蜜')
a3 = idx('知一切法如梦、如响、如焰')
a4 = idx('大智度论释四摄品第七十八')
a5 = idx('见乞丐者，若生是心')
a6 = idx('以四事摄取众生')
a7 = idx('云何为四如意足')
a8 = idx('菩萨又为天上诸天说法')
a9 = idx('何以不皆令作净业')
assert a1 == 10 and a2 == 18 and a3 == 25 and a4 == 48 and a5 == 58
assert a6 == 68 and a7 == 80 and a8 == 120 and a9 == 147

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, a3 - 1), (a3, lun_mk[0] - 1),
              (lun_mk[0], pin_mk[0] - 1), (pin_mk[0], a5 - 1), (a5, a6 - 1),
              (a6, a7 - 1), (a7, lun_mk[1] - 1), (lun_mk[1], a8 - 1),
              (a8, a9 - 1), (a9, 174)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 174
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, True, True, True, False, False, True, True, True, False, False, False]

NUMS = ['壹', '贰', '叁', '肆', '伍', '陆', '柒', '捌', '玖', '拾', '拾壹', '拾贰']
SECTIONS = [
    ('经一 · 六喻品：住六喻行六度', '经 · 六喻品 · ' + zishu(*SEC_BOUNDS[0]),
     '换题〈六喻品〉第七十七。须菩提问：无相自相空中云何具足六度、无异法中云何分别异相？'
     '佛答：住五阴如梦如响如影如焰如幻如化而行六度——法无自性故无相，布施无相、施者受者无相。'),
    ('经二 · 二忍·无生法忍·身心精进', '经 · 六喻品 · ' + zishu(*SEC_BOUNDS[1]),
     '具足无相羼提：生忍、法忍二忍——骂詈刀杖不生一念恶。无生法忍者，不生少许不善法；'
     '二乘若智若断皆是菩萨忍。身精进起神通供养诸佛，心精进摄一切善法、三转法轮。'),
    ('经三 · 无相禅与菩萨位', '经 · 六喻品 · ' + zishu(*SEC_BOUNDS[2]),
     '入诸禅三昧不受味、不受果——不随禅定力生色无色界。过二乘地者善学诸空、无法可住；'
     '一切有所得是非菩萨位，一切无所得是菩萨位——菩萨位者，诸法不可示、不可说。'),
    ('经四 · 不见六喻·不着诸地', '经 · 六喻品 · ' + zishu(*SEC_BOUNDS[3]),
     '行般若时不见梦、不见见梦者——六喻皆是凡夫愚人颠倒法。不着色识三界诸地，'
     '不得般若而一切法入般若中，无二无别；末归于「以无相法应学般若波罗蜜」。'),
    ('论一 · 空问空答与云雾之喻', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[4]),
     '以空问、以空答，云何得别？——凡夫远实相故见诸佛，如云雾远视则见、近之则无所见。'
     '报得无漏波罗蜜转身自然而得；末辨与上品「一念具万行」的差别。'),
    ('经五 · 四摄品：住二空分别说法', '经 · 四摄品 · ' + zishu(*SEC_BOUNDS[5]),
     '换题〈四摄品〉第七十八。菩萨住毕竟空、无始空为众生说法：从悭贪中拔出教行布施，'
     '从福报中拔出教令持戒，乃至安置无余涅槃——希有难及，声闻辟支佛所不能报。'),
    ('经六 · 等一布施与佛眼所见', '经 · 四摄品 · ' + zishu(*SEC_BOUNDS[6]),
     '「佛是福田、禽兽非福田」是非菩萨法；等一布施得无分别报。佛眼所见：恒河沙菩萨'
     '入大地狱令火灭汤冷、为畜生割身饲众、除饿鬼饥渴、示现火烧宫殿警诸天贪着。'),
    ('经七 · 四摄：财施与法施', '经 · 四摄品 · ' + zishu(*SEC_BOUNDS[7]),
     '四事摄取众生：布施、爱语、利益、同事。财施以宝物饮食乃至己身给施，教三归五戒'
     '乃至菩提；法施二种——世间法施与出世间法施，因世间法施得出世间法施。'),
    ('经八 · 出世间法名相', '经 · 四摄品 · ' + zishu(*SEC_BOUNDS[8]),
     '四念处、四正勤、四如意足、五根五力七觉分、三三昧、八背舍、九次第定、佛十力、'
     '四无所畏、四无碍智、十八不共法、三十二相——一一列举；生身相好是圣无漏法果报。'),
    ('论二 · 重问与方便拔出·等观割截', '论释 · 六回合 · ' + zishu(*SEC_BOUNDS[9]),
     '品品重问何故？——佛灭五百年后众生着法，怜愍未来钝根故。方便拔出如阶梯：以布施'
     '破悭贪、复说布施果报无常；等观佛与畜生；割截不动四家异说；食肉得度由本愿慈心。'),
    ('论三 · 二施广略与十力', '论释 · 五回合 · ' + zishu(*SEC_BOUNDS[10]),
     '何以广说人道？——人多三毒邪见、肉眼不见罪福，难度故多说。财施有量、法施无量；'
     '菩萨不得、佛亦不得，第一义中无一切法；十力筹量可度不可度——如良医观病，可活则治。'),
    ('论四 · 性与欲·道力·相好', '论释 · 五回合 · ' + zishu(*SEC_BOUNDS[11]),
     '性与欲之辩：性在内欲在外、性重欲轻、性难除欲易舍。天眼但见生死时，道力见因知果；'
     '佛相不定随众生所好而现——或现金色银色，或千万相、无量相。'),
]
SECTIONS = [(NUMS[k], t, m, l) for k, (t, m, l) in enumerate(SECTIONS)]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷八十八 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第八十八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">六喻品 — 住梦响影焰幻化行六度 — 二忍 — 无所得是菩萨位 — 四摄品 — 等一布施 — 十力与相好</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷八十八：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 88
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷八十八</b>（六喻品 · 四摄品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷含两品：〈六喻品〉——住五阴<b>如梦、如响、如影、如焰、如幻、如化</b>而行六度，无相中具足万行；〈四摄品〉——菩萨住毕竟空、无始空而<b>分别说法、四事摄众生</b>。全卷眼目：<b>一切有所得是非菩萨位，一切无所得是菩萨位</b>。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>本卷两度换题，经论交替四段：分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>推进。左侧<b>节点轨</b>标出全卷二十四重推进，紫签<b>回合</b>标出论中二十三场攻防。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／反诘</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一至经三「六喻行六度·二忍·菩萨位」（25 分钟）→ ② 论一「云雾之喻」（10 分钟）→ ③ 经五至经七「住二空说法·等一布施·佛眼所见」（20 分钟）→ ④ 论二「方便拔出·割截之辩」（20 分钟）→ ⑤ 论四「性与欲·相好不定」（15 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">住六喻而行六度</div><div class="sub">梦响影焰幻化 · 无相</div><div class="tap">点击展开</div></div>
    <div class="back">五阴如梦如响如影如焰如幻如化——法无自性故无相，一相所谓无相。住是中行六度，则布施无相、施者受者无相；无相法不能得无相法，四句求「得」皆不可得。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">无所得是菩萨位</div><div class="sub">有所得非位 · 位不可示说</div><div class="tap">点击展开</div></div>
    <div class="back">一切有所得是非菩萨位，一切无所得是菩萨位；菩萨位者，诸法不可示、不可说。不入位中尚不随禅定力受生，何况住淫怒痴起罪业——但住如幻法中饶益众生。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">等观佛与畜生</div><div class="sub">毕竟空法门 · 分别法门</div><div class="tap">点击展开</div></div>
    <div class="back">菩萨有二法门：毕竟空法门得等观——佛亦善法和合假名，无相中不分别是佛是畜生；分别法门则罗汉辟支佛尚不及佛。为不轻众生、怜愍布施故，教不分别。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="住五阴如梦响影焰幻化——法无自性故无相；以无相心行布施，不见谁施谁受所施何物，不妨于空而具足六度乃至十八不共法，如云雾远视则见、近之则无所见。"><b>问一</b>无相法中云何具足六波罗蜜？佛怎么答？</div>
  <div class="qz" data-a="凡夫颠倒心着梦、得梦、见梦者；菩萨不见梦、不见见梦者——六喻皆是凡夫愚人颠倒法，一切法无所有性、不生不定，故不见能所二边。"><b>问二</b>「不见梦、不见见梦者」是什么意思？</div>
  <div class="qz" data-a="答曰相不定，随众生所好而现：不贵金色者不现金色；长指网缦或以为罗刹水鸟相——如弥帝隶力利菩萨手网缦被父刀割；随可度众生处生则为现相。"><b>问三</b>佛身何以与转轮圣王同有三十二相？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷八十九</b>　〈四摄品〉之余与〈实际品〉。四摄之余义与「实际」之深辨——下一卷见。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd88-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/88.md 双语对勘版与 split/88.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷八十八</div>',
              FOOT, count=1, flags=re.S)

# ---------------- 组装 ----------------
H.clear()
covered = set()
H.append(HEAD)
H.append(MAP)
H.append(INTRO)

for k, (num, title, meta, lead) in enumerate(SECTIONS):
    s, e = SEC_BOUNDS[k]
    H.append(f'''<section class="chapter" id="sec-{k}">
<div class="ch-head"><span class="num">{num}</span><h2>{title}</h2><span class="meta">{meta}</span></div>
<p class="lead">{lead}</p>''')
    emit_range(s, e, covered, jing=SEC_JING[k])
    H.append('</section>')

H.append(f'<section class="chapter" id="sec-end">{OUTRO}</section>')

ol = ['<a class="ol-sec" href="#intro">入门层</a>']
for k, (num, title, _, _) in enumerate(SECTIONS):
    short = title.split(' · ')[-1]
    ol.append(f'<a class="ol-sec" href="#sec-{k}">{num} {short}</a>')
for n, (lab, _, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(175)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(175)), '有段落未落盘'
assert covered == set(range(175)), f'段落覆盖异常: 缺 {sorted(set(range(175)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
