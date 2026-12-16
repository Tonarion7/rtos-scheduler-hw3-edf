# 소형 선점형 RTOS 스케줄러 — EDF 구현 (시스템 소프트웨어 과제 3)

20233084 이원섭

제공된 Rate Monotonic(RM) 스케줄러 `rm_sched_hw.c` 를 **EDF (Earliest Deadline First)** 로 고친 코드입니다.
`edf_sched_hw.c` 파일 하나를 CPUlator 에 그대로 붙여 넣으면 실행됩니다.

## 파일

| 파일 | 내용 |
|---|---|
| `edf_sched_hw.c` | **제출 소스** — EDF 스케줄러 (기본 태스크 집합: 집합 A) |
| `rm_sched_hw.c` | 비교용 원본 (RM) |
| `examples/edf_setC.c` | EDF + 집합 C (main 의 네 줄만 다름) |
| `examples/rm_setA.c`, `rm_setB.c`, `rm_setC.c` | 원본 RM + 과제 2 의 집합 A, B 와 집합 C |
| `tools/sim.py` | 스케줄러 동작을 틱 단위로 흉내 내는 검증용 시뮬레이터 (실제 CPUlator 기록과 비교에 사용) |

## 실행 방법

1. https://cpulator.01xz.net/?sys=rv32-de10-lite 를 엽니다.
2. Editor 의 Language 를 **C** 로 바꾸고 `edf_sched_hw.c` 전체를 붙여 넣습니다.
3. Settings → Debugging Checks 에서 다음 다섯 항목의 체크를 끕니다.
   - Memory access to unallocated stack space
   - Interrupt nesting too deep
   - Interrupt clobbered sp, ra, or bad return
   - Interrupt clobbered a register
   - Interrupt handler executed too long
4. Compile and Load (F5) → Continue (F3)

## 바꾼 곳 (`/* [과제 3] EDF */` 주석)

| 위치 | 내용 |
|---|---|
| `tcb_t` | `unsigned int deadline;` — 지금 하는 일의 절대 deadline (틱) |
| `higher_prio()` | deadline 이 가까운 쪽이 우선 (`(int)(a - b) < 0`, tick_count 가 한 바퀴 돌아도 안전). 같으면 원래 RM 규칙 |
| `release_tasks()` | release 될 때마다 `deadline = tick_count + period` (WAITING / pending / miss 세 갈래 모두) |
| `create_task()` | `deadline = period` (틱 0 에 첫 release) |
| `main()` | 태스크 집합 A (기본), 집합 C 는 주석 |

miss 판정 코드(release 시각에 remain > 0)는 deadline = 주기이므로 그대로 둡니다.
miss 가 나면 deadline 을 새 주기로 옮겨, 늦은 태스크 하나가 계속 1등을 차지해 다른 태스크까지 연쇄 miss 를 내는 것을 막습니다.

## 실행 결과 (CPUlator 에서 직접 실행)

| 집합 | 주기 / 실행시간 (틱) | U | RM | EDF |
|---|---|---|---|---|
| A | 40/9, 34/6, 29/5, 24/5 | 0.7822 | 틱 40 태스크 1 MISS | MISS 없음 (틱 125 까지) |
| B | 40/9, 20/5, 10/3, 5/1 | 0.9750 | MISS 없음 (주기가 서로 배수) | — |
| C | 30/6, 20/4, 16/4, 12/4 | 0.9833 | 틱 30 태스크 1 MISS | MISS 없음 (틱 94 까지) |

집합 C 로 실행하려면 `examples/edf_setC.c` 를 쓰거나, `edf_sched_hw.c` 의 `main()` 에서 집합 A 의 네 줄 대신 주석 안의 집합 C 네 줄을 쓰면 됩니다.
