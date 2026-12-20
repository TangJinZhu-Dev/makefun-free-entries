#!/usr/bin/env python3
"""Futoshiki solver: bitmask domains, queue-driven propagation, MRV search.

Reads a batch of puzzles from /input/<id>.in (or MAKEFUN_INPUT_DIR) and
writes solved grids to /output/<id>.out (or MAKEFUN_OUTPUT_DIR). When run
by hand with no /input directory present, reads stdin and writes stdout.
Standard library only, deterministic.
"""

import os
import sys


def solve_puzzle(n, givens, ineqs):
    """Solve one Futoshiki puzzle. givens: list of n*n ints (0 = empty).
    ineqs: list of (a, b) cell indices meaning grid[a] < grid[b].
    Returns list of n*n ints, or None if unsolvable."""
    ncells = n * n
    full = (1 << n) - 1

    # peers[c]: all cells sharing c's row or column (excluding c).
    peers = []
    for r in range(n):
        for c in range(n):
            ps = []
            for cc in range(n):
                if cc != c:
                    ps.append(r * n + cc)
            for rr in range(n):
                if rr != r:
                    ps.append(rr * n + c)
            peers.append(tuple(ps))
    peers = tuple(peers)

    # ineq_out[a] = cells b with a < b ; ineq_in[b] = cells a with a < b
    ineq_out = [[] for _ in range(ncells)]
    ineq_in = [[] for _ in range(ncells)]
    for a, b in ineqs:
        ineq_out[a].append(b)
        ineq_in[b].append(a)
    ineq_out = tuple(tuple(x) for x in ineq_out)
    ineq_in = tuple(tuple(x) for x in ineq_in)

    # lt_mask[v]: bits for values < v ; gt_mask[v]: bits for values > v
    lt_mask = [0] * (n + 2)
    gt_mask = [0] * (n + 2)
    for v in range(1, n + 1):
        lt_mask[v] = (1 << (v - 1)) - 1
        gt_mask[v] = full & ~((1 << v) - 1)
    lt_mask = tuple(lt_mask)
    gt_mask = tuple(gt_mask)

    def propagate(dom, queue):
        """Propagate constraints. queue: list of cell indices whose domain
        shrank. Returns False on contradiction."""
        inq = bytearray(ncells)
        for c in queue:
            inq[c] = 1
        q = queue
        pop = q.pop
        append = q.append
        while q:
            c = pop()
            inq[c] = 0
            m = dom[c]
            if m == 0:
                return False
            changed = False
            if m & (m - 1) == 0:
                # singleton: remove value from row/col peers
                bit = m
                for p in peers[c]:
                    dp = dom[p]
                    if dp & bit:
                        dp &= ~bit
                        if dp == 0:
                            return False
                        dom[p] = dp
                        if not inq[p]:
                            inq[p] = 1
                            append(p)
            # inequality bounds: for a < b, a < max(b), b > min(a)
            for b in ineq_out[c]:
                nm = m & lt_mask[dom[b].bit_length()]
                if nm != m:
                    if nm == 0:
                        return False
                    dom[c] = nm
                    m = nm
                    changed = True
            for a in ineq_in[c]:
                nm = m & gt_mask[(dom[a] & -dom[a]).bit_length()]
                if nm != m:
                    if nm == 0:
                        return False
                    dom[c] = nm
                    m = nm
                    changed = True
            # Only when this cell's own domain shrank do its inequality
            # partners' bounds change, so only then requeue them (and
            # requeue this cell itself so a newly-singleton value is
            # eliminated from its row/column peers).
            if changed:
                if not inq[c]:
                    inq[c] = 1
                    append(c)
                for b in ineq_out[c]:
                    if not inq[b]:
                        inq[b] = 1
                        append(b)
                for a in ineq_in[c]:
                    if not inq[a]:
                        inq[a] = 1
                        append(a)
        return True

    dom = [full] * ncells
    queue = []
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << (g - 1)
            queue.append(i)
    if not propagate(dom, queue):
        return None

    # Iterative DFS with MRV branching.
    stack = []
    while True:
        best = -1
        best_count = n + 1
        all_single = True
        for i in range(ncells):
            cnt = dom[i].bit_count()
            if cnt > 1:
                all_single = False
                if cnt < best_count:
                    best_count = cnt
                    best = i
                    if cnt == 2:
                        break
        if all_single:
            return [dom[i].bit_length() for i in range(ncells)]
        # branch on best cell, values ascending
        m = dom[best]
        vals = []
        mm = m
        while mm:
            lb = mm & -mm
            vals.append(lb.bit_length())
            mm ^= lb
        pushed = False
        for vi, v in enumerate(vals):
            saved = dom[:]
            dom[best] = 1 << (v - 1)
            if propagate(dom, [best]):
                stack.append((saved, best, vals[vi + 1:]))
                pushed = True
                break
            dom = saved
        if not pushed:
            # backtrack
            while stack:
                saved, cell, rest = stack.pop()
                tried = False
                for vi, v in enumerate(rest):
                    dom = saved[:]
                    dom[cell] = 1 << (v - 1)
                    if propagate(dom, [cell]):
                        stack.append((saved, cell, rest[vi + 1:]))
                        tried = True
                        break
                if tried:
                    break
            else:
                return None


def parse_input(text):
    nums = list(map(int, text.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    puzzles = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        puzzles.append((n, givens, ineqs))
    return puzzles


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    in_file = None
    out_file = None
    if in_dir is None and os.path.isdir("/input"):
        in_dir = "/input"
    if out_dir is None and os.path.isdir("/output"):
        out_dir = "/output"
    if in_dir is not None:
        files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if files:
            in_file = os.path.join(in_dir, files[0])
            out_name = files[0][:-3] + ".out"
            out_file = os.path.join(out_dir or "/output", out_name)
    if in_file is not None:
        with open(in_file, "r") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    puzzles = parse_input(text)
    out_lines = []
    for n, givens, ineqs in puzzles:
        sol = solve_puzzle(n, givens, ineqs)
        if sol is None:
            # Should not happen (unique solution promised); write zeros.
            sol = [0] * (n * n)
        for r in range(n):
            out_lines.append(" ".join(str(sol[r * n + c]) for c in range(n)))

    out_text = "\n".join(out_lines) + "\n"
    if out_file is not None:
        os.makedirs(os.path.dirname(out_file), exist_ok=True)
        with open(out_file, "w") as fh:
            fh.write(out_text)
    else:
        sys.stdout.write(out_text)


if __name__ == "__main__":
    main()
