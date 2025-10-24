def get_nf_table_from_file(filename):
    with open(filename, "r", encoding="utf-8") as f:
        text = f.read()

    # gather numeric tokens (ints/floats), ignore blank lines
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

    # build 2D payoff table: each cell is (A[i][j], B[i][j])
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

A = get_nf_table_from_file("prog4A.txt")

print("1) Strongly dominated rows:", strongly_dominated_rows(A))
print("   Strongly dominated cols:", strongly_dominated_columns(A))

print("2) Weakly dominated rows:", weakly_dominated_rows(A))
print("   Weakly dominated cols:", weakly_dominated_columns(A))

print("3) Pure-strategy Nash equilibria:", pure_nash(A))

print("4) Pareto optimal:", pareto_optimal(A))

print("Cell (1,1):", A[1][1])  # expect (3, 4)
print("Cell (1,3):", A[1][3])  # expect (3, 4)

# def maximin_row(A: Matrix) -> Tuple[int, int]:
#     """Row index i that maximizes min_j A[i][j], and the value."""
#     best_i, best_val = -1, None
#     for i, row in enumerate(A):
#         val = min(row)
#         if best_val is None or val > best_val:
#             best_val = val
#             best_i = i
#     return best_i, best_val

# def maximin_col(B: Matrix) -> Tuple[int, int]:
#     """Column index j that maximizes min_i B[i][j], and the value."""
#     n, m = len(B), len(B[0])
#     best_j, best_val = -1, None
#     for j in range(m):
#         val = min(B[i][j] for i in range(n))
#         if best_val is None or val > best_val:
#             best_val = val
#             best_j = j
#     return best_j, best_val

# def pure_minimax_regret_row(A: Matrix) -> Tuple[int, int]:
#     """
#     Pure strategy that minimizes worst-case (max over columns) regret for the row player.
#     Regret(i, j) = (max over rows r of A[r][j]) - A[i][j].
#     Returns (row_index, worst_regret).
#     """
#     n, m = len(A), len(A[0])
#     best_by_col = [max(A[r][j] for r in range(n)) for j in range(m)]
#     best_i, best_worst = -1, None
#     for i in range(n):
#         worst = max(best_by_col[j] - A[i][j] for j in range(m))
#         if best_worst is None or worst < best_worst:
#             best_worst = worst
#             best_i = i
#     return best_i, best_worst

# def pure_minimax_regret_col(B: Matrix) -> Tuple[int, int]:
#     """
#     Pure strategy that minimizes worst-case (max over rows) regret for the column player.
#     Regret(i, j) = (max over columns c of B[i][c]) - B[i][j].
#     Returns (col_index, worst_regret).
#     """
#     n, m = len(B), len(B[0])
#     best_by_row = [max(B[i]) for i in range(n)]
#     best_j, best_worst = -1, None
#     for j in range(m):
#         worst = max(best_by_row[i] - B[i][j] for i in range(n))
#         if best_worst is None or worst < best_worst:
#             best_worst = worst
#             best_j = j
#     return best_j, best_worst

# def mixed_minimax_regret_rows_2xM(A: Matrix, steps: int = 1000) -> Tuple[float, float, List[float]]:
#     """
#     Very simple mixed minimax regret for the row player when there are exactly 2 rows.
#     We grid-search p in [0,1] for mixing on row0 (row1 gets 1-p).
#     Returns (p_best, worst_regret, regret_vector_at_p).
#     """
#     assert len(A) == 2, "This simple helper assumes 2 rows."
#     m = len(A[0])
#     best_by_col = [max(A[0][j], A[1][j]) for j in range(m)]
#     p_best, best_worst, best_vec = 0.0, None, None
#     for t in range(steps + 1):
#         p = t / steps  # prob(row0)
#         regrets = []
#         for j in range(m):
#             exp = p * A[0][j] + (1 - p) * A[1][j]
#             regrets.append(best_by_col[j] - exp)
#         worst = max(regrets)
#         if best_worst is None or worst < best_worst:
#             best_worst, p_best, best_vec = worst, p, regrets
#     return p_best, best_worst, best_vec

# # ---- Use the helpers on your prog4a.txt data ----

# A = [
#     [4,  4, -1, -1],
#     [0,  3,  0,  3],
# ]
# B = [
#     [3,  3, -1, -1],
#     [0,  4,  0,  4],
# ]

# print("A (row payoffs):", A)
# print("B (col payoffs):", B)
# print()

# print("1) Strongly dominated rows:", strong_row_dominance(A))
# print("   Strongly dominated cols:", strong_col_dominance(B))
# print()

# print("2) Weakly dominated rows:", weak_row_dominance(A))
# print("   Weakly dominated cols:", weak_col_dominance(B))
# print("   (Note: col 2 is strictly dominated by col 1 here, and col 0/3 are weakly dominated by col 1.)")
# print()

# print("3) Pure-strategy Nash equilibria:", pure_nash(A, B))
# print()

# print("4) Pareto-optimal outcomes:", pareto_optimal(A, B))
# print()

# ri, r_val = maximin_row(A)
# cj, c_val = maximin_col(B)
# print(f"5) Row maximin: row {ri} with value {r_val}")
# print(f"   Col maximin: col {cj} with value {c_val}")
# print()

# r_pure, r_pure_worst = pure_minimax_regret_row(A)
# c_pure, c_pure_worst = pure_minimax_regret_col(B)
# print(f"6) Row pure minimax-regret: row {r_pure} (worst regret = {r_pure_worst})")
# print(f"   Col pure minimax-regret: col {c_pure} (worst regret = {c_pure_worst})")

# # Optional: a tiny mixed minimax-regret for the row player (2-row special case)
# p_best, worst_reg, vec = mixed_minimax_regret_rows_2xM(A)
# print(f"   Row mixed minimax-regret (2xM helper): p(row0)={p_best:.3f}, worst regret={worst_reg:.1f}, regrets={['%.1f'%v for v in vec]}")
