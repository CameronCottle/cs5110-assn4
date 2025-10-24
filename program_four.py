from simulator import (
    simulate_repeated_play,
    row_tit_for_tat_2x2, col_tit_for_tat_2x2,
    row_always_defect_2x2, col_always_defect_2x2,
     row_grim_trigger_2x2, col_grim_trigger_2x2,
    row_win_stay_lose_shift, col_win_stay_lose_shift,
    row_random, col_random
)

# function to parse the file and return a 2D array containing the normal form table
def get_nf_table_from_file(filename):
    with open(filename, "r", encoding="utf-8") as f:
        text = f.read()

    # ignore blank lines
    numbers = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        for number in line.split():
            val = number if ('.' in number or 'e' in number.lower()) else number
            numbers.append(val)

    rows = int(numbers[0])
    columns = int(numbers[1])
    need = rows * columns

    flatA = numbers[2 : 2 + need]
    flatB = numbers[2 + need : 2 + 2*need]

    # build 2D table
    table = []
    for i in range(rows):
        row_pairs = []
        for j in range(columns):
            a = flatA[i * columns + j]
            b = flatB[i * columns + j]
            row_pairs.append((a, b))
        table.append(row_pairs)
    return table


# return pairs (i, k) where row i is strictly dominated by row k
def strongly_dominated_rows(nf_table):
    n = len(nf_table)
    m = len(nf_table[0])
    dominated = []
    for i in range(n):
        for k in range(n):
            if i == k: 
                continue
            if all(nf_table[i][j] < nf_table[k][j] for j in range(m)):
                dominated.append((i, k))
    return dominated

# return pairs (j, k) where column j is strictly dominated by column k
def strongly_dominated_columns(nf_table):
    n = len(nf_table)
    m = len(nf_table[0])
    sDominated = []
    for j in range(m):
        for k in range(m):
            if j == k:
                continue
            if all(nf_table[i][j] < nf_table[i][k] for i in range(n)):
                sDominated.append((j, k))
    return sDominated

# return pairs (i, k) where row i is weakly dominated by row k
def weakly_dominated_rows(nf_table):
    n = len(nf_table)
    m = len(nf_table[0])
    wDominated = []
    for i in range(n):
        for k in range(n):
            if i == k:
                continue
            if all(nf_table[i][j] <= nf_table[k][j] for j in range(m)) and any(nf_table[i][j] < nf_table[k][j] for j in range(m)):
                wDominated.append((i, k))
    return wDominated

# return pairs (j, k) where column j is weakly dominated by column k
def weakly_dominated_columns(nf_table):
    n = len(nf_table)
    m = len(nf_table[0])
    wDominated = []
    for j in range(m):
        for k in range(m):
            if j == k:
                continue
            if all(nf_table[i][j] <= nf_table[i][k] for i in range(n)) and any(nf_table[i][j] < nf_table[i][k] for i in range(n)):
                wDominated.append((j, k))
    return wDominated
# for each column j, return the list of row indices that maximize A[i][j]
def best_rows_by_column(nf_table):
    n, m = len(nf_table), len(nf_table[0])
    bestRows = []
    for j in range(m):
        columnA = [nf_table[i][j][0] for i in range(n)]
        mx = max(columnA)
        bestRows.append([i for i, v in enumerate(columnA) if v == mx])
    return bestRows

# for each row i, return the list of column indices that maximize B[i][j]
def best_cols_by_row(nf_table):
    n = len(nf_table) 
    m = len(nf_table[0])
    bestCols = []
    for i in range(n):
        rowB = [nf_table[i][j][1] for j in range(m)]
        mx = max(rowB)
        bestCols.append([j for j, v in enumerate(rowB) if v == mx])
    return bestCols

# return all (i, j) where:
#   - i is a best response to column j for the row player (maximizes A[:, j])
#   - j is a best response to row i for the column player (maximizes B[i, :])
def pure_nash(nf_table):
    n = len(nf_table)
    m = len(nf_table[0])
    bestRows = best_rows_by_column(nf_table)
    bestCols = best_cols_by_row(nf_table)
    nash = []
    for i in range(n):
        for j in range(m):
            if i in bestRows[j] and j in bestCols[i]:
                nash.append((i, j))
    return nash

# return all (i, j) that are NOT Pareto-dominated by any other (p, q).
# (p, q) Pareto-dominates (i, j) iff:
# A[p,q] >= A[i,j] AND B[p,q] >= B[i,j], with at least one strict.
def pareto_optimal(nf_table):
    pts = []
    for r in range(len(nf_table)):
        for c in range(len(nf_table[0])):
            row_payoff, col_payoff = nf_table[r][c]
            row_payoff = float(row_payoff)
            col_payoff = float(col_payoff)
            pts.append((r, c, row_payoff, col_payoff))

    pareto_cells = []
    best_col_so_far = -999

    for r, c, row_payoff, col_payoff in pts:
        if col_payoff >= best_col_so_far:
            pareto_cells.append((r, c))
            if col_payoff > best_col_so_far:
                best_col_so_far = col_payoff

    return pareto_cells

def maximin_row(nf_table):
    bestRow = -1
    bestValue = None
    for r, row in enumerate(nf_table):
        minRow = float("inf")
        for cell in row:
            x = float(cell[0])
            if x < minRow:
                minRow = x

        if bestValue is None or minRow > bestValue:
            bestValue = minRow
            bestRow = r
    return bestRow, float(bestValue)

def maximin_col(nf_table):
    bestCol = -1
    bestValue = None

    numRows = len(nf_table)
    numCols = len(nf_table[0])

    for c in range(numCols):
        minCol = float("inf")
        for r in range(numRows):
            y = float(nf_table[r][c][1])  # (A,B) -> take B for column player
            if y < minCol:
                minCol = y

        if bestValue is None or minCol > bestValue:
            bestValue = minCol
            bestCol = c

    return bestCol, float(bestValue)

def process_and_report(input_name="(unknown)", run_repeated=True):
    nf_table = get_nf_table_from_file(input_name)

    # Numeric labels: rows 1..n, cols 1..m
    rows = len(nf_table)
    cols = len(nf_table[0])
    row_labels = [str(i+1) for i in range(rows)]
    col_labels = [str(j+1) for j in range(cols)]

    print(f"Input file used: {input_name}\n")

    # Strongly Dominated
    s_cols_pairs = strongly_dominated_columns(nf_table)  # [(j,k)]
    s_rows_pairs = strongly_dominated_rows(nf_table)     # [(i,k)]
    s_cols_removed = sorted({j for (j, _) in s_cols_pairs})
    s_rows_removed = sorted({i for (i, _) in s_rows_pairs})

    print("Strongly Dominated Strategies:")
    if s_cols_removed:
        print("Remove column " + ",".join(col_labels[j] for j in s_cols_removed) + ".")
    elif s_rows_removed:
        print("Remove row " + ",".join(row_labels[i] for i in s_rows_removed) + ".")
    else:
        print("None.")

    # --- Weakly Dominated Strategies (explicit rows/columns) ---
    w_cols_pairs = weakly_dominated_columns(nf_table)
    w_rows_pairs = weakly_dominated_rows(nf_table)
    w_cols_removed = sorted({j for (j, _) in w_cols_pairs})

    print("Weakly Dominated Strategies:")
    if w_cols_removed:
        noun = "column" if len(w_cols_removed) == 1 else "columns"
        print("Eliminate " + noun + " " + ",".join(col_labels[j] for j in w_cols_removed))

        # reduce columns and check if any row becomes weakly dominated now
        kept_cols = [j for j in range(cols) if j not in w_cols_removed]
        if kept_cols:
            reduced = [[nf_table[i][j] for j in kept_cols] for i in range(rows)]
            w_rows_pairs_reduced = weakly_dominated_rows(reduced)
            w_rows_removed_reduced = sorted({i for (i, _) in w_rows_pairs_reduced})
            if w_rows_removed_reduced:
                noun2 = "row" if len(w_rows_removed_reduced) == 1 else "rows"
                print("Now can eliminate " + noun2 + " " + ",".join(row_labels[i] for i in w_rows_removed_reduced))
    elif w_rows_pairs:
        w_rows_removed = sorted({i for (i, _) in w_rows_pairs})
        noun = "row" if len(w_rows_removed) == 1 else "rows"
        print("Eliminate " + noun + " " + ",".join(row_labels[i] for i in w_rows_removed))
    else:
        print("None.")


    # Pure Strategy Equilibria
    psne = pure_nash(nf_table)
    psne_names = ", ".join(f"{row_labels[i]}{col_labels[j]}" for (i, j) in psne) if psne else "None"
    print("Pure Strategy Equilibria: " + psne_names)

    # Pareto Optimal
    po = pareto_optimal(nf_table)
    po_names = ", ".join(f"{row_labels[i]}{col_labels[j]}" for (i, j) in po) if po else "None"
    print("Pareto Optimal: " + po_names)

    # Minmax (only if you have minimax_row/minimax_col defined)
    try:
        r_minmax = minimax_row(nf_table)
        c_minmax = minimax_col(nf_table)
        r_choice = r_minmax[0] if isinstance(r_minmax, tuple) else r_minmax
        c_choice = c_minmax[0] if isinstance(c_minmax, tuple) else c_minmax
        print("Minmax Strategy: Row Player Choose " + row_labels[r_choice])
        print("Column Player Choose " + col_labels[c_choice])
    except NameError:
        pass
    except Exception:
        pass

    # Maximin
    ri, r_val = maximin_row(nf_table)
    cj, c_val = maximin_col(nf_table)
    print("Maximin Strategy: Row Player choose " + row_labels[ri])
    print("Column Player Choose " + col_labels[cj])

    # Repeated Play (hard-coded demos; assumes 2x2 if enabled)
    if run_repeated:
        if rows == 2 and cols == 2:
            print("\n******Repeated Play******")
            ROUNDS = 100
            SEED_BASE = 1000  # reproducible but distinct seeds

            # strategy registries (row/col versions)
            ROW_STRATS = {
                "TFT": row_tit_for_tat_2x2,
                "Grim": row_grim_trigger_2x2,
                "WSLS": row_win_stay_lose_shift,
                "Always-Defect": row_always_defect_2x2,
                "Random": row_random,
            }
            COL_STRATS = {
                "TFT": col_tit_for_tat_2x2,
                "Grim": col_grim_trigger_2x2,
                "WSLS": col_win_stay_lose_shift,
                "Always-Defect": col_always_defect_2x2,
                "Random": col_random,
            }

            match_id = 0
            for r_name, r_fn in ROW_STRATS.items():
                for c_name, c_fn in COL_STRATS.items():
                    simulate_repeated_play(
                        nf_table,
                        row_strategy=r_fn,
                        col_strategy=c_fn,
                        rounds=ROUNDS,
                        seed=SEED_BASE + match_id,
                        label=f"{r_name} (row) vs {c_name} (col)"
                    )
                    match_id += 1
        else:
            print("\nRepeated Play: (skipped — hard-coded strategies assume a 2×2 game)")




process_and_report(input_name="prog4A.txt", run_repeated=False)
print("=========================================================")
process_and_report(input_name="prog4B.txt", run_repeated=False)
print("=========================================================")
process_and_report(input_name="prog4C.txt", run_repeated=False)
print("=========================================================")
process_and_report(input_name="prog4D.txt", run_repeated=True)

