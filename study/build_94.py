#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十四 · 毕定品第八十三之余 + 四谛品第八十四 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
结构先例：build_85（品题 caption、SEC_JING 跨节持久经声部）、build_93（chain 优先于 lemma）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/94.md')
NOTES = os.path.join(ROOT, 'split/94.notes.md')
OUT = os.path.join(ROOT, 'study/94.html')

sys.argv = ['build_94.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷四十七重推进 ----------------
CHAIN = [
    ('经·白净法起方便', '“世尊！菩萨摩诃萨住何等白净法',
     '菩萨用般若波罗蜜起方便力饶益众生而不受染污——着者、着法、着处三皆不可得，是名不可得空。'),
    ('经·住空起神通', '须菩提白佛言：“世尊！云何菩萨摩诃萨行般若',
     '云何住一切法空能起神通波罗蜜，到十方国土供养诸佛闻法种善根？'),
    ('经·国土诸佛俱空', '观是十方如恒河沙等国土皆空',
     '十方国土皆空，国土中诸佛亦性空——但假名字故；空无偏故一切法相空。'),
    ('经·天眼飞到十方', '“是菩萨用天眼通过于人眼',
     '见十方国土已飞到十方饶益众生——六度、三十七品乃至声闻辟支佛菩萨佛法。'),
    ('经·非道令入正道', '“行淫欲者，令观不净',
     '淫欲观不净、瞋恚观慈心、愚痴观十二因缘；行非道众生令入正道。'),
    ('经·鸟无翅喻', '“如是，须菩提！菩萨摩诃萨行般若',
     '菩萨离神通不能随众生意善说法——如鸟无翅不能高翔；起诸神通已随意能益。'),
    ('经·六神通度生', '“是菩萨用天眼见如恒河沙等诸国土',
     '天眼见、天耳受持、他心知心、宿命忆念、如意供养、漏尽说法——六通随应为说布施乃至涅槃。'),
    ('经·游戏神通', '“菩萨用修是神通故，随意受身',
     '修神通故随意受身苦乐不染，如佛所化人；应如是游戏神通净佛国土成就众生。'),
    ('经·一切善法是因缘', '须菩提白佛言：“世尊！何等是善法',
     '一切善法是菩萨菩提因缘——檀波罗蜜无施者受者分别，性空故；具足善法得一切种智转法轮。'),
    ('论·释幻师之问', '释曰：尔时，须菩提问',
     '须菩提问住何等圣无漏法能受此身不为畜身所染——佛答：以般若波罗蜜力成就如是方便。'),
    ('论·三法不可得', '佛此中说因缘：“是菩萨三法不可得',
     '身、所作鹿马、所用法三皆性空——空亦不着空；无所得空般若，无障碍故易得菩提。'),
    ('论·何法不入般若', '菩萨住六波罗蜜乃至十八不共法',
     '住六度乃至十八不共法，今何以但说住无所得般若？——何法不入般若中；住般若即住一切法。'),
    ('论·心伏受解', '尔时，须菩提心伏受解',
     '须菩提心伏受解；闻化身度生，今问云何住一切法空起神通——善根者陀罗尼三昧无碍解脱根本。'),
    ('论·空故能行神通', '须菩提意：般若波罗蜜性空',
     '性空般若中云何能行神通有法？——空故能行：国土空、诸佛空，神通于空中起。'),
    ('论·佛身实功德', '答曰：佛以无量阿僧祇实功德得是身',
     '佛身无量实功德所成，一足指动十方国土；菩萨世世敬爱于佛，不能疾观使空。'),
    ('论·无神通难度生', '菩萨若无神通，不能得饶益众生',
     '有神通尚不能尽令众生发心，何况无——神通波罗蜜是菩萨所行道，见善法亦不着。'),
    ('论·因中说果', '答曰：因中说果。以天眼见',
     '天眼见色，云何见善法？——因中说果：见他心智宿命智求善恶根，磨灭故见空。'),
    ('论·蝇不着火喻', '譬如蝇无处不着，唯不着火焰',
     '众生善不善法中皆着，唯独不能着般若性空火——般若相空，不着即无可著处。'),
    ('论·六通知本末', '以天眼见十方国土诸佛',
     '天耳闻法、如意现奇特、他心知所著、宿命观本末——示地狱天堂，漏尽法破着心，三乘得涅槃。'),
    ('论·白鹭取鱼喻', '譬如白鹭欲取鱼时',
     '白鹭筹量进止不失期会，终不空取；菩萨观众生本末应度因缘，诸根增利因缘具足而为说法。'),
    ('论·苦乐不染', '“苦乐不染”者，乐中不生爱',
     '乐中不生爱、苦中不生瞋，不如生死众生随处起烦恼——如是游戏神通成就众生净佛国土。'),
    ('论·戏名现变空为上行', '答曰：“戏”名如幻师种种现变',
     '神通种种现化名之为戏；三三昧中空为上行，似涅槃无所得故——于成就众生净佛土最为要用。'),
    ('论·因缘即善法', '“因缘”者，所谓一切善法',
     '从初发意行檀乃至十八不共法，无忆想分别——不着心无所分别，是菩提因缘。'),
    ('论·美食杂毒喻', '答曰：虽有小利而有大过',
     '着心布施受者恩重，虽有小利而有大过——如美食杂毒，虽有美利而自丧命。'),
    ('论·侵夺加害重罪', '复次，着心布施者，深心贪着财物',
     '贪着财物有侵夺则加害——先贪为今世，布施为后世；爱惜转深，重罪故受三恶道苦。'),
    ('论·无相解脱门', '复次，人起愚痴业，大不安隐',
     '诸佛皆说无相解脱门，无相相是为实——着虚诳相期大果报，果报少而不净终归于尽。'),
    ('论·药复作病喻', '复次，若人以着心行善法',
     '闻毕竟空即舍所行法、着空取相——失先善法又堕邪见；如重病之人，药复作病。'),
    ('论·五情心数不用', '复次，是菩萨一切五情',
     '五情心心数法中不用不行——虚诳法入实相中皆无有异；以清净智慧知之皆第一义谛。'),
    ('论·无所分别真道', '如是布施等回向，直至佛道',
     '无所分别心能行布施等——是名真菩萨道。'),
    ('经·菩萨法亦是佛法', '须菩提白佛言：“世尊！若是诸法是菩萨法',
     '换题〈四谛品〉：菩萨法亦是佛法——无碍道中行名菩萨，解脱道无闇蔽为佛；如向道得果俱圣。'),
    ('经·自相空何有差别', '须菩提白佛言：“世尊！若一切法自相空',
     '自相空法中云何有地狱饿鬼乃至佛之异？——众生不知自相空故作业：罪福无动三业。'),
    ('经·佛得五道四业不', '须菩提白佛言：“世尊！佛得',
     '佛得菩提已得五道生死不？得黑白业不？——不得；然众生不知空故往来五道。'),
    ('经·四谛平等得度', '须菩提白佛言：“世尊！用苦圣谛得度',
     '用苦谛得度？用苦智得度？——皆非；四圣谛平等故即是涅槃。'),
    ('经·通达实谛入位', '为通达实谛故',
     '如实见诸法得无所有法，见一切法空——四谛摄不摄皆空，入菩萨位住性地不堕顶。'),
    ('经·观诸法自性空', '“世尊！云何观诸法如实相',
     '观诸法空——自性空；无性相是菩提，非诸佛所作；众生不知故菩萨以方便力说法。'),
    ('论·月喻潮水', '如月十四日、十五日',
     '十四日月不能令大海潮——菩萨虽有实慧未能具足，成佛放光能动十方众生。'),
    ('论·业三种善恶', '佛可须菩提意，还以所问答须菩提',
     '众生不知自性空故起善恶业：身口意三业分善恶有漏无漏——不动业故生色无色界。'),
    ('论·黑白四业', '“黑业',  # ㉜ 嵌在引号内，取短锚（build_58 先例）
     '黑业堕地狱受苦名黑，白业诸天受乐自在，白黑业人修罗同受苦乐，无漏业破有漏拔众生。'),
    ('论·无漏非白非黑', '答曰：无漏法虽清净无垢',
     '空无相无作故无所分别不得言白；黑白相待，无漏无待——灭诸观故无白。'),
    ('论·无病不须药', '佛答：“若一切众生自知诸法自性空者',
     '众生自知性空则无所度——如无病不须药、无闇不须灯；今实不知故菩萨拔出。'),
    ('论·四谛释义', '“苦”者，受五受众身',
     '五受众身是苦本；爱等烦恼是苦集；断爱即苦灭——观过罪于八圣道为正见，如以酒发药。'),
    ('论·有余涅槃', '爱等诸烦恼灭故，名“有余涅槃',
     '以苦谛得道则牛羊亦应得道；以苦智得道离苦则无智——谛智和合故生，不得偏说。'),
    ('论·筏喻舍道谛', '答曰：初得道，知二谛是虚诳',
     '将入无余涅槃亦知道谛虚诳，以空空三昧舍离道谛如筏喻；苦灭如灯灭，不应戏论求处所。'),
    ('论·见空入菩萨位', '佛答：“若菩萨思惟筹量求诸法',
     '无有一法可得定相，见一切法皆空——四谛摄不摄皆空，观如是法空即入菩萨位。'),
    ('论·四谛药病相对', '知是四谛药病相对',
     '知四谛药病相对亦不着四谛，但观诸法如实相——知苦即舍，不取苦相不缘苦谛。'),
    ('论·自相空是中空', '答曰：是中道空。内外空等是小空',
     '十八空中何独说自相空？——内外空是小空，毕竟空甚深空，自相空是中空；理破而心不没。'),
    ('论·方便力庄严引导', '“方便力”者，菩萨得无生忍',
     '道相甚深无得无舍，妙智尚不可得何况口说——大悲深念：当成就善法三十二相引导众生。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('国土诸佛俱空之辩', [
        ('问曰：若国土空，佛亦应空',
         '国土空则佛亦空，何以别说？',
         '答：佛以无量实功德得身，一足指动十方国土；菩萨世世敬佛不能疾观使空。'),
    ], '是故不共国土合说'),
    ('见善法之辩', [
        ('问曰：天眼可见色',
         '天眼见色，云何见善法、见性空？',
         '答：因中说果——他心智宿命智求善恶根，久皆磨灭故见空；有为无自性故空。'),
    ], '譬如蝇无处不着'),
    ('游戏之辩', [
        ('问曰：菩萨神通力有所作',
         '神通有所作，何以名游戏？',
         '答：如幻师种种现变名之为戏；空三昧似涅槃无所得故为上行——于净佛土最为要用。'),
    ], '“成就众生”，如是中说'),
    ('成就众生之辩', [
        ('问曰：何必要用',
         '何必要用成就众生、净佛国土？',
         '答：佛自说因缘——不成就众生净佛国土，不得无上道；因缘不具足故。'),
    ], '问曰：菩萨若着心布施'),
    ('着心布施之辩', [
        ('问曰：菩萨若着心布施',
         '着心布施受者恩重，有何过？',
         '答：虽有小利而有大过——如美食杂毒，虽有美利而自丧命。'),
        ('问曰：何者是过',
         '着心布施，过在何处？',
         '答：不称意则恚怒、受者不感则怨嫌；悔惜所施果报不清净——皆由取相。'),
    ], '复次，着心布施者'),
    ('佛与菩萨之辩', [
        ('问曰：佛法、菩萨法，大有差别',
         '佛是一切智，须菩提何故疑问？',
         '答：色等行处是同，智慧利钝有异——入一切种智门、一念相应慧断习名佛。'),
    ], '如月十四日、十五日'),
    ('五道四业之辩', [
        ('问曰：佛先说“大利益故',
         '先说不堕五道，今何以言不得？',
         '答：取相邪见五道不得；凡夫颠倒假名有生死五道——其实如幻如梦。'),
        ('问曰：无漏业应是白',
         '无漏业清净，应是白，何言非白非黑？',
         '答：空无相无作故无所分别；黑白相待，无漏无待——灭诸观故无白。'),
    ], '须菩提复问：“若不得是四种业'),
    ('四谛释义之辩', [
        ('问曰：佛无量阿僧祇劫来',
         '十八不共法甚深，何但说苦集灭道？',
         '答：众生所畏急者无过于苦——为除苦已然后示佛道；如重病先除病。'),
    ], '复次，此中佛自说因缘'),
    ('粗问之辩', [
        ('问曰：须菩提何以作是粗问',
         '为以苦灭以智灭，何以是粗问？',
         '答：非粗问——问见四谛体故灭、为用智故灭；谛智和合故生不得偏说。'),
    ], '何以故？是苦等四法'),
    ('四谛虚诳之辩', [
        ('问曰：二谛有漏',
         '道谛无漏灭谛无为，云何皆虚诳？',
         '答：将入涅槃亦知道谛虚诳，空空三昧舍离如筏喻；苦灭如灯灭，不应求处所。'),
    ], '须菩提问佛：“何者是四谛平等'),
    ('空亦空之辩', [
        ('问曰：何以不说“空亦空观',
         '何不说空亦空观入菩萨位？',
         '答：若存空不空分别，不名一切空——行是空得入菩萨位。'),
    ], '“菩萨住是性地中，不堕顶”'),
    ('自相空之辩', [
        ('问曰：十八空中佛何以但说',
         '十八空中何独说自相空？',
         '答：内外空小、毕竟空甚深，自相空是中空——理破而心不没，能入甚深空。'),
    ], '“是菩萨得如是法'),
]

NANnan = {'问曰：若国土空，佛亦应空', '问曰：天眼可见色', '问曰：何必要用',
          '问曰：菩萨若着心布施', '问曰：何者是过', '问曰：佛先说“大利益故',
          '问曰：无漏业应是白', '问曰：佛无量阿僧祇劫来', '问曰：须菩提何以作是粗问',
          '问曰：二谛有漏', '问曰：何以不说“空亦空观', '问曰：十八空中佛何以但说'}

STORIES = []
STORY_BLOCKS = set()
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 112, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 39, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [1, 54] and lun_mk == [14, 66], f'经论标记异常: {jing_mk}/{lun_mk}'

CHAIN_MAP = {}
for n, (lab, anchor, lead) in enumerate(CHAIN, 1):
    i = idx(anchor)
    assert i not in CHAIN_MAP, f'链锚点重复: {anchor}'
    CHAIN_MAP[i] = (n, lab, lead)
assert len(CHAIN_MAP) == CHAIN_TOTAL

ROUND_SPANS = []
for gname, rounds, gend in ROUND_GROUPS:
    e = gend if isinstance(gend, int) else idx(gend)
    starts = [idx(a) for a, _, _ in rounds]
    for k, (a, lab, lead) in enumerate(rounds):
        s = starts[k]
        en = starts[k + 1] if k + 1 < len(starts) else e
        assert s < en, f'回合区间非法: {lab}'
        ROUND_SPANS.append((s, en, gname, lab, lead, k + 1))
assert all(a[0] < b[0] for a, b in zip(ROUND_SPANS, ROUND_SPANS[1:])), '回合顺序错乱'

QCARD = set()
for a, _, _ in [r for _, rs, _e in ROUND_GROUPS for r in rs]:
    i = idx(a)
    if BLOCKS[i]['orig'].lstrip('◎').startswith('问曰：'):
        QCARD.add(i)
assert len(QCARD) >= 13, f'问卡数异常: {len(QCARD)}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 53, 111}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论'}

def seg_block(b, voice, no=None, label=None, note=''):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS))
    if '\n' in b['orig']:
        inner = inner.replace('\n', '<br>')
    t = html.escape(b['trans']) if b['trans'] else ''
    has = ' has-trans' if t else ''
    nan = ' nan' if (voice == 'q' and b['orig'].lstrip('◎').startswith(tuple(NANnan))) else ''
    vtag = '问难' if nan else VOICE[voice]
    attrs = ''
    rail = ''
    if no:
        attrs = f' id="ch-{no}"'
        rail = (f'<span class="rail" title="节点 {no}/{CHAIN_TOTAL} · {label}">'
                f'<i>{no}</i></span>')
    note_html = f'<div class="leadnote">{note}</div>' if note else ''
    return (f'<div class="seg v-{voice}{nan}{has}"{attrs}>{rail}'
            f'<span class="who">{vtag}</span>'
            f'<div class="bd">{note_html}<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '')
            + '</div></div>')

def qcard(b):
    inner = bt.mark_inline(bt.termify(html.escape(b['orig']), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].lstrip('◎').startswith(tuple(NANnan)) else ''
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
    jing_first = False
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
            jing_mode = True; jing_first = True; covered.add(i); RENDER_LOG.append((i, 'divider')); continue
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
        no, lab, note = CHAIN_MAP.get(i, (None, None, ''))
        if jing_mode:
            if no:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            elif jing_first and len(o0) <= 60 and '造' not in o0[:6]:
                H.append(lemma_card(b)); RENDER_LOG.append((i, 'lemma'))
            else:
                H.append(seg_block(b, 'jing', no, lab, note)); RENDER_LOG.append((i, 'seg'))
            jing_first = False
            covered.add(i); continue
        voice = 'q' if o0.startswith('问曰：') else ('a' if o0.startswith('答曰：') else 'lun')
        H.append(seg_block(b, voice, no, lab, note))
        covered.add(i); RENDER_LOG.append((i, 'seg'))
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

s1 = idx('“世尊！菩萨但住般若波罗蜜中得')
s2 = idx('“如是，须菩提！菩萨摩诃萨行般若')
s3 = idx('须菩提白佛言：“世尊！何等是善法')
s4 = lun_mk[0]
s5 = idx('是故说：“菩萨离神通')
s6 = 53
s7 = lun_mk[1]
s8 = idx('须菩提问佛：“何者是四谛平等')
assert s1 == 3 and s2 == 9 and s3 == 13 and s4 == 14 and s5 == 34
assert s6 == 53 and s7 == 66 and s8 == 97

SEC_BOUNDS = [(0, s1 - 1), (s1, s2 - 1), (s2, s3 - 1), (s3, s4 - 1), (s4, s5 - 1),
              (s5, s6 - 1), (s6, s7 - 1), (s7, s8 - 1), (s8, 111)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 111
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
# 回合不得跨节（分节渲染会提前闭合回合）
for (s, e) in SEC_BOUNDS:
    for (rs, re_, *_rest) in ROUND_SPANS:
        assert not (rs < s <= re_ - 1 or rs <= e < re_ - 1), f'回合跨节: ({rs},{re_}) in ({s},{e})'

SEC_JING = [True, True, True, True, False, False, False, False, False]

SECTIONS = [
    ('壹', '经一 · 白净法起方便力', '经 · 毕定品之余 · ' + zishu(*SEC_BOUNDS[0]),
     '菩萨住何等白净法能起方便力而不受染污？——着者着法着处三皆不可得，是名不可得空；'
     '空中无有法若入若不入，一切法相空故。'),
    ('贰', '经二 · 住空起神通，六度饶益', '经 · ' + zishu(*SEC_BOUNDS[1]),
     '观十方国土皆空、诸佛亦性空；住神通波罗蜜起天眼天耳如意足他心智宿命智——'
     '对悭者说布施、破戒者说持戒、瞋诤者说慈忍，非道众生令入正道。'),
    ('叁', '经三 · 鸟无翅喻与六神通', '经 · ' + zishu(*SEC_BOUNDS[2]),
     '菩萨离神通不能随意教化——如鸟无翅不能高翔。天眼天耳他心宿命如意漏尽六通随应为说；'
     '修神通故随意受身苦乐不染，应如是游戏神通净佛国土成就众生。'),
    ('肆', '经四 · 因缘具足：一切善法', '经 · ' + zishu(*SEC_BOUNDS[3]),
     '何等是菩提因缘？——一切善法：檀波罗蜜无施者受者分别，性空故；'
     '具足善法得一切种智、转法轮、度众生。'),
    ('伍', '论一 · 空中起神通', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[4]),
     '释幻师之问：身、所作、所用法三皆不可得——无所得空般若无障碍故易得。'
     '空故能行神通；蝇不着火焰喻：唯独不能着般若性空火；白鹭取鱼喻知众生本末。'),
    ('陆', '论二 · 游戏神通与着心布施', '论释 · 四回合 · ' + zishu(*SEC_BOUNDS[5]),
     '神通现化名之为戏，空三昧为上行。着心布施如美食杂毒：不称意则恚怒、受者不感则怨嫌、'
     '侵夺则加害——着空取相约失二法，药复作病；无所分别心行布施是真菩萨道。'),
    ('柒', '经五 · 四谛品：菩萨法亦是佛法', '经 · 四谛品 · ' + zishu(*SEC_BOUNDS[6]),
     '换题〈四谛品〉：无碍道中行名菩萨、解脱道无闇蔽为佛。自相空法中何有差别之异？'
     '——众生不知自相空故作业往来五道；佛为众生说四圣谛、立三宝。'),
    ('捌', '论一 · 五道四业与四谛释义', '论释 · 五回合 · ' + zishu(*SEC_BOUNDS[7]),
     '月喻：十四日月不能令海潮——菩萨未具足故。五道如幻如梦，黑白四业相待而无漏无待；'
     '四谛释义：五受众身是苦本、爱是苦集；谛智和合故生不得偏说；筏喻舍道谛。'),
    ('玖', '论二 · 四谛平等与如实观', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[8]),
     '无八法处（四谛与四谛智）是名四谛平等——如、法性、实际，有佛无佛法相常住。'
     '见一切法空（四谛摄不摄）即入菩萨位；自相空是中空，理破而心不没；方便力庄严引导众生。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷九十四 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十四</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">毕定品之余 — 空中起神通 — 游戏神通 — 着心布施 — 菩萨法亦是佛法 — 四谛平等</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十四：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 94
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十四</b>（毕定品之余 · 四谛品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷两品：〈毕定品〉之余——菩萨住不可得空起神通波罗蜜，六度饶益众生、游戏神通受身不染；着心布施如美食杂毒，无所分别心才是真菩萨道。〈四谛品〉——菩萨法亦是佛法；自相空法中差别不可得，佛为不知空者说四圣谛；无八法处是四谛平等，即是涅槃。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>本卷两度换题、经论交替四段：分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>推进。虚线「问难」签标他宗疑难；左侧<b>节点轨</b>标出全卷四十七重推进。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一至经三「空中起神通」（20 分钟）→ ② 论二「着心布施之过」精读三喻：蝇不着火、白鹭取鱼、药复作病（20 分钟）→ ③ 经五「菩萨法亦是佛法」（15 分钟）→ ④ 论二「四谛平等」与筏喻（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">空故能行神通</div><div class="sub">如鸟无翅不能高翔</div><div class="tap">点击展开</div></div>
    <div class="back">着者着法着处三皆不可得——菩萨住不可得空起神通波罗蜜，飞到十方六度饶益。离神通不能随意教化，如鸟无翅；修神通故随意受身苦乐不染，游戏神通净佛国土成就众生。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">着心布施如杂毒食</div><div class="sub">药复作病 · 无所分别是真道</div><div class="tap">点击展开</div></div>
    <div class="back">着心布施：不称意则恚怒、受者不感则怨嫌、侵夺则加害——果报少而不净终归于尽。着空取相更失二法，如药复作病；如、法性、实际于布施亦如是见，无所分别心能行布施是真菩萨道。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">四谛平等即是涅槃</div><div class="sub">无八法处 · 有佛无佛法相常住</div><div class="tap">点击展开</div></div>
    <div class="back">非以苦谛得度、非以苦智得度——谛智和合故生，不得偏说；无八法处（四谛四谛智）是名平等。道谛亦虚诳，空空三昧舍离如筏喻；观一切法空（四谛摄不摄）即入菩萨位。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="菩萨行般若观十方国土皆空、诸佛亦性空；空故能行——着者着法着处三不可得，住不可得空起神通。离神通不能随众生意善说法，如鸟无翅不能高翔。"><b>问一</b>般若性空，菩萨云何能起神通？</div>
  <div class="qz" data-a="着心布施有不称意则恚怒、受者不感则怨嫌、有侵夺则加害——期大果报故果报少而不净终归于尽，皆由取相。以如实相行施则无量生死中福乐不尽。"><b>问二</b>着心布施有何过？美食杂毒喻何所指？</div>
  <div class="qz" data-a="若无苦无苦智、无集无集智、无灭无灭智、无道无道智——无八法处是名四谛平等，即是涅槃。谛智和合故生，不得说但以谛灭、但以智灭；有佛无佛法相常住。"><b>问三</b>何等是四圣谛平等？云何即是涅槃？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十五</b>　〈七喻品〉第八十五：如幻如焰如水中月——诸法空相的七重譬喻，将在下一卷展开。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd94-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/94.md 双语对勘版与 split/94.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十四</div>',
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
for n, (lab, _, _) in enumerate(CHAIN, 1):
    ol.append(f'<a class="ol-ch" href="#ch-{n}">{n}　{lab}</a>')
ol.append('<a class="ol-sec" href="#sec-end">✦ 读毕与自测</a>')
aside = ('<aside class="outline" id="outline">\n  <div class="ol-head">本卷骨架</div>\n  '
         + '\n  '.join(ol) + '\n</aside>')
FOOT = re.sub(r'<aside class="outline" id="outline">.*?</aside>', aside, FOOT, count=1, flags=re.S)

H.append(FOOT)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(112)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(112)), '有段落未落盘'
assert covered == set(range(112)), f'段落覆盖异常: 缺 {sorted(set(range(112)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
