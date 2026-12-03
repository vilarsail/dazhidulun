#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《大智度论》卷第九十三 · 净佛国土品第八十二之余 + 毕定品第八十三 · 对话流剧场生成脚本
以 skill 的 assets/build_template.py 为引擎，仅重写本卷语义层、章节结构与页面文案。
结构先例：build_85（品题 caption、SEC_JING 跨节持久经声部）、build_61（回合组）；
本卷含六牙白象本生一段（v-story 声部，STORIES 先例）。
"""
import os, sys, re, html, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.environ.get('SKILL_DIR', os.path.join(ROOT, '.claude/skills/dialogue-theater-page'))
SRC = os.path.join(ROOT, 'split/93.md')
NOTES = os.path.join(ROOT, 'split/93.notes.md')
OUT = os.path.join(ROOT, 'study/93.html')

sys.argv = ['build_93.py', SRC, NOTES, OUT]
_spec = importlib.util.spec_from_file_location('bt', os.path.join(SKILL_DIR, 'assets/build_template.py'))
bt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt)

# ---------------- 语义层：本卷三十九重推进 ----------------
CHAIN = [
    ('经·取相是粗业', '“复次，须菩提！菩萨取色相',
     '取色受想行识相、男女三界相、有为无为相——于毕竟空中取相生着，是名粗业。'),
    ('经·自布施教他施', '“自布施，亦教他人布施',
     '须食与食须衣与衣，持福德与一切众生共之，回向净佛国土。'),
    ('经·七宝施佛发愿', '“是菩萨摩诃萨或以三千',
     '满三千大千世界珍宝施三尊：愿我国土皆以七宝成——天乐天香百味五欲，一一供养一一发愿。'),
    ('经·自入禅教他入', '“复次，须菩提！菩萨摩诃萨行般若',
     '自入初禅亦教众生入，乃至三十七品——我得菩提时，令众生不远离诸法。'),
    ('经·满足诸愿身端正', '“如是，须菩提！菩萨摩诃萨能净佛国土',
     '随尔所时行菩萨道满足诸愿；自成就善法亦成就众生——受身端正，福德因缘厚故。'),
    ('经·无三恶道之名', '“是国土中，乃至无三恶道',
     '净土无三恶道、邪见三毒二乘之名；风吹七宝树随所应度而出空无相无作法音。'),
    ('经·闻名毕定作佛', '十方国土中诸佛赞叹',
     '得菩提时十方诸佛赞叹；众生闻名必至菩提——说法无疑，诸法实相中皆是法。'),
    ('经·净土无杂秽心', '净佛国土中众生，无杂秽心',
     '薄福之人非佛言佛、破法堕地狱；佛见之令离邪聚、立正定聚——净土众生毕竟至菩提。'),
    ('论·取相生着是粗业', '释曰：复有粗业，于诸法毕竟空中取相',
     '释取色相乃至无为相——于毕竟空中取相生着，即是粗业之根。'),
    ('论·二种空破取相', '答曰：佛法中有二种空',
     '众生空破男女相，法空破色等虚妄相；观善法如幻如化、不取定实相，得厌心即非取相。'),
    ('论·无为法亦不取', '答曰：以不取相是无为法',
     '不取相即是无为法门——若取相便是有为；一切虚诳取相皆不实。'),
    ('论·总相别相说', '上总相说，下别相说',
     '总相说离粗业、共净则土净；下别相说七宝伎乐香涂种种供养发愿。'),
    ('论·神通所作宝物', '答曰：是菩萨是法性生身',
     '法性生身住神通波罗蜜，珍宝神通所作、轻细无妨——如遍净天六十人坐一针头听法。'),
    ('论·伎乐令心柔软', '答曰：诸佛虽于一切法中心无所著',
     '佛为随愿得福故受供养；欲使众生闻好音声心柔软，柔软故易可受化。'),
    ('论·百味四说', '或有菩萨以百味',
     '百味有四说：百种供养、饼五百味百、药草欢喜丸、饮食备足；果报神通食则无量味，转人心令离欲。'),
    ('论·五欲是福德果报', '答曰：天上、人中五欲是福德果报',
     '贫穷薄福故行劫盗妄语；五欲具足则不行十不善——丰乐自恣无所乏少，心柔软易得道。'),
    ('论·垢衣灰泥喻', '如汝先说：“佛教弟子纳衣',
     '恶世染着心多，好衣美食着深妨道；净土五欲一等故不贵着——如垢衣灰泥淹之，一浣都去。'),
    ('论·小乘大乘有别', '答曰：佛法有二种：小乘、大乘',
     '《婆差经》白衣五百人受五欲得道，佛为白衣说——阿梨吒比丘持着出家法中，自誓而犯堕罪。'),
    ('论·出家在家二种', '净佛国土有二种众生',
     '在家受五欲无罪如兜率天；出家随佛所听亦无过咎——净土众生世世习行六度，虽得五欲不染着。'),
    ('论·恶道难度种善根', '答曰：佛出为度众生故',
     '三恶道众生不可度、但可种善根，故佛名天人师；若但有三恶道，可应有难。'),
    ('论·净杂国土', '答曰：怜愍一切众生，平等无异',
     '佛有清净国土、有杂国土；杂土具五道，净土或有人天别异——天王佛国唯佛为法王。'),
    ('论·一道分为三乘', '答曰：佛出五浊恶世',
     '无二乘之名岂独劣？——佛出五浊，于一道分为三乘；净土众生但一向趣实相。'),
    ('论·无病不须药', '“亦无无常、苦、空、无我之名”者',
     '众生着常乐故为说无常苦；净土无倒故不须苦法——无病则不须药。'),
    ('论·宝树出法音', '“风吹七宝之树，随所应度',
     '宝树遍满国土，众生生便闻法、但生法心；余国土以神通变化，此中自然音声。'),
    ('论·畜生闻法信受', '答曰：众生甚多，若佛处处现身',
     '佛处处现身众生谓为幻化不敬重；从畜生闻法则信受——树木无心而有音声，皆信受。'),
    ('论·闻名毕定作佛', '净佛国土佛常为诸佛所赞',
     '大作功德得净国；闻净国佛名毕定作佛——余处说法或得道或种善根，此闻名毕至不退。'),
    ('论·法性身光明遍满', '答曰：人闻余佛名字',
     '闻余佛谓受生与人无异故不敬重；净国佛法性身光明音声遍满十方，毛孔出化佛展转无穷。'),
    ('论·净土无生疑者', '答曰：佛此中自说因缘',
     '薄福不种善根、不得善知识故生疑；着我见邪见，非法言法——净土无此罪人故不生疑。'),
    ('论·净土无诸过', '无不具足，于世间、出世间',
     '七宝国土身端正、常闻法音、不远离六度——净土众生毕竟至菩提，无诸过失。'),
    ('经·毕定非不毕定', '须菩提白佛言：“世尊！是菩萨摩诃萨为毕定',
     '换题〈毕定品〉：菩萨毕定非不毕定——于佛道中毕定，非二乘道；初发意、阿鞞跋致、最后身皆毕定。'),
    ('经·不堕恶道八难', '“如是，须菩提！菩萨摩诃萨从初发意',
     '从初发意修六度断不善业——堕恶道、生长寿天、生边国邪见家，无有是处。'),
    ('经·幻师喻不受苦', '佛言：“如是！如是！须菩提',
     '菩萨白净无漏法成就，随所度众生而受身——如幻师化作象马，饶益一切亦不受苦。'),
    ('论·毕定问异门', '答曰：是般若波罗蜜有种种门',
     '阿鞞跋致是一门，毕定更问异门；佛心一切众生皆毕定——人以智不及故名不毕定。'),
    ('论·闻法华闻退不退', '复次，须菩提闻《法华经》中说',
     '闻法华一称南无佛必作佛，又闻阿鞞跋致有退不退——种种因缘故问定不定。'),
    ('论·大乘中毕定', '须菩提心以入涅槃为毕定',
     '须菩提以涅槃为毕定故问何道毕定——佛答：非二乘，但于大乘毕定；三种菩萨皆毕定。'),
    ('论·二事皆实对机说', '答曰：二事皆实。佛口所说',
     '为懈怠不牢固者说发心多得者一、二；为悲心薄自爱重者说一切菩萨皆毕定——对机故皆实。'),
    ('论·呵二乘迂回稽留', '答曰：求佛道者应遍知法性',
     '畏老病死少分取证便自止息——舍佛道不度众生，得阿罗汉不求深三昧，是则迂回稽留。'),
    ('论·阿罗汉余国作佛', '答曰：得阿罗汉时，三界诸漏因缘尽',
     '阿罗汉不再生三界——有余净土出三界，于彼佛所闻法华经具足佛道。'),
    ('论·着小乘故钝', '答曰：是人着小乘因缘',
     '着小乘舍众生虚言得道——虽不受生死，菩萨根钝不能疾成佛道，不如直往菩萨。'),
    ('论·不可思议勿戏论', '复次，佛法于五不可思议中最第一',
     '漏尽阿罗汉还作佛，唯佛能知——论议者可信而不可知，不应戏论。'),
    ('论·毕定即阿鞞跋致', '“毕定菩萨堕三恶道中不”者',
     '须菩提闻本生受畜生身故问；毕定即阿鞞跋致——不堕三恶道。'),
    ('论·反问八人不堕', '佛反问答：“于汝意云何？八人',
     '八人等圣人入圣道故无堕恶道因缘；菩萨堕三恶道因缘尽，云何堕。'),
    ('论·不着禅味退禅', '答曰：是菩萨怜愍众生',
     '和合慈悲行不着禅味，念欲界故退禅道——长寿天无苦恼深着禅味，难可得度。'),
    ('论·真金在泥喻', '答曰：菩萨有二种',
     '大菩萨随所应度受身不避边地邪见；新发意生彼自败坏——如真金在泥终不败坏，铜铁则坏。'),
    ('论·无作见最重', '“邪见”者，所谓无作见',
     '六十二见皆邪见，无作最重——不应作功德求涅槃，大恶故不生其家。'),
    ('论·受畜生形无畜生罪', '须菩提问：“若菩萨有如是善根',
     '菩萨实有福德善根成就，为利众生受畜生形亦无畜生罪——慈愍怨贼，二乘所无。'),
    ('论·六牙白象本生', '如菩萨本身作六牙白象',
     '猎师毒箭射胸，象以鼻拥抱护之、自拔牙与——烦恼罪非人过；血肉俱出不以为痛。'),
    ('论·变化度生', '如是等慈悲，阿罗汉、辟支佛所无有',
     '如是好心云何受畜生身？——当知是变化，度于众生；众生见畜生身说法则信受。'),
]
CHAIN_TOTAL = len(CHAIN)

# ---------------- 语义层：辩诤回合 ----------------
ROUND_GROUPS = [
    ('厌善之辩', [
        ('问曰：男、女相可是虚妄',
         '不取相，云何厌色成就善法？',
         '答：众生空破男女相、法空破色等虚妄相——观如幻化不取定实相，得厌心非取相。'),
    ], '问曰：一切有为法假名'),
    ('无为取相之辩', [
        ('问曰：一切有为法假名',
         '无为法真实，何以亦不取？',
         '答：不取相即无为法——取相便是有为；一切取相皆虚诳不实。'),
    ], '远离粗身、口、意业'),
    ('珍宝供养之辩', [
        ('问曰：若满三千大千世界珍宝',
         '珍宝从何处得？诸佛少欲谁受？',
         '答：法性生身住神通波罗蜜；宝物神通所作轻细无妨，如遍净天六十人坐一针头。'),
    ], '或有菩萨变身如须弥山'),
    ('伎乐供养之辩', [
        ('问曰：诸佛贤圣是离欲人',
         '离欲之人，何须伎乐供养？',
         '答：随愿得福故受；欲令众生闻好音声心柔软，柔软故易可受化。'),
    ], '或有菩萨满三千大千世界香'),
    ('涂香之辩', [
        ('问曰：沙弥戒乃至受一日戒',
         '沙弥尚不涂身，何以香供佛僧？',
         '答：以身所贵物随所须时供养——或涂地涂壁及行坐处。'),
    ], '又以随意五欲供养诸佛及僧'),
    ('五欲妨道之辩', [
        ('问曰：此五欲，佛说如火',
         '五欲如火坑夺善根，何以愿众生得？',
         '答：五欲是福德果报——贫穷薄福故行十不善；丰乐无所乏少，心柔软易得道。'),
    ], '如汝先说：“佛教弟子纳衣'),
    ('毗尼之辩', [
        ('问曰：若尔者，毗尼',
         '毗尼中比丘言受五欲不妨道，何以被摈？',
         '答：小乘大乘有别——婆差经为白衣说；阿梨吒比丘持着出家法中，自誓而犯堕罪。'),
    ], '如《婆差经》中，佛说'),
    ('三恶道之辩', [
        ('问曰：诸佛以大慈悲心',
         '无三恶道，佛何所怜愍？',
         '答：恶道众生不可度、但可种善根，佛名天人师；若但有三恶道，可应有难。'),
        ('问曰：佛怜愍众生',
         '既怜愍众生，净土何以无恶道众生？',
         '答：怜愍平等无异，此中说清净业因缘；佛有净土、有杂土——杂土具五道。'),
    ], '复有国土无三毒、邪见'),
    ('无烦恼之辩', [
        ('复有国土无三毒、邪见',
         '佛为除烦恼出世，无烦恼出何所为？',
         '答：或言大福德因缘邪见三毒不发故言无；或言诸菩萨皆得无生忍，常游十方度脱众生。'),
    ], '复次，有人言：是中诸菩萨皆得'),
    ('三乘之辩', [
        ('问曰：余佛有三乘教化',
         '净土无二乘之名，岂独劣耶？',
         '答：佛出五浊恶世，于一道分为三乘；净土众生一向趣佛道。'),
        ('问曰：若尔，阿弥陀佛',
         '阿閦佛不生五浊，何以亦有三乘？',
         '答：诸佛初发心见三乘度生，自发愿言我亦以三乘度众生。'),
    ], '“亦无无常、苦、空、无我之名”者'),
    ('宝树说法之辩', [
        ('问曰：诸佛有无量',
         '佛有无量神通，何须树木音声？',
         '答：佛处处现身众生谓幻化不敬重；树木无心而有音声，众生皆信受。'),
    ], '净佛国土佛常为诸佛所赞'),
    ('闻名得道之辩', [
        ('问曰：余佛种种勤苦说法',
         '余佛勤苦说法尚不得道，何闻名便得？',
         '答：余处佛说法终不空说；闻净国佛名毕至不退，不言今得。'),
        ('问曰：一切佛，若人好心',
         '一切佛闻名皆当作佛，何独说净国佛？',
         '答：闻余佛谓受生与人无异故不敬重；净国佛法性身光明遍满，深信敬重故善根深。'),
        ('问曰：人从释迦文尼佛闻法生疑',
         '人从释迦佛闻法，生疑者多吗？',
         '答：薄福不种善根、不得善知识故生疑——着我见邪见，非法言法；净土无此罪人。'),
    ], '佛言：“如是罪人，破诸法实相'),
    ('毕定之辩', [
        ('问曰：上闻佛名毕定至佛',
         '闻名毕定与诸法无碍必作佛，有何差别？',
         '答：此中众生常见佛常闻法、深种善根多集佛法——疾得作佛；闻名者小不如。'),
    ], 72),
    ('毕定重问之辩', [
        ('问曰：上〈阿鞞跋致品〉中说',
         '阿鞞跋致即毕定，何以更问？',
         '答：般若有种种门种种道——阿鞞跋致是一门，毕定更问异门；佛心一切皆毕定。'),
    ], '复次，须菩提闻《法华经》中说'),
    ('二义何实之辩', [
        ('问曰：如上品中说',
         '得阿鞞跋致者若一若二，何以言三皆毕定？',
         '答：般若甚深有无量门——有处说退、有处说不退，如阿鞞跋致品中毕竟空故不退。'),
        ('问曰：是二义何者是实',
         '退与不退，二义何者是实？',
         '答：二事皆实——为懈怠者说难得，为悲薄自爱者说皆毕定；对机故。'),
    ], '问曰：若菩萨皆毕定'),
    ('呵二乘之辩', [
        ('问曰：若菩萨皆毕定',
         '菩萨皆毕定，佛何以呵二乘不听取证？',
         '答：畏老病死少分取证便自止息——舍佛道不度众生，迂回稽留。'),
        ('问曰：阿罗汉先世因缘所受身',
         '阿罗汉身必灭，于何处具足佛道？',
         '答：有三界外净土，于彼佛所闻法华经具足佛道。'),
        ('问曰：若阿罗汉往净佛国土',
         '既往净土应疾作佛，何以言迂回？',
         '答：着小乘舍众生虚言得道——菩萨根钝不能疾成，不如直往。'),
    ], '复次，佛法于五不可思议中最第一'),
    ('不堕恶道之辩', [
        ('问曰：若尔者，三恶道',
         '不生恶道可也，何以不生长寿天？',
         '答：和合慈悲不着禅味，念欲界故退禅道——彼无苦恼难可得度。'),
    ], '以边国障碍'),
    ('边地邪见之辩', [
        ('问曰：是菩萨大福德',
         '大福德应生边地教化，何以不生？',
         '答：菩萨二种——大菩萨不避边地，新发意生彼自败坏；如真金在泥终不败坏。'),
    ], '“邪见”者，所谓无作见'),
    ('兽身说法之辩', [
        ('问曰：何以不作人身而为说法',
         '何以作兽身而不作人身说法？',
         '答：众生见人身不信受，见畜生身说法则生信乐——如六牙白象本生。'),
    ], '又菩萨欲具足大慈悲心'),
]

NANnan = {'问曰：若满三千大千世界珍宝', '问曰：诸佛贤圣是离欲人', '问曰：沙弥戒乃至受一日戒',
          '问曰：此五欲，佛说如火', '问曰：若尔者，毗尼', '问曰：诸佛以大慈悲心',
          '问曰：余佛有三乘教化', '问曰：诸佛有无量', '问曰：余佛种种勤苦说法',
          '问曰：一切佛，若人好心', '问曰：人从释迦文尼佛闻法生疑', '问曰：上〈阿鞞跋致品〉中说',
          '问曰：如上品中说', '问曰：是二义何者是实', '问曰：若菩萨皆毕定',
          '问曰：阿罗汉先世因缘所受身', '问曰：若阿罗汉往净佛国土', '问曰：若尔者，三恶道',
          '问曰：是菩萨大福德', '问曰：何以不作人身而为说法'}

# 六牙白象本生（块区间，v-story 声部）
STORY_BLOCKS = {114}
STORIES = []
PREF_LEADS = {}
CUES = ()

# ---------------- 解析与定位 ----------------
BLOCKS = bt.parse_blocks()
TERMS = bt.parse_notes()
assert len(BLOCKS) == 120, f'段落数异常: {len(BLOCKS)}'
assert len(TERMS) == 40, f'注释解析异常: {len(TERMS)}'

def idx(anchor):
    return bt.find(BLOCKS, anchor)

jing_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【经】']
lun_mk = [i for i, b in enumerate(BLOCKS) if b['orig'].lstrip('◎').strip() == '【论】']
assert jing_mk == [1, 74] and lun_mk == [12, 86], f'经论标记异常: {jing_mk}/{lun_mk}'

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
assert len(QCARD) >= 20, f'问卡数异常: {len(QCARD)}'
assert not (QCARD & set(CHAIN_MAP)), '链锚落在问卡上'
assert not (QCARD & STORY_BLOCKS), '问卡落在本生故事上'
assert all(i not in jing_mk + lun_mk for i in QCARD | set(CHAIN_MAP)), '锚落在分隔条上'

CAPTION = {0, 73, 119}

# ---------------- 渲染 ----------------
VOICE = {'q': '问', 'a': '答', 'jing': '经', 'lun': '论', 'story': '缘'}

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
        if i in STORY_BLOCKS:
            H.append(seg_block(b, 'story', no, lab, note))
            covered.add(i); RENDER_LOG.append((i, 'story')); continue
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

s1 = idx('“是菩萨摩诃萨或以三千')
s2 = idx('“如是，须菩提！菩萨摩诃萨能净佛国土')
s3 = idx('十方国土中诸佛赞叹')
s4 = lun_mk[0]
s5 = idx('问曰：诸佛贤圣是离欲人')
s6 = idx('问曰：此五欲，佛说如火')
s7 = idx('复次，净佛土者，乃至无三恶之名')
s8 = idx('净佛国土佛常为诸佛所赞')
s9 = 73
s10 = lun_mk[1]
assert s1 == 4 and s2 == 7 and s3 == 9 and s4 == 12 and s5 == 24
assert s6 == 33 and s7 == 43 and s8 == 60 and s9 == 73 and s10 == 86

SEC_BOUNDS = [(0, s1 - 1), (s1, s2 - 1), (s2, s3 - 1), (s3, s4 - 1), (s4, s5 - 1),
              (s5, s6 - 1), (s6, s7 - 1), (s7, s8 - 1), (s8, s9 - 1), (s9, s10 - 1), (s10, 119)]
assert SEC_BOUNDS[0][0] == 0 and SEC_BOUNDS[-1][1] == 119
for (a, b2), (c, d) in zip(SEC_BOUNDS, SEC_BOUNDS[1:]):
    assert b2 + 1 == c, '章节边界不连续'
# 回合不得跨节（分节渲染会提前闭合回合）
for (s, e) in SEC_BOUNDS:
    for (rs, re_, *_rest) in ROUND_SPANS:
        assert not (rs < s <= re_ - 1 or rs <= e < re_ - 1), f'回合跨节: ({rs},{re_}) in ({s},{e})'

SEC_JING = [True, True, True, True, False, False, False, False, False, True, False]

SECTIONS = [
    ('壹', '经一 · 远离粗业，布施回向', '经 · 净佛国土品之余 · ' + zishu(*SEC_BOUNDS[0]),
     '接上卷：取色相乃至无为相皆是粗业——于毕竟空中取相生着。菩萨自布施亦教他布施，'
     '持福德与一切众生共之，回向净佛国土。'),
    ('贰', '经二 · 供养发愿', '经 · ' + zishu(*SEC_BOUNDS[1]),
     '七宝施三尊愿国土七宝成；天妓乐愿常闻天乐；天香百味细滑随意五欲——一一供养、'
     '一一发愿；自入初禅亦教众生入。'),
    ('叁', '经三 · 满愿与国土庄严', '经 · ' + zishu(*SEC_BOUNDS[2]),
     '随尔所时行菩萨道满足诸愿，自成就善法亦成就众生，受身端正。净土无三恶道乃至二乘之名，'
     '风吹七宝树随所应度出空无相无作法音。'),
    ('肆', '经四 · 闻名毕定，立正定聚', '经 · ' + zishu(*SEC_BOUNDS[3]),
     '得菩提时十方诸佛赞叹，众生闻佛名必至菩提；薄福之人非佛言佛、破法堕地狱——'
     '佛令离邪聚、立正定聚，净土众生无杂秽心。'),
    ('伍', '论一 · 破取相与七宝供养', '论释 · 三回合 · ' + zishu(*SEC_BOUNDS[4]),
     '二种空破男女相与色等虚妄相，观如幻化非取相；无为法亦不取——取相便是有为。'
     '法性生身神通所作宝物轻细无妨；灯炷须弥、华香幡盖，愿国常光明。'),
    ('陆', '论二 · 伎乐香涂，五欲供佛', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[5]),
     '佛随愿得福故受伎乐，欲使众生心柔软易受化；百味四说、果报神通食无量味。'
     '涂香以身所贵物随所须供养；随意五欲施众生。'),
    ('柒', '论三 · 五欲不妨道', '论释 · 二回合 · ' + zishu(*SEC_BOUNDS[6]),
     '五欲是福德果报——贫穷薄福故行十不善，丰乐则心柔软易得道；垢衣灰泥喻一时浣去。'
     '婆差经为白衣说受五欲不妨道，阿梨吒比丘误持出家法中，自誓而犯堕罪。'),
    ('捌', '论四 · 无三恶道，无二乘名', '论释 · 六回合 · ' + zishu(*SEC_BOUNDS[7]),
     '恶道难度但可种善根；佛有净土杂土，天王佛国唯佛为法王。五浊一道分为三乘，'
     '净土众生一向趣实相；无病不须药。宝树出法音，畜生闻法信受——树木无心而皆信。'),
    ('玖', '论五 · 闻名毕定作佛', '论释 · 四回合 · ' + zishu(*SEC_BOUNDS[8]),
     '闻净国佛名毕至不退；余佛谓受生与人无异故不敬重，净国佛法性身光明遍满十方，'
     '毛孔出化佛展转无穷——深信敬重，善根深故毕定作佛。'),
    ('拾', '经五 · 毕定品：三种菩萨皆毕定', '经 · 毕定品 · ' + zishu(*SEC_BOUNDS[9]),
     '换题〈毕定品〉：菩萨毕定非不毕定，于佛道中毕定非二乘；初发意、阿鞞跋致、最后身皆毕定。'
     '毕定菩萨不堕恶道；白净无漏法随所度众生受身——如幻师化作象马，饶益一切亦不受苦。'),
    ('拾壹', '论六 · 毕定与受身', '论释 · 九回合 · ' + zishu(*SEC_BOUNDS[10]),
     '阿鞞跋致一门、毕定异门；二事皆实对机说。呵二乘迂回稽留，阿罗汉于余国净土闻法华具足佛道。'
     '不生长寿天不生边地无作见家——真金在泥终不败坏；六牙白象本生，示现变化度众生。'),
]

# ---------------- 页面骨架 ----------------
HEAD = bt.HTML_HEAD.replace('<title>大智度论 · 卷一 · 对话流剧场</title>',
                            '<title>大智度论 · 卷九十三 · 对话流剧场</title>')
NEW_MAST = '''<header class="mast">
  <div class="m-kick">圣者龙树造 · 后秦龟兹国三藏鸠摩罗什译</div>
  <h1>大智度论<span class="vol">卷第九十三</span><span class="seal">对话<br>剧场</span></h1>
  <div class="m-sub">净佛国土之余 — 七宝伎乐发愿 — 五欲不妨道 — 无三恶道名 — 闻名毕定 — 菩萨毕定受生</div>
  <div class="m-rule"></div>
</header>'''
HEAD = re.sub(r'<header class="mast">.*?</header>', NEW_MAST, HEAD, count=1, flags=re.S)
HEAD = HEAD.replace('大智度论·卷一：纸面排印风', '大智度论·卷九十三：纸面排印风')
HEAD = HEAD.replace('</style>',
                    '.caption .ctrans{display:block;font-size:12px;opacity:.6;margin-top:4px}\n</style>', 1)

HERE = 93
ticks = ''.join(
    f'<i class="tk {bt.zone_of(v)}" title="卷{v} · {t}"></i>'
    for v, t in enumerate(bt.VOL_TITLES, 1))
ticks = ticks.replace(f'tk {bt.zone_of(HERE)}" title="卷{HERE} ·',
                      f'tk {bt.zone_of(HERE)} on" title="卷{HERE} ·', 1)
legend = ''.join(f'<span><i class="lg {z}"></i>{txt}</span>' for z, txt in bt.ZONES)
MAP = f'''<div class="mapwrap">
  <div class="map-head">《大智度论》百卷 · 你在这里 → <b>卷九十三</b>（净佛国土品之余 · 毕定品）</div>
  <div class="ticks">{ticks}</div>
  <div class="map-legend">{legend}<span class="you"><i class="lg z3 here"></i>当前</span></div>
</div>'''

INTRO = '''<details class="intro" id="intro" open>
<summary>入门层 · 先读我<span>零基础可读 · 有基础可跳过</span></summary>
<div class="intro-bd">
  <div class="icard">
    <h3>这一卷讲什么？</h3>
    <p>本卷两品：〈净佛国土品〉之余——菩萨以七宝、伎乐、香涂、五欲供养发愿庄严佛土，净土无三恶道二乘之名、闻佛名毕定作佛；〈毕定品〉——初发意、阿鞞跋致、最后身三种菩萨皆毕定成佛，毕定者不堕恶道，白净无漏法受畜生身是变化非业报。</p>
  </div>
  <div class="icard">
    <h3>怎么读「经论交替」？</h3>
    <p>本卷两度换题、经论交替四段：分隔条<span class="fu-demo">【经】</span>后是《摩诃般若波罗蜜经》原经文（青铜色「经」声部），<span class="fu-demo">【论】</span>后是龙树义疏。论中大量问曰／答曰已升级为问卡与回合；「问难」签标他宗疑难；苔色「缘」声部为本生故事。</p>
  </div>
  <div class="icard">
    <h3>本卷主要声部</h3>
    <p class="vlegend">
      <span><i class="sw sw-q"></i>问 · 设问／问难</span><span><i class="sw sw-a"></i>答 · 论主作答</span>
      <span><i class="sw sw-lun"></i>论 · 龙树释文</span><span><i class="sw sw-story"></i>经 · 般若原经</span>
      <span><i class="sw sw-verse"></i>缘 · 本生故事</span>
    </p>
    <p>正文右侧的<sup class="term-demo">①</sup>术语角标可点击查看释义；点段落末的「译」字或顶部开关可展开<b>白话对照</b>。</p>
  </div>
  <div class="icard">
    <h3>本卷建议路线（60–90 分钟）</h3>
    <p>① 经一至经三「供养发愿」（15 分钟）→ ② 论三「五欲不妨道」与婆差经之辩（20 分钟）→ ③ 论四「无三恶道、无二乘名」诸辩（20 分钟）→ ④ 经五「三种菩萨皆毕定」+ 论六「真金在泥」「六牙白象」两喻（20 分钟）。</p>
  </div>
</div>
</details>'''

OUTRO = '''<div class="ch-head"><span class="num">✦</span><h2>读毕 · 带走三件事 &amp; 自测三问</h2></div>
<div class="fn-grid">
  <div class="fn-card"><div class="front"><div class="cn">供养发愿，净土之因</div><div class="sub">七宝伎乐香涂 · 一一供养一一愿</div><div class="tap">点击展开</div></div>
    <div class="back">满三千世界珍宝施三尊愿国土七宝成；伎乐愿常闻天乐，香涂愿细滑——法性生身神通所作宝物轻细无妨。伎乐为令众生闻好音声心柔软，柔软故易受化。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">五欲不妨道，贵在福德</div><div class="sub">五欲一等故 · 不复贵着</div><div class="tap">点击展开</div></div>
    <div class="back">五欲是福德果报：贫穷薄福故行十不善，丰乐自恣则心柔软易得道。婆差经为白衣说受欲不妨道；净土众生世世习行六度，五欲一等故不复贵着——如垢衣灰泥淹之，一浣都去。</div></div>
  <div class="fn-card"><div class="front"><div class="cn">三种菩萨皆毕定</div><div class="sub">白净无漏受身 · 变化非业报</div><div class="tap">点击展开</div></div>
    <div class="back">初发意、阿鞞跋致、最后身皆毕定成佛；毕定即不堕恶道。白净无漏法随所度众生受畜生身——如六牙白象拥抱猎师、自拔牙与，慈愍怨贼二乘所无；当知是变化，度于众生。</div></div>
</div>
<div class="quiz">
  <h3>自测三问（点击亮答案）</h3>
  <div class="qz" data-a="佛随愿得福故受供养；欲使国土众生闻好音声，其心柔软——心柔软故易可受化。华香亦非佛所需（佛身常有妙香），为利益众生故受。"><b>问一</b>诸佛离欲，何以还以伎乐供养？</div>
  <div class="qz" data-a="五欲是福德果报：贫穷薄福者不能自活则行劫盗妄语，五欲具足则不行十不善；净土众生丰乐无所乏少，只有爱慢软结使——心柔软故闻法易得道。"><b>问二</b>佛说五欲如火坑夺善根，菩萨何以愿众生得五欲？</div>
  <div class="qz" data-a="毕定即阿鞞跋致，不堕恶道；白净无漏法成就，为度众生故受畜生身——如阿罗汉变化身、幻师化作象马，饶益一切亦不受苦；如六牙白象慈愍猎师，是变化非业报。"><b>问三</b>毕定菩萨何以受畜生身而不违「不堕恶道」？</div>
</div>
<div class="nextv">
  <b>下一卷预告 · 卷九十四</b>　〈毕定品〉之余接〈四谛品〉：菩萨住何等白净法起神通方便；诸法自相空中何有地狱饿鬼之异？苦集灭道四谛与四谛智，云何平等？
</div>'''

FOOT = bt.FOOT_HTML.replace('d1-trans', 'd93-trans')
FOOT = re.sub(r'<div class="credits">.*?</div>',
              '<div class="credits">生成自 split/93.md 双语对勘版与 split/93.notes.md 词语注释 · 对话流剧场教学页 v2 · 卷九十三</div>',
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
assert not (set(range(120)) - set(_c)) and not [i for i, n in _c.items() if n > 1]
assert sorted(i for i, _ in RENDER_LOG) == list(range(120)), '有段落未落盘'
assert covered == set(range(120)), f'段落覆盖异常: 缺 {sorted(set(range(120)) - covered)}'
from collections import Counter
KIND = Counter(k for _, k in RENDER_LOG)
print('渲染分类:', dict(KIND))
out_html = ''.join(H)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(out_html)
print(f'OK -> {OUT}  ({len(out_html)//1024} KB, blocks={len(BLOCKS)}, terms={len(TERMS)}, '
      f'sections={len(SECTIONS)}, rounds={len(ROUND_SPANS)}, chains={CHAIN_TOTAL}, '
      f'覆盖={len(covered)}/{len(BLOCKS)})')
