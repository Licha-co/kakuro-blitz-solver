import os
from itertools import combinations, permutations

COMBOS = {}
for _ln in range(2, 10):
    for _c in combinations(range(1, 10), _ln):
        _m = 0
        for _d in _c:
            _m |= 1 << _d
        COMBOS.setdefault((_ln, sum(_c)), []).append(_m)


def solve(lines):
    rows = [ln.split(' ') for ln in lines]
    R = len(rows)
    C = len(rows[0])
    idx = {}
    cells = []
    for r in range(R):
        row = rows[r]
        for c in range(C):
            if row[c] == '.':
                idx[(r, c)] = len(cells)
                cells.append((r, c))
    n = len(cells)
    run_members = []
    run_combos = []
    cell_runs = [[] for _ in range(n)]
    for r in range(R):
        row = rows[r]
        for c in range(C):
            cell = row[c]
            if cell == '.':
                continue
            bs = cell.find('\\')
            down = cell[:bs]
            across = cell[bs + 1:]
            if across:
                members = []
                cc = c + 1
                while cc < C and rows[r][cc] == '.':
                    members.append(idx[(r, cc)])
                    cc += 1
                ri = len(run_members)
                run_members.append(tuple(members))
                run_combos.append(COMBOS[(len(members), int(across))])
                for m in members:
                    cell_runs[m].append(ri)
            if down:
                members = []
                rr = r + 1
                while rr < R and rows[rr][c] == '.':
                    members.append(idx[(rr, c)])
                    rr += 1
                ri = len(run_members)
                run_members.append(tuple(members))
                run_combos.append(COMBOS[(len(members), int(down))])
                for m in members:
                    cell_runs[m].append(ri)
    nruns = len(run_members)

    def propagate(cand, live, queue):
        inq = bytearray(nruns)
        for ri in queue:
            inq[ri] = 1
        qi = 0
        while qi < len(queue):
            ri = queue[qi]
            qi += 1
            inq[ri] = 0
            members = run_members[ri]
            combos = run_combos[ri]
            used = 0
            open_cells = []
            for m in members:
                cm = cand[m]
                if cm & (cm - 1) == 0:
                    if used & cm:
                        return None
                    used |= cm
                else:
                    open_cells.append(m)
            if not open_cells:
                if used not in combos:
                    return None
                continue
            union = 0
            inter = 0x3FE
            new_live = []
            append = new_live.append
            for ci in live[ri]:
                combo = combos[ci]
                if combo & used != used:
                    continue
                rest = combo & ~used
                for m in open_cells:
                    if not cand[m] & rest:
                        break
                else:
                    append(ci)
                    union |= rest
                    inter &= rest
            if not new_live:
                return None
            live[ri] = new_live
            changed = []
            for m in open_cells:
                new = cand[m] & union
                if not new:
                    return None
                if new != cand[m]:
                    cand[m] = new
                    changed.append(m)
            must = inter
            while must:
                bit = must & -must
                must ^= bit
                spot = -1
                for m in open_cells:
                    if cand[m] & bit:
                        if spot >= 0:
                            spot = -2
                            break
                        spot = m
                if spot == -1:
                    return None
                if spot >= 0 and cand[spot] != bit:
                    cand[spot] = bit
                    changed.append(spot)
            for m in changed:
                for rj in cell_runs[m]:
                    if rj != ri and not inq[rj]:
                        inq[rj] = 1
                        queue.append(rj)
        return cand, live

    def search(cand, live, queue):
        res = propagate(cand, live, queue)
        if res is None:
            return None
        cand, live = res
        best = -1
        best_pop = 10
        for i in range(n):
            ci = cand[i]
            if ci & (ci - 1):
                p = ci.bit_count()
                if p < best_pop:
                    best_pop = p
                    best = i
                    if p == 2:
                        break
        if best < 0:
            return cand
        m = cand[best]
        while m:
            bit = m & -m
            m ^= bit
            cand2 = cand[:]
            cand2[best] = bit
            live2 = [l[:] for l in live]
            res = search(cand2, live2, list(cell_runs[best]))
            if res is not None:
                return res
        return None

    sol = search([0x3FE] * n,
                 [list(range(len(run_combos[i]))) for i in range(nruns)],
                 list(range(nruns)))
    out_rows = [row[:] for row in rows]
    for i, (r, c) in enumerate(cells):
        out_rows[r][c] = str(sol[i].bit_length() - 1)
    return '\n'.join(' '.join(row) for row in out_rows)


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    for name in os.listdir(in_dir):
        if not name.endswith('.in'):
            continue
        with open(os.path.join(in_dir, name), 'rb') as f:
            data = f.read().decode()
        puzzles = data.strip('\n').split('\n\n')
        solved = [solve(p.split('\n')) for p in puzzles]
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as f:
            f.write('\n\n'.join(solved) + '\n')


if __name__ == '__main__':
    main()
