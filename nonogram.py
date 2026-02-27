import streamlit as st
import numpy as np
import random

st.set_page_config(page_title="Nonogram", layout="centered")

# ── Styles ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* General */
    .block-container { max-width: 800px; padding-top: 1rem; }
    h1 { text-align: center; }

    /* Grid table */
    .nono-table {
        border-collapse: collapse;
        margin: 0 auto;
        user-select: none;
    }
    .nono-table td, .nono-table th {
        width: 36px; height: 36px;
        text-align: center; vertical-align: middle;
        font-size: 13px; font-weight: 600;
        padding: 0;
    }
    .nono-table .clue-cell {
        background: #f0f0f0;
        color: #555;
        font-size: 12px;
        border: none;
    }
    .nono-table .grid-cell {
        border: 1px solid #aaa;
        cursor: pointer;
        transition: background 0.1s;
    }
    .nono-table .grid-cell:hover { opacity: 0.8; }
    .cell-empty { background: #fff; }
    .cell-filled { background: #2c3e50; }
    .cell-marked { background: #fff; color: #c0392b; font-size: 18px !important; }

    /* Clue highlighting */
    .clue-row { background: #e8f4fd !important; }
    .clue-col { background: #e8f4fd !important; }

    /* Win banner */
    .win-banner {
        text-align: center; padding: 20px; margin: 20px 0;
        background: linear-gradient(135deg, #2ecc71, #27ae60);
        color: white; border-radius: 12px; font-size: 24px; font-weight: bold;
    }

    /* Button row */
    .stButton > button { width: 100%; }
</style>
""", unsafe_allow_html=True)

# ── Puzzle library ──────────────────────────────────────────────────────────
PUZZLES = {
    "Heart (5×5)": {
        "size": 5,
        "solution": [
            [0,1,0,1,0],
            [1,1,1,1,1],
            [1,1,1,1,1],
            [0,1,1,1,0],
            [0,0,1,0,0],
        ]
    },
    "Smiley (5×5)": {
        "size": 5,
        "solution": [
            [0,1,1,1,0],
            [1,0,1,0,1],
            [1,0,0,0,1],
            [1,1,0,1,1],
            [0,1,1,1,0],
        ]
    },
    "Arrow (5×5)": {
        "size": 5,
        "solution": [
            [0,0,1,0,0],
            [0,1,1,0,0],
            [1,1,1,1,1],
            [0,1,1,0,0],
            [0,0,1,0,0],
        ]
    },
    "Star (7×7)": {
        "size": 7,
        "solution": [
            [0,0,0,1,0,0,0],
            [0,0,1,1,1,0,0],
            [1,1,1,1,1,1,1],
            [0,1,1,1,1,1,0],
            [0,1,1,1,1,1,0],
            [0,1,0,1,0,1,0],
            [1,0,0,0,0,0,1],
        ]
    },
    "House (8×8)": {
        "size": 8,
        "solution": [
            [0,0,0,1,1,0,0,0],
            [0,0,1,1,1,1,0,0],
            [0,1,1,1,1,1,1,0],
            [1,1,1,1,1,1,1,1],
            [1,1,0,0,0,0,1,1],
            [1,1,0,1,1,0,1,1],
            [1,1,0,1,1,0,1,1],
            [1,1,0,1,1,0,1,1],
        ]
    },
    "Anchor (10×10)": {
        "size": 10,
        "solution": [
            [0,0,0,0,1,1,0,0,0,0],
            [0,0,0,0,1,1,0,0,0,0],
            [0,0,0,1,1,1,1,0,0,0],
            [0,0,0,0,1,1,0,0,0,0],
            [0,0,0,0,1,1,0,0,0,0],
            [0,0,0,0,1,1,0,0,0,0],
            [0,1,0,0,1,1,0,0,1,0],
            [1,1,1,0,1,1,0,1,1,1],
            [0,1,1,1,1,1,1,1,1,0],
            [0,0,1,1,1,1,1,1,0,0],
        ]
    },
    "Random (5×5)": {"size": 5, "solution": None},
    "Random (8×8)": {"size": 8, "solution": None},
    "Random (10×10)": {"size": 10, "solution": None},
}


def generate_random_puzzle(size: int) -> list[list[int]]:
    """Generate a random puzzle with ~45% fill."""
    return [[1 if random.random() < 0.45 else 0 for _ in range(size)] for _ in range(size)]


def compute_clues(solution: list[list[int]]):
    size = len(solution)
    arr = np.array(solution)
    row_clues = []
    for r in range(size):
        groups = []
        count = 0
        for c in range(size):
            if arr[r, c] == 1:
                count += 1
            else:
                if count > 0:
                    groups.append(count)
                count = 0
        if count > 0:
            groups.append(count)
        row_clues.append(groups if groups else [0])

    col_clues = []
    for c in range(size):
        groups = []
        count = 0
        for r in range(size):
            if arr[r, c] == 1:
                count += 1
            else:
                if count > 0:
                    groups.append(count)
                count = 0
        if count > 0:
            groups.append(count)
        col_clues.append(groups if groups else [0])

    return row_clues, col_clues


def check_win(grid, solution):
    for r in range(len(solution)):
        for c in range(len(solution)):
            filled = (grid[r][c] == 1)
            expected = (solution[r][c] == 1)
            if filled != expected:
                return False
    return True


# ── Session state init ──────────────────────────────────────────────────────
if "puzzle_name" not in st.session_state:
    st.session_state.puzzle_name = None
if "solution" not in st.session_state:
    st.session_state.solution = None
if "grid" not in st.session_state:
    st.session_state.grid = None
if "won" not in st.session_state:
    st.session_state.won = False
if "mode" not in st.session_state:
    st.session_state.mode = "fill"  # "fill" or "mark"


def start_puzzle(name):
    puz = PUZZLES[name]
    sol = puz["solution"]
    if sol is None:
        sol = generate_random_puzzle(puz["size"])
    st.session_state.puzzle_name = name
    st.session_state.solution = sol
    st.session_state.grid = [[0]*len(sol) for _ in range(len(sol))]
    st.session_state.won = False


# ── Header ──────────────────────────────────────────────────────────────────
st.title("🧩 Nonogram")

# Puzzle selector
col1, col2 = st.columns([3, 1])
with col1:
    chosen = st.selectbox("Choose a puzzle", list(PUZZLES.keys()), label_visibility="collapsed")
with col2:
    if st.button("▶ Start", use_container_width=True):
        start_puzzle(chosen)
        st.rerun()

if st.session_state.solution is None:
    st.info("Select a puzzle above and click **Start** to play!")
    st.stop()

# ── Game state ──────────────────────────────────────────────────────────────
solution = st.session_state.solution
size = len(solution)
grid = st.session_state.grid
row_clues, col_clues = compute_clues(solution)
max_row_clue_len = max(len(c) for c in row_clues)
max_col_clue_len = max(len(c) for c in col_clues)

# Check win
if not st.session_state.won and check_win(grid, solution):
    st.session_state.won = True

if st.session_state.won:
    st.markdown('<div class="win-banner">🎉 Puzzle Complete!</div>', unsafe_allow_html=True)

# ── Mode toggle & controls ──────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1:
    if st.button("🖊 Fill" if st.session_state.mode == "mark" else "✓ Fill Mode", use_container_width=True):
        st.session_state.mode = "fill"
        st.rerun()
with c2:
    if st.button("✕ Mark" if st.session_state.mode == "fill" else "✓ Mark Mode", use_container_width=True):
        st.session_state.mode = "mark"
        st.rerun()
with c3:
    if st.button("🔄 Reset", use_container_width=True):
        st.session_state.grid = [[0]*size for _ in range(size)]
        st.session_state.won = False
        st.rerun()
with c4:
    if st.button("👁 Reveal", use_container_width=True):
        st.session_state.grid = [row[:] for row in solution]
        st.session_state.won = True
        st.rerun()

st.caption(f"Current mode: **{'Fill ■' if st.session_state.mode == 'fill' else 'Mark ✕'}** — Click cells below")

# ── Build interactive grid using columns of buttons ─────────────────────────
# We'll use streamlit buttons in a grid layout

# Display clues nicely
st.markdown("---")

# Column clues above the grid
header_cols = st.columns(max_row_clue_len + size)
for i in range(max_row_clue_len):
    header_cols[i].write("")  # spacer

for c_idx in range(size):
    clue = col_clues[c_idx]
    # Pad from top
    padded = [""] * (max_col_clue_len - len(clue)) + [str(x) for x in clue]
    clue_str = "\n".join(padded)
    header_cols[max_row_clue_len + c_idx].markdown(
        f"<div style='text-align:center;font-size:12px;font-weight:600;color:#555;line-height:1.4;white-space:pre-wrap'>{clue_str}</div>",
        unsafe_allow_html=True
    )

# Grid rows
for r in range(size):
    cols = st.columns(max_row_clue_len + size)

    # Row clues
    clue = row_clues[r]
    padded = [""] * (max_row_clue_len - len(clue)) + [str(x) for x in clue]
    for i, val in enumerate(padded):
        cols[i].markdown(
            f"<div style='text-align:right;font-size:13px;font-weight:600;color:#555;padding-top:6px'>{val}</div>",
            unsafe_allow_html=True
        )

    # Grid cells as buttons
    for c in range(size):
        cell_val = grid[r][c]
        if cell_val == 1:
            label = "■"
        elif cell_val == -1:
            label = "✕"
        else:
            label = "·"

        col_widget = cols[max_row_clue_len + c]
        if col_widget.button(label, key=f"cell_{r}_{c}", use_container_width=True):
            if not st.session_state.won:
                if st.session_state.mode == "fill":
                    # Toggle between empty and filled
                    grid[r][c] = 0 if grid[r][c] == 1 else 1
                else:
                    # Toggle between empty and marked
                    grid[r][c] = 0 if grid[r][c] == -1 else -1
                st.rerun()

# ── Footer ──────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style='text-align:center;color:#888;font-size:13px'>
<b>How to play:</b> Use <b>Fill</b> mode to shade cells, <b>Mark</b> mode to mark empty cells with ✕.<br>
Row/column clues tell you the lengths of consecutive filled groups in that line.
</div>
""", unsafe_allow_html=True)
