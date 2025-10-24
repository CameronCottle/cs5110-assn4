import random
from collections import Counter
from typing import List, Tuple, Callable, Dict

NFTable = List[List[Tuple[float, float]]]
RowStrategy = Callable[[NFTable, List[Tuple[int, int]]], int]
ColStrategy = Callable[[NFTable, List[Tuple[int, int]]], int]

def simulate_repeated_play(
    nf_table: NFTable,
    row_strategy: RowStrategy,
    col_strategy: ColStrategy,
    rounds: int = 50,
    seed: int = 0,
    label: str = "Tit-for-Tat vs ?"
) -> Dict[str, object]:
    random.seed(seed)
    history: List[Tuple[int, int]] = []
    row_payoffs: List[float] = []
    col_payoffs: List[float] = []

    for t in range(rounds):
        r = row_strategy(nf_table, history)
        c = col_strategy(nf_table, history)
        a, b = nf_table[r][c]
        history.append((r, c))
        row_payoffs.append(float(a))
        col_payoffs.append(float(b))

    outcome_counts = Counter(history)
    most_common_outcome, freq = outcome_counts.most_common(1)[0]
    avg_row = sum(row_payoffs) / rounds
    avg_col = sum(col_payoffs) / rounds

    print(f"\n=== Repeated Play: {label} ===")
    print(f"Rounds: {rounds}")
    print(f"Average payoffs -> Row: {avg_row:.3f}, Col: {avg_col:.3f}")
    print(f"Most common outcome: {most_common_outcome} occurred {freq}/{rounds} rounds")
    print(f"Final outcome: {history[-1]}")
    return {
        "label": label,
        "rounds": rounds,
        "avg_row_payoff": avg_row,
        "avg_col_payoff": avg_col,
        "most_common_outcome": most_common_outcome,
        "most_common_frequency": freq,
        "final_outcome": history[-1],
        "history": history,
    }

# Row TFT
def row_tit_for_tat_2x2(nf_table, history, coop_index=0, defect_index=1) -> int:
    if not history:
        return coop_index
    _, last_col = history[-1]
    # mirror last_col; we assume actions are indexed 0 (C) and 1 (D)
    return last_col if last_col in (coop_index, defect_index) else coop_index

# Column TFT
def col_tit_for_tat_2x2(nf_table, history, coop_index=0, defect_index=1) -> int:
    if not history:
        return coop_index
    last_row, _ = history[-1]
    return last_row if last_row in (coop_index, defect_index) else coop_index


def row_always_defect_2x2(nf_table, history, defect_index=1) -> int:
    return defect_index

def col_always_defect_2x2(nf_table, history, defect_index=1) -> int:
    return defect_index

# Row Grim Trigger
def row_grim_trigger_2x2(nf_table, history, coop_index=0, defect_index=1) -> int:
    if not history:
        return coop_index
    col_ever_defected = any(c == defect_index for _, c in history)
    return defect_index if col_ever_defected else coop_index

# Column Grim Trigger
def col_grim_trigger_2x2(nf_table, history, coop_index=0, defect_index=1) -> int:
    if not history:
        return coop_index
    row_ever_defected = any(r == defect_index for r, _ in history)
    return defect_index if row_ever_defected else coop_index

def best_response_rows_to_col(nf_table, col):
    vals = [float(nf_table[r][col][0]) for r in range(len(nf_table))]
    mx = max(vals)
    return [r for r, v in enumerate(vals) if v == mx]

def best_response_cols_to_row(nf_table, row):
    vals = [float(nf_table[row][c][1]) for c in range(len(nf_table[0]))]
    mx = max(vals)
    return [c for c, v in enumerate(vals) if v == mx]

# if last row action was a best response to last column action -> stay; else shift to a BR
def row_win_stay_lose_shift(nf_table, history) -> int:
    if not history:
        return 0  # default start
    last_r, last_c = history[-1]
    brs = best_response_rows_to_col(nf_table, last_c)
    return last_r if last_r in brs else brs[0]

# if last column action was a best response to last row action -> stay; else shift to a BR
def col_win_stay_lose_shift(nf_table, history) -> int:
    if not history:
        return 0
    last_r, last_c = history[-1]
    brs = best_response_cols_to_row(nf_table, last_r)
    return last_c if last_c in brs else brs[0]

def row_random(nf_table, history):
    return random.randrange(len(nf_table))

def col_random(nf_table, history):
    return random.randrange(len(nf_table[0]))
