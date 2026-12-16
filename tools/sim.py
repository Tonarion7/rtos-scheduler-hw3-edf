"""rm_sched_hw.c 의 스케줄링 동작을 틱 단위로 그대로 흉내 내는 시뮬레이터.
policy='rm'  : 제공된 코드 (higher_prio = period, exec, id)
policy='edf' : 과제 3 수정 코드 (deadline, 같으면 period, exec, id)
"""
import sys
from fractions import Fraction

T_NONE, T_READY, T_RUNNING, T_WAITING = 0, 1, 2, 3


def simulate(tasks, n_ticks, policy="rm", log=False):
    """tasks: [(period, exec_ticks), ...] (태스크 1부터 순서대로)"""
    n = len(tasks)
    P = [0] + [p for p, _ in tasks]
    E = [0] + [e for _, e in tasks]
    remain = [0] + E[1:]
    state = [T_RUNNING] + [T_READY] * n
    pending = [0] * (n + 1)
    miss = [0] * (n + 1)
    dl = [0] + P[1:]
    lines = []
    col = []  # col[k] = tick k~k+1 동안 CPU를 가진 태스크
    tick = 0

    def L(s):
        lines.append(f"[{tick:04d}] {s}")

    def higher(a, b):
        if policy == "edf" and dl[a] != dl[b]:
            return dl[a] < dl[b]
        if P[a] != P[b]:
            return P[a] < P[b]
        if E[a] != E[b]:
            return E[a] < E[b]
        return a < b

    def pick():
        best = 0
        for i in range(1, n + 1):
            if state[i] not in (T_READY, T_RUNNING):
                continue
            if best == 0 or higher(i, best):
                best = i
        return best

    cur = 0

    def resched():
        nonlocal cur
        nxt = pick()
        if nxt != cur:
            L(f"CONTEXT SWITCH TO {nxt}")
            if state[cur] == T_RUNNING:
                state[cur] = T_READY
            state[nxt] = T_RUNNING
            cur = nxt
            # 새 작업을 시작하는 경우 START 출력 (remain == exec 이고 아직 시작 안함)
        return nxt

    started = [False] * (n + 1)

    def maybe_start():
        if cur != 0 and not started[cur]:
            started[cur] = True
            L(f"TASK {cur} START")

    resched()
    maybe_start()
    first_miss = None
    for tick in range(1, n_ticks + 1):
        c = cur
        finishing = False
        if c != 0 and remain[c] > 0:
            remain[c] -= 1
            finishing = remain[c] == 0
        for i in range(1, n + 1):
            if tick % P[i] != 0:
                continue
            if state[i] == T_WAITING:
                state[i] = T_READY
                remain[i] = E[i]
                dl[i] = tick + P[i]
            elif remain[i] == 0:
                pending[i] = 1
                dl[i] = tick + P[i]
            else:
                miss[i] += 1
                dl[i] = tick + P[i]
                L(f"TASK {i} DEADLINE MISS-MISS-MISS-MISS-MISS-MISS-MISS {miss[i]}")
                if first_miss is None:
                    first_miss = (tick, i)
        col.append(c)
        if finishing:
            L(f"TASK {c} END")
            started[c] = False
            if pending[c]:
                pending[c] = 0
                remain[c] = E[c]
            else:
                state[c] = T_WAITING
            resched()
            maybe_start()
        else:
            resched()
            maybe_start()
    return dict(miss=miss[1:], first_miss=first_miss, lines=lines, col=col)


def util(tasks):
    return sum(Fraction(e, p) for p, e in tasks)


def ascii_chart(tasks, col):
    out = []
    for i in range(1, len(tasks) + 1):
        out.append(f"T{i} " + "".join("#" if c == i else "." for c in col))
    return "\n".join(out)


if __name__ == "__main__":
    import json
    tasks = json.loads(sys.argv[1])
    pol = sys.argv[2]
    nt = int(sys.argv[3])
    r = simulate(tasks, nt, pol)
    print("U =", float(util(tasks)), " miss =", r["miss"], " first =", r["first_miss"])
    print(ascii_chart(tasks, r["col"]))
    if len(sys.argv) > 4:
        print("\n".join(r["lines"]))
