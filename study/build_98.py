#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十八 · 萨陀波仑品之余 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
经论交替卷：divider / v-jing / jing_next（build_55/85/97 先例）；品题 caption（build_85 先例）。
本卷经文为长篇本生叙事（卖身供养：空中佛指善知识→市中卖身→帝释试心→长者女相助→
众香城七宝台），论释以逐事问答为主（供养之义、魔事、帝释试心、长者女、宝台发心）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/98.md')
NOTES = os.path.join(ROOT, 'split/98.notes.md')
OUT = os.path.join(ROOT, 'study/98.html')

sys.argv = ['build_98.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十重推进 ----------------
CHAIN = [
    # —— 壹 经 · 卖身供养本生（4–33）——
    ('诸佛安慰·劝敬善知识', '“是时，十方诸佛安慰萨陀波仑', 4,
     '十方诸佛现身安慰：我等本行菩萨道时亦如是得诸三昧；末劝「于善知识应生如佛想」。'),
    ('昙无竭守护·报恩难尽', '“是时，萨陀波仑菩萨白十方', 5,
     '萨陀波仑问谁是我应亲近供养的善知识？佛指昙无竭——百千劫供养，未能报须臾之恩。'),
    ('佛隐没·惆怅求断疑', '“是时，萨陀波仑菩萨从三昧起', 7,
     '诸佛忽然不现，复惆怅不乐「谁断我疑」——忆念世世之师，誓问诸佛从何所来、去至何所。'),
    ('自卖其身·未曾为法丧身', '“尔时，萨陀波仑菩萨于昙无竭', 8,
     '贫穷无供养之具，誓不空往：世世丧身无数，皆不为法；今当为般若卖身。'),
    ('市肆唱卖·恶魔蔽众', '“是时，萨陀波仑菩萨，中道入', 9,
     '中道入大城高声唱卖；恶魔欲坏其事，隐蔽婆罗门居士令不闻声，唯长者女魔不能蔽。'),
    ('帝释化婆罗门·索心血髓', '“尔时，婆罗门语萨陀波仑菩萨', 11,
     '释提桓因化作婆罗门，诡称祠天须人心、血、髓——试探其深心。'),
    ('长者女下阁问·闻法欢喜', '“时有一长者女，在阁上遥见', 13,
     '长者女遥见自割身体，下阁相问；闻「以无上法宝分布众生」心惊毛竖，愿以珍宝相助。'),
    ('帝释复本形·身平复如故', '“尔时，释提桓因即复本身', 16,
     '试毕复本身赞「汝坚受是事」；索愿——菩提非帝释力所能办，身即平复无有疮瘢。'),
    ('五百宝车·同诣众香城', '“是时，长者女庄严七宝车', 24,
     '长者女辞父母得听许，五百宝车载供养具，与五百侍女恭敬围绕，渐渐东去。'),
    ('七宝台·般若在台上', '“尔时，昙无竭菩萨摩诃萨有七', 26,
     '众香城中昙无竭坐高台法座；赤牛头栴檀宝台，黄金牒书《般若波罗蜜》以七宝印印之。'),
    ('分供二分·散华成台', '“是时，萨陀波仑与长者女及五百', 29,
     '供养具分作二分：先供台上般若，后供法座昙无竭；所散华香于虚空中化成花台宝帐。'),
    ('顶礼陈情·请问诸佛去来', '“是时，萨陀波仑菩萨及五百女人', 31,
     '头面礼足一面立，从头细说求法因缘——末问大师：诸佛从何所来、去至何所？'),
    # —— 贰 论一 · 供养·魔事·试心（35–74）——
    ('释曰·住无所念法中', '释曰：萨陀波仑渴仰欲闻般若', 35,
     '诸佛为说三昧性不见实体，众生空、法空故；住无所念法中，具足六度得金色身。'),
    ('法供养·助道檀为首', '答曰：法供养虽上', 45,
     '法供养虽上，然世间众生见空手不发喜心；五度助道、檀为助首——故求供养之具。'),
    ('财贫与法贫', '答曰：有人言：此人舍家求佛道', 47,
     '贫穷两说：舍家独行不赍财物，或宿世小罪生贫穷家；财贫好人亦有，法贫好人所无。'),
    ('卖身·内施为重', '答曰：舍身即是大供养', 51,
     '外物内物之中内施为重，惜之深故；发深心行檀，不破布施愿，故卖身供养。'),
    ('魔来破·小树栽喻', '答曰：魔常为诸佛、菩萨怨家', 54,
     '小菩萨未得诸法实相，魔及恶人能坏；得无生法忍则无能破——如小树栽小儿能破。'),
    ('定心出魔境·负债人喻', '答曰：萨陀波仑先心未定', 56,
     '先心未定魔不惊；今定心现前欲出魔境界，是故魔来——如负债人欲出他界，债主乃遮。'),
    ('魔不杀·憎其作佛心', '答曰：魔本不嫉其寿命', 58,
     '魔不嫉寿命，但憎其作佛心；天法人无重罪不得妄杀，但得坏乱恐怖。'),
    ('帝释来试·宝经锻打', '答曰：诸天但知世间人心', 66,
     '作佛、不作佛心非天所知；如金银宝不因轻贱而烧锻磨打——心不动者，是正定菩萨。'),
    ('帝释妄语·为令信受', '答曰：若以悭贪瞋恚烦恼', 68,
     '悭贪妄语是罪；帝释若实身实语，菩萨则不信——如其国法天祠所须，为令信受故。'),
    ('大利与第一利', '“大利”者，阿鞞跋致地', 70,
     '「大利」阿鞞跋致、「第一利」佛道；五度与般若、般若与方便、初地与十地、菩萨地与佛地——如是等分别。'),
    # —— 叁 论二 · 长者女·宝台·发心（75–112）——
    ('长者女发心·事重故', '答曰：但空言卖身事轻', 76,
     '空言卖身事轻，破身出心髓事重；割刺希有，又先世福德所牵——故长者女发心往问。'),
    ('身苦不能覆心', '答曰：是菩萨心力大', 85,
     '心力大故虽有身苦不能覆心；未大闷故能说法，帝释知其心定，试之而已。'),
    ('身平复·五不可思议', '答曰：佛说有五不可思议', 91,
     '先已割肉云何平满？龙事尚不可思议何况天；帝释福德生心，微尘和合便有。'),
    ('长者遣女·莲花见日', '答曰：长者亦植德本', 97,
     '长者暂闻佛德发其宿识，如莲花见日开敷；知女心淳熟、不可制止——欢喜听去。'),
    ('书经供养·二义', '答曰：虽有种种因缘', 101,
     '略说二义：众生或乐见经卷；昙无竭示现白衣现有家属——书经庄严，断钝根之疑。'),
    ('先供养法宝·分二分', '答曰：所书般若，入法宝中', 104,
     '法宝居僧宝之先应先供；着人相患深、着经患浅——昙无竭因般若得供，故先供其本。'),
    ('爱慢为佛道根本', '答曰：发心有种种', 108,
     '发心有种种：依爱断爱、依慢断慢；如莲花生污泥——见神通发心，后得清净好心。'),
    ('深着佛相·知空不合空', '答曰：若新发意菩萨', 112,
     '虽总相知空，深爱着佛故不能解佛相毕竟空、不能与空合；唯解空无是事——故问大师。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('释经之辩', [
        ('问曰：上化佛已为说',
         '已闻善知识，何以复问？',
         '答：佛敕于善知识倍应恭敬爱念；又欲闻昙无竭功德，令信心坚固不疑。'),
        ('问曰：上闻虚空声不问故',
         '今不见佛，何以不大忧愁？',
         '答：先但有肉眼大啼哭；今得三昧、着心已离，一心念「何时当见昙无竭」。'),
        ('问曰：若萨陀波仑得是三昧力',
         '有三昧力，何以不入定问佛？',
         '答：十方佛以种种因缘赞「昙无竭世世是汝师」，是故欲问。'),
    ], 44),
    ('供养之辩', [
        ('问曰：先说萨陀波仑不大著世',
         '好心随师即是法供养，何用华香？',
         '答：世法起信、五度助道、檀为助首，且欲行布施之味——故求供养具。'),
        ('问曰：萨陀波仑是大菩萨',
         '大菩萨能见十方佛，何以贫穷？',
         '答：舍家独行不赍财物；或宿世小罪。财贫好人亦有，法贫最可耻。'),
        ('问曰：若卖身与他',
         '卖身与他，谁买此物供师？',
         '答：舍身即是大供养；无外物唯有己身，内施为重，不破布施愿。'),
    ], 53),
    ('魔事之辩', [
        ('问曰：魔何以欲破其意',
         '魔何以欲破其意？',
         '答：魔是佛道怨家；小菩萨未得无生忍则可坏，如小树栽。'),
        ('问曰：若魔欲坏萨陀波仑',
         '先闻声见佛时，魔何以不坏？',
         '答：先心未定；今定心现前欲出魔境界——如负债人欲出他界，债主乃遮。'),
        ('问曰：魔有大力',
         '魔有大力，何以不杀？',
         '答：魔憎其作佛心非嫉寿命；天法无重罪不得妄杀，但得坏乱恐怖。'),
    ], 61),
    ('试心之辩', [
        ('问曰：萨陀波仑既不惜身',
         '不惜身，无人买亦不应愁？',
         '答：既发大心，不满其愿，是故大愁。'),
        ('问曰：释提桓因报得知他心',
         '帝释知他心，何以更来试？',
         '答：作佛心非天所知；宝经锻打心不动，是正定菩萨——故来试。'),
        ('问曰：帝释是大天王',
         '帝释何以妄语索心血髓？',
         '答：悭贪妄语是罪；实身实语则不信——为令信受故如国法言。'),
        ('问曰：若释提桓因化身来',
         '化身来，何以言「须何价」？',
         '答：知其欲供养昙无竭，满其愿故；又畏所索者大，故问价。'),
    ], 75),
    ('长者女之辩', [
        ('问曰：若长者女闻声',
         '闻卖身之声，何以不来问？',
         '答：空言事轻、破身出髓事重；自割刺是为希有，福德所牵故往问。'),
        ('问曰：是菩萨既自割截身体',
         '身自割截，何能多说佛法？',
         '答：心力大，身苦不能覆心；未大闷故能说法。'),
    ], 90),
    ('归家之辩', [
        ('问曰：先已割肉',
         '先已割肉，云何令得平满？',
         '答：佛说五不可思议；帝释福德生心，微尘和合便有——如天狱身非三生。'),
        ('问曰：是女先言',
         '前言从我索，何言从父母索？',
         '答：目见入舍愧不称前言；又子女法故从父母索。'),
        ('问曰：长者贵而有力',
         '长者贵而有力，何不识之？',
         '答：暂闻佛德发其宿识，如莲花见日；知女心淳熟、不可制止，故欢喜听去。'),
    ], 100),
    ('宝台之辩', [
        ('问曰：昙无竭是大菩萨',
         '得陀罗尼，何用书经供养？',
         '答：众生或乐见经卷；昙无竭白衣有家属，书经庄严断钝根之疑。'),
        ('问曰：台上书写般若',
         '书写处不能益人，何以先至台所？',
         '答：法宝居僧宝先；着人相患深、着经患浅——故先供经、分作二分。'),
        ('问曰：昙无竭有六万婇女',
         '有婇女五欲，云何化花台？',
         '答：佛神力所作；或昙无竭法性生身，为度众生故受五欲。'),
        ('问曰：菩萨法：先于众生中',
         '见神力威德，云何发心？',
         '答：发心有种种；依爱断爱、依慢断慢——爱慢是佛道根本，如莲生污泥。'),
        ('问曰：萨陀波仑得诸大三昧',
         '得大三昧，何故不知空而着佛相？',
         '答：知空不能与空合；若不着佛则灭亲族——唯解空无是事，故问大师。'),
    ], 113),
]

PREF_LEADS = {}
STORIES = []
NANnan = {'问曰：萨陀波仑是大菩萨', '问曰：帝释是大天王'}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 114, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [3] and lun_mk == [34], f'经论标记异常: {jing_mk}/{lun_mk}'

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

QCARD = {36, 39, 41, 44, 46, 50, 53, 55, 57, 62, 65, 67, 72, 75, 84, 90,
         93, 96, 100, 103, 105, 107, 111}
for i in QCARD:
    assert BLOCKS[i]['orig'].startswith('问曰：'), f'问卡块{i}不以问曰起头: {BLOCKS[i]["orig"][:20]}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'
assert len(QCARD) == len(ROUND_SPANS), f'问卡{len(QCARD)} != 回合{len(ROUND_SPANS)}'

CAPTION = {0, 1, 2}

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
    inner = bt.mark_inline(bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS))
    t = html.escape(b['trans']) if b['trans'] else ''
    nan = ' nan' if b['orig'].startswith(tuple(NANnan)) else ''
    qk = '问难' if nan else '问'
    return (f'<div class="qcard{nan} has-trans"><span class="qk">{qk}</span>'
            f'<p class="orig">{inner}</p>'
            + (f'<p class="trans">{t}</p>' if t else '') + '</div>')

def lemma_card(b):
    inner = bt.termify(html.escape(b['orig'].replace('◎', '')), TERMS)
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

a1 = lun_mk[0]
a2 = idx('答曰：但空言卖身事轻')
assert a1 == 34 and a2 == 76

SEC_BOUNDS = [(0, a1 - 1), (a1, a2 - 1), (a2, 112)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 112
for (x, y), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert y + 1 == c, '章节边界不连续'
SEC_JING = [False, False, False]

SECTIONS = [
    ('壹', '经 · 卖身供养：从空中佛现到众香城', '经 · 萨陀波仑品(余) · ' + zishu(*SEC_BOUNDS[0]),
     '纯叙事的一大段本生经文：诸佛安慰萨陀波仑并指明善知识昙无竭；佛隐没后惆怅求断疑，'
     '为供养说法师誓不空往，市中高声卖身；恶魔蔽众，帝释化作婆罗门索心血髓以试其心；'
     '长者女下阁相问，闻佛功德愿以珍宝相助——五百宝车同诣众香城，散华供养七宝台上的《般若波罗蜜》，'
     '末以顶礼陈情、请问诸佛去来作结。'),
    ('贰', '论一 · 供养之义、魔事与帝释试心', '论释 · 四组十三回合 · ' + zishu(*SEC_BOUNDS[1]),
     '龙树逐事设问：法供养虽上而世法起信、檀为助首；大菩萨何以贫穷——财贫可恕、法贫最可耻；'
     '卖身行内施，不破布施愿。魔事三问：魔憎作佛心、定心出境界如负债人出他界、'
     '天法无重罪不得妄杀。帝释试心两问：作佛心非天所知，妄语为令信受。'),
    ('叁', '论二 · 长者女、宝台与发心之义', '论释 · 三组十回合 · ' + zishu(*SEC_BOUNDS[2]),
     '长者女何以闻声不来、割身何能说法、身云何平复（五不可思议）、长者何以欢喜遣女。'
     '宝台三问：得陀罗尼何用书经、何以先供养法宝、化花台是谁神力；'
     '末辨「依爱断爱、依慢断慢」——爱慢亦是佛道根本，与新发意深着佛相、知空不合空之难。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷九十八 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十八</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">萨陀波仑品(余) — 卖身供养 — 帝释试心 — 长者女相助 — 众香城七宝台 — 法供养与内施</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十八：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 98
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十八</b>（萨陀波仑品之余）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>常啼菩萨求法的<b>最后一程</b>：诸佛安慰他并指明善知识<b>昙无竭</b>；为供养说法师，他在市中<b>高声卖身</b>，帝释化作婆罗门索「人心血髓」试探其心，长者女以珍宝相助——五百宝车同诣<b>众香城</b>，供养七宝台上书写的《般若波罗蜜》。论释逐事设问：<b>法供养与财供养</b>、<b>魔事</b>、<b>帝释何以妄语</b>、<b>见神通发心</b>。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部，本卷经文为长篇叙事），<span class="fu-demo">【论】</span>后是龙树义疏，以<b>问曰／答曰</b>逐事求解。左侧<b>节点轨</b>标出全卷三十重推进，紫签<b>回合</b>标出论中攻防。</p>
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
    <p>① 经文叙事通读：卖身供养与帝释试心（25 分钟）→ ② 论一：供养之辩与魔事之辩（20 分钟）→ ③ 试心之辩（15 分钟）→ ④ 论二：长者女与宝台之辩，细读「爱慢是佛道根本」与「知空不合空」（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">于善知识应生如佛想</div><div class="sub">百千劫供养 · 未能报须臾之恩</div><div class="tap">点击展开</div></div>
    <div class="back">诸佛现身安慰萨陀波仑，指明昙无竭是他的世世善知识：守护他、教他般若与方便力。供养一劫乃至百千劫，「未能报须臾之恩」——善知识之恩，是成佛之恩。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">财贫可恕，法贫最可耻</div><div class="sub">内施为重 · 不破布施愿</div><div class="tap">点击展开</div></div>
    <div class="back">法供养虽最上，然世法起信、檀为助首；萨陀波仑无外财唯有己身，故卖此「内物」——于外内物中内施为重，惜之深故。贫穷有二：财贫好人亦有，法贫好人所无。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">依爱断爱，依慢断慢</div><div class="sub">爱慢亦是佛道根本 · 如莲生污泥</div><div class="tap">点击展开</div></div>
    <div class="back">长者女与五百女人见昙无竭神力威德而发心：发心有种种——闻法、慈悲、见神通；依爱而断爱、依慢而断慢。爱慢烦恼后来反成清净好心之缘，「佛道根本」，如莲花生污泥。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="法供养虽上，然世间众生见远来求法空无所有则不发喜心；五度是般若的助法、檀为助首，且欲行布施之味。无外物唯有己身，内施为重、惜之深故，不破布施愿，故卖身供养。"><b>问一</b>好心随师即是法供养，萨陀波仑何以还要卖身备华香？</div>
  <div class="qz" data-a="若以悭贪烦恼求自利而妄语是罪；但帝释若以实身实语，菩萨则不肯信受——故如其国法、以天祠所须为言，为令菩萨信受故。又作佛心非天所知，试其心定不定，如宝不因轻贱而锻打。"><b>问二</b>帝释是大天王，何以妄语索人心血髓？</div>
  <div class="qz" data-a="书写的般若入法宝中，佛宝次第有法宝故应先供；昙无竭一人僧宝所不摄。且众生取人相则多生着心、其患深，着经之患浅——故先供养经，分供养具为二分。"><b>问三</b>台上书写的般若不能直接说法，何以先供养它？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十九</b>　〈昙无竭品〉第八十九：萨陀波仑问「诸佛从何所来、去至何所」，昙无竭以焰、幻、梦、海宝、箜篌五喻答「诸佛无所从来、去亦无所至」；接着帝释献华、以身属师、七岁入定与刺血洒地。
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd98-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/98.md 双语对勘版与 split/98.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十八</div>',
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
    if k == len(SECTIONS) - 1:
        H.append('<div class="caption">大智度论卷第九十八'
                 '<span class="ctrans">《大智度论》第九十八卷</span></div>')
        RENDER_LOG.append((113, 'caption'))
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
covered.add(113)
import collections as _c
_c = _c.Counter(i for i, _ in RENDER_LOG)
assert not (set(range(114)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(114)), '有段落未落盘'
assert covered == set(range(114)), f'段落覆盖异常: 缺 {sorted(set(range(114)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
