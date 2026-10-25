#!/usr/bin/env python3
"""把 原文/译文 配对的 markdown 文件中过度零碎的段落按语义合并回去。

与 split-paired（长段切短）互为逆向操作。设计沿用 split-paired 的分工：
- 脚本做确定性工作：解析配对、识别偈颂/结构块（永不合并）、划分决策组、
  校验 merges.json（编号合法、区间连续不重叠、合并块长度硬上限）、
  重组文件、端到端字符流校验
- LLM 只做语义决策：每组内哪些连续段属于同一语义单元、应当合并
- 三步流程：prepare → LLM 写 merges.json → apply

文件格式约定（split/{N}.md）:
    - 第一行为 '# ' 主标题
    - 原文段（普通段落）后紧跟引用块译文 '> ...'，一一对应
    - 【经】/【论】为结构块（原文为【...】的配对），原样保留
    - 偈颂为连续多行段落（或含全角空格 　），永不参与合并
    - 无译文的孤立段落原样保留

merges.json 格式（LLM 写，每个决策组一个键，一个不能漏）:
    {
      "G1": ["P2-P3"],
      "G2": [],
      "G3": ["P5-P8", "P10-P11"]
    }
    - 值为合并区间列表；每个区间展开为 ≥2 个组内连续编号的段，合并为一段
    - 空列表表示该组全部保持原样
    - 未被任何区间覆盖的段保持独立

用法:
    python3 merge_fragments.py prepare <start> <end> [--split-dir DIR] [--work-dir DIR] [--frag N]
    python3 merge_fragments.py apply    <start> <end> [--split-dir DIR] [--work-dir DIR] [--max-out N] [--force]

退出码:
    0 - 全部通过
    1 - 校验失败或文件缺失
    2 - 参数错误
"""

import argparse
import json
import os
import re
import sys

FRAG_DEFAULT = 100     # 零碎段阈值：原文 ≤ 此字数的段视为零碎（组须含零碎段才进入决策）
ANCHOR_DEFAULT = 160   # 锚点：≥ 此字数的段后切组（长段自身无需再合并）
MAXSEG_DEFAULT = 12    # 组内段数上限（超过则强切）
MAX_OUT_DEFAULT = 400  # 合并后原文块硬上限
T_PREVIEW = 40         # groups.txt 中译文预览长度

INDENT_CHARS = '　'    # 全角空格，偈颂特征
BRACKET_RE = re.compile(r'^【[^】]*】$')
OID_RE = re.compile(r'^P(\d+)$')
ORANGE_RE = re.compile(r'^P(\d+)-P(\d+)$')


# ============================================================
# 解析
# ============================================================

def read_file(path):
    """读取文件，返回 (text, had_bom)。"""
    with open(path, 'rb') as f:
        raw = f.read()
    had_bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw.decode('utf-8-sig')
    return text, had_bom


def write_file(path, text, had_bom):
    with open(path, 'w', encoding='utf-8-sig' if had_bom else 'utf-8') as f:
        f.write(text)


def split_blocks(text):
    """按空行分块，保留每块的原始文本（去首尾空白）。"""
    blocks = []
    for b in re.split(r'\n\s*\n+', text):
        b = b.strip('\n').strip()
        if b:
            blocks.append(b)
    return blocks


def is_translation(block):
    """译文段：引用块，以 > 开头。"""
    s = block.strip()
    return s.startswith('>')


def translation_inner(t_block):
    """去掉引用标记，返回译文内文。"""
    lines = t_block.strip().split('\n')
    inner = '\n'.join(ln[1:].lstrip() if ln.startswith('>') else ln for ln in lines)
    return inner.strip()


def is_verse(o_block):
    """偈颂判定：连续多行段落，或含全角空格。永不参与合并。"""
    if '\n' in o_block:
        return True
    if INDENT_CHARS in o_block:
        return True
    return False


def parse_text(text):
    """解析为条目列表。

    条目类型:
      heading - '# ' 标题
      pair    - (o_block, t_block) 原文/译文配对
      solo    - 无配对的独立段落（原文或孤立引用块）
    """
    blocks = split_blocks(text)
    items = []

    pending_o = None
    for idx, block in enumerate(blocks):
        if idx == 0 and block.startswith('# '):
            items.append({'type': 'heading', 'raw': block})
            continue

        if is_translation(block):
            if pending_o is not None:
                items.append({'type': 'pair', 'o': pending_o, 't': block})
                pending_o = None
            else:
                items.append({'type': 'solo', 'raw': block})
        else:
            if pending_o is not None:
                items.append({'type': 'solo', 'raw': pending_o})
            pending_o = block

    if pending_o is not None:
        items.append({'type': 'solo', 'raw': pending_o})

    return items


def parse_file(path):
    text, had_bom = read_file(path)
    return parse_text(text), had_bom


def annotate_items(items):
    """为配对编号（P1, P2...）并分类。prepare 和 apply 共用，保证编号一致。"""
    pair_idx = 0
    stats = {'pairs': 0, 'prose': 0, 'verses': 0, 'brackets': 0, 'frag': 0}
    for it in items:
        if it['type'] != 'pair':
            continue
        pair_idx += 1
        it['pid'] = f'P{pair_idx}'
        stats['pairs'] += 1
        if BRACKET_RE.match(it['o']):
            it['ptype'] = 'bracket'
            stats['brackets'] += 1
        elif is_verse(it['o']):
            it['ptype'] = 'verse'
            stats['verses'] += 1
        else:
            it['ptype'] = 'prose'
            stats['prose'] += 1
    return stats


def build_groups(items, frag, anchor, maxseg):
    """把连续的 prose 配对链划分为决策组。

    硬边界（断链）：heading、solo、偈颂配对、【经】【论】配对。
    链内先在锚点段（≥anchor 字）后切分，再按段数上限强切。
    只返回至少含一个零碎段（≤frag 字）的组。
    返回 [(gid, [pair_item...])]，并为组内 pair 标注 gid。
    """
    runs, cur = [], []
    for it in items:
        if it['type'] == 'pair' and it.get('ptype') == 'prose':
            cur.append(it)
        else:
            if cur:
                runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)

    groups = []
    gid = 0
    for run in runs:
        if not any(len(p['o']) <= frag for p in run):
            continue
        chunks, g = [], []
        for p in run:
            g.append(p)
            if len(p['o']) >= anchor:
                chunks.append(g)
                g = []
        if g:
            chunks.append(g)
        for c in chunks:
            parts = [c[i:i + maxseg] for i in range(0, len(c), maxseg)]
            for part in parts:
                gid += 1
                gid_s = f'G{gid}'
                for p in part:
                    p['gid'] = gid_s
                groups.append((gid_s, part))
    return groups


# ============================================================
# 工具
# ============================================================

def strip_ws(text):
    """去除所有空白（含全角空格、换行），用于字符流比较。"""
    return ''.join(ch for ch in text if not ch.isspace() and ch not in INDENT_CHARS)


def parse_range(s):
    """解析 'P5' 或 'P5-P8'，返回 [编号...]；非法返回 None。"""
    s = s.strip()
    m = OID_RE.match(s)
    if m:
        return [int(m.group(1))]
    m = ORANGE_RE.match(s)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        if a >= b:
            return None
        return list(range(a, b + 1))
    return None


def groups_meta(groups):
    """组的结构摘要，存入 meta.json 供 apply 校验文件未被改动。"""
    return {gid: [part[0]['pid'], part[-1]['pid'], len(part)] for gid, part in groups}


# ============================================================
# prepare
# ============================================================

def prepare_one(n, split_dir, work_dir, frag, anchor, maxseg):
    path = os.path.join(split_dir, f'{n}.md')
    if not os.path.exists(path):
        return None, f'缺失 {path}'

    items, had_bom = parse_file(path)

    os.makedirs(work_dir, exist_ok=True)
    orig_text, _ = read_file(path)
    write_file(os.path.join(work_dir, f'{n}.orig.md'), orig_text, had_bom)

    stats = annotate_items(items)
    stats['frag'] = sum(1 for it in items
                        if it['type'] == 'pair' and it.get('ptype') == 'prose'
                        and len(it['o']) <= frag)
    groups = build_groups(items, frag, anchor, maxseg)

    out = [f'== 文件 {n}.md | 决策组 {len(groups)} | 配对 {stats["pairs"]} '
           f'(散文 {stats["prose"]}, 偈颂 {stats["verses"]}, 结构 {stats["brackets"]}) '
           f'| 零碎段(≤{frag}字) {stats["frag"]} ==']
    for gid, part in groups:
        total = sum(len(p['o']) for p in part)
        out.append('')
        out.append(f'== {gid} {part[0]["pid"]}-{part[-1]["pid"]} ({len(part)}段, 共{total}字) ==')
        for p in part:
            inner = translation_inner(p['t'])
            preview = inner if len(inner) <= T_PREVIEW else inner[:T_PREVIEW] + '……'
            out.append(f'{p["pid"]} ({len(p["o"])}字) {p["o"]}')
            out.append(f'  译({len(inner)}字): {preview}')

    with open(os.path.join(work_dir, f'{n}.groups.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')

    with open(os.path.join(work_dir, f'{n}.meta.json'), 'w', encoding='utf-8') as f:
        json.dump({'frag': frag, 'anchor': anchor, 'maxseg': maxseg,
                   'groups': groups_meta(groups)}, f, ensure_ascii=False)

    done = os.path.join(work_dir, f'{n}.done')
    if os.path.exists(done):
        os.remove(done)

    return {'groups': len(groups), 'pairs': stats['pairs'], 'frag': stats['frag']}, None


def cmd_prepare(args):
    if args.start > args.end:
        print(f'错误: start ({args.start}) 不能大于 end ({args.end})', file=sys.stderr)
        sys.exit(2)

    print('=' * 60)
    print(f'prepare: 文件 {args.start} ~ {args.end}, 零碎阈值 {args.frag} 字, '
          f'锚点 {args.anchor} 字, 组段数上限 {args.maxseg}')
    print('=' * 60)

    has_err = False
    for n in range(args.start, args.end + 1):
        stats, err = prepare_one(n, args.split_dir, args.work_dir,
                                 args.frag, args.anchor, args.maxseg)
        if err or stats is None:
            print(f'  [{n}] ✗ {err or "unknown error"}')
            has_err = True
            continue
        print(f'  [{n}] ✓ 决策组={stats["groups"]}, 配对={stats["pairs"]}, '
              f'零碎段={stats["frag"]}')

    print()
    print(f'groups 文件: {args.work_dir}/{{{args.start}}}.groups.txt ~ '
          f'{args.work_dir}/{{{args.end}}}.groups.txt')
    print('下一步：读取 groups.txt，按语义写 merges.json（每组合并区间列表，空列表=保持），')
    print(f'放到 {args.work_dir}/{{N}}.merges.json，然后运行 apply。')
    sys.exit(1 if has_err else 0)


# ============================================================
# apply
# ============================================================

def validate_merges(groups, merges, max_out):
    """校验 merges.json。返回 (errors, merge_map)。
    merge_map: pid -> 合并区间的段 pid 列表（组内所有被覆盖段）。"""
    errors = []
    merge_map = {}
    gmap = {gid: part for gid, part in groups}

    for gid, part in groups:
        if gid not in merges:
            errors.append(f'{gid}: 未出现在 merges.json 中（空组也须写 []）')
    for gid in merges:
        if gid not in gmap:
            errors.append(f'{gid}: 不存在（文件与 prepare 时不一致？）')
            continue
        part = gmap[gid]
        valid = [int(p['pid'][1:]) for p in part]
        lo, hi = valid[0], valid[-1]
        covered = []
        for rng in merges[gid]:
            if not isinstance(rng, str):
                errors.append(f'{gid}: 区间必须是字符串，如 "P5-P8"')
                continue
            idxs = parse_range(rng)
            if idxs is None:
                errors.append(f'{gid}: 区间格式错误 {rng!r}')
                continue
            if len(idxs) < 2:
                errors.append(f'{gid}: 区间 {rng} 少于 2 段，无需合并请勿写出')
                continue
            if idxs[0] < lo or idxs[-1] > hi:
                errors.append(f'{gid}: 区间 {rng} 超出组范围 P{lo}-P{hi}')
                continue
            covered.extend(idxs)
            for i in idxs:
                merge_map[f'P{i}'] = [f'P{x}' for x in idxs]
        if len(covered) != len(set(covered)):
            errors.append(f'{gid}: 区间之间存在重叠')

    # 合并块长度硬上限
    if not errors:
        by_first = {}
        for pid, members in merge_map.items():
            by_first[members[0]] = members
        items_by_pid = {}
        for gid, part in groups:
            for p in part:
                items_by_pid[p['pid']] = p
        for first, members in by_first.items():
            total = sum(len(items_by_pid[m]['o']) for m in members)
            if total > max_out:
                errors.append(f'{first}-……: 合并后 {total} 字，超过硬上限 {max_out} 字')

    return errors, merge_map


def rebuild_file(items, merge_map):
    """按合并决策重组文件内容。

    合并的配对：原文/译文分别拼接为新配对（成员均为普通单行段）。
    未合并的配对（含偈颂及其多行译文）：原样输出。
    """
    out = []
    consumed = set()
    by_pid = {p['pid']: p for p in items if p['type'] == 'pair'}
    for it in items:
        if it['type'] != 'pair':
            out.append(it['raw'])
            continue
        pid = it['pid']
        if pid in consumed:
            continue
        if pid in merge_map:
            members = merge_map[pid]
            o = ''.join(by_pid[m]['o'].strip() for m in members)
            t = ''.join(translation_inner(by_pid[m]['t']) for m in members)
            for m in members:
                consumed.add(m)
            out.append(o)
            out.append(f'> {t}')
        else:
            consumed.add(pid)
            out.append(it['o'])
            out.append(it['t'])
    # 规整：块间统一空行
    blocks = [b for b in (x.strip('\n').strip() for x in out) if b]
    return '\n\n'.join(blocks) + '\n'


def verify_rebuilt(orig_items, merge_map, new_text):
    """端到端校验：重组后的文本重新解析，逐项与原始条目对照。

    - 非 pair 条目必须原样出现且顺序不变
    - 未合并配对原样；合并区间变成 1 个配对，两侧拼接一致
    返回错误列表。
    """
    errors = []
    new_items = parse_text(new_text)
    by_pid = {p['pid']: p for p in orig_items if p['type'] == 'pair'}
    j = 0
    for it in orig_items:
        if it['type'] != 'pair':
            if j >= len(new_items) or new_items[j]['type'] != it['type'] \
                    or new_items[j].get('raw') != it.get('raw'):
                errors.append(f'结构不一致：{it["type"]} 条目丢失或被改动')
                return errors
            j += 1
            continue

        pid = it['pid']
        if pid in merge_map:
            members = merge_map[pid]
            if pid != members[0]:
                continue  # 区间内非首段，已在首段处校验
            if j >= len(new_items) or new_items[j]['type'] != 'pair':
                errors.append(f'{pid}: 合并后配对缺失')
                return errors
            o_new = new_items[j]['o']
            t_new = translation_inner(new_items[j]['t'])
            j += 1
            o_orig = ''.join(by_pid[m]['o'] for m in members)
            t_orig = ''.join(translation_inner(by_pid[m]['t']) for m in members)
            if strip_ws(o_new) != strip_ws(o_orig):
                errors.append(f'{members[0]}-…: 合并后原文与原拼接不一致')
            if strip_ws(t_new) != strip_ws(t_orig):
                errors.append(f'{members[0]}-…: 合并后译文与原拼接不一致')
        else:
            if j >= len(new_items) or new_items[j]['type'] != 'pair':
                errors.append(f'{pid or "?"}: 配对丢失')
                return errors
            if strip_ws(new_items[j]['o']) != strip_ws(it['o']) \
                    or strip_ws(translation_inner(new_items[j]['t'])) \
                    != strip_ws(translation_inner(it['t'])):
                errors.append(f'{pid or "?"}: 未合并配对内容被改动')
            j += 1

    if j != len(new_items):
        errors.append('重组后文件有多余内容')
    return errors


def apply_one(n, split_dir, work_dir, max_out, force):
    path = os.path.join(split_dir, f'{n}.md')
    merges_path = os.path.join(work_dir, f'{n}.merges.json')
    meta_path = os.path.join(work_dir, f'{n}.meta.json')
    done_path = os.path.join(work_dir, f'{n}.done')

    if os.path.exists(done_path) and not force:
        return False, '该文件已 apply 成功过（如需重跑请先 prepare，或 --force）'
    if not os.path.exists(merges_path):
        return False, '缺失 merges.json（尚无合并决策）'
    if not os.path.exists(meta_path):
        return False, '缺失 meta.json（请先运行 prepare）'

    with open(meta_path, 'r', encoding='utf-8') as f:
        meta = json.load(f)
    if not os.path.exists(path):
        return False, f'缺失 {path}'

    items, had_bom = parse_file(path)
    annotate_items(items)
    groups = build_groups(items, meta.get('frag', FRAG_DEFAULT),
                           meta.get('anchor', ANCHOR_DEFAULT),
                           meta.get('maxseg', MAXSEG_DEFAULT))

    # 文件与 prepare 时的一致性：组结构摘要必须完全一致
    if groups_meta(groups) != meta.get('groups'):
        return False, '文件与 prepare 时不一致（被改动过？），请重新 prepare'

    with open(merges_path, 'r', encoding='utf-8') as f:
        merges = json.load(f)

    errors, merge_map = validate_merges(groups, merges, max_out)
    if errors:
        return False, 'merges.json 校验失败:\n' + '\n'.join(f'    - {e}' for e in errors[:20])

    new_text = rebuild_file(items, merge_map)
    errors = verify_rebuilt(items, merge_map, new_text)
    if errors:
        return False, '重组校验失败:\n' + '\n'.join(f'    - {e}' for e in errors[:10])

    write_file(path, new_text, had_bom)
    with open(done_path, 'w', encoding='utf-8') as f:
        f.write('ok\n')

    n_ranges = sum(len(v) for v in merges.values())
    n_merged = len(merge_map)
    return True, f'合并 {n_ranges} 处，涉及 {n_merged} 段'


def cmd_apply(args):
    if args.start > args.end:
        print(f'错误: start ({args.start}) 不能大于 end ({args.end})', file=sys.stderr)
        sys.exit(2)

    print('=' * 60)
    print(f'apply: 文件 {args.start} ~ {args.end}, 合并块硬上限 {args.max_out} 字')
    print('=' * 60)

    has_fail = False
    for n in range(args.start, args.end + 1):
        ok, msg = apply_one(n, args.split_dir, args.work_dir, args.max_out, args.force)
        mark = '✓' if ok else '✗'
        print(f'  [{n}] {mark} {msg}')
        if not ok:
            has_fail = True

    sys.exit(1 if has_fail else 0)


# ============================================================
# 入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description='把 原文/译文 配对 md 文件中的零碎段落按语义合并'
    )
    subparsers = parser.add_subparsers(dest='command', required=True)

    for name, help_text in (('prepare', '解析配对并生成 groups.txt'),
                            ('apply', '应用 merges.json 并重组文件')):
        p = subparsers.add_parser(name, help=help_text)
        p.add_argument('start', type=int, help='起始文件号 (包含)')
        p.add_argument('end', type=int, help='结束文件号 (包含)')
        p.add_argument('--split-dir', default='split', help='配对 md 所在目录 (默认 split)')
        p.add_argument('--work-dir', default='.mergework', help='中间文件目录 (默认 .mergework)')
        if name == 'prepare':
            p.add_argument('--frag', type=int, default=FRAG_DEFAULT,
                           help=f'零碎段阈值：原文 ≤ 此字数视为零碎 (默认 {FRAG_DEFAULT})')
            p.add_argument('--anchor', type=int, default=ANCHOR_DEFAULT,
                           help=f'锚点段长度：≥ 此字数的段后切组 (默认 {ANCHOR_DEFAULT})')
            p.add_argument('--maxseg', type=int, default=MAXSEG_DEFAULT,
                           help=f'组内段数上限 (默认 {MAXSEG_DEFAULT})')
        else:
            p.add_argument('--max-out', type=int, default=MAX_OUT_DEFAULT,
                           help=f'合并后原文块硬上限 (默认 {MAX_OUT_DEFAULT})')
            p.add_argument('--force', action='store_true',
                           help='忽略 done 标记强制 apply')
        p.set_defaults(cmd=name)

    args = parser.parse_args()
    if args.cmd == 'prepare':
        cmd_prepare(args)
    elif args.cmd == 'apply':
        cmd_apply(args)


if __name__ == '__main__':
    main()
