
import streamlit as st
import random

# ================= CONFIG =================
st.set_page_config(
    page_title="AI ARENA PRO",
    page_icon="🎮",
    layout="centered"
)

# ================= DESIGN =================
st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top, #25204e, #0b1020 65%);
    color: white;
}
.block-container {
    max-width: 850px;
    padding-top: 2rem;
}
h1 {
    text-align: center;
    color: #00eaff;
    font-size: 48px !important;
    font-weight: 900 !important;
    text-shadow: 0 0 22px #00cfff;
}
.subtitle {
    text-align: center;
    color: #bfc9e8;
    font-size: 16px;
    margin-bottom: 25px;
}
div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#22294b,#151a32);
    border: 1px solid #48568a;
    padding: 15px;
    border-radius: 15px;
}
div[data-testid="stMetricValue"] {
    color: #00eaff;
}
div.stButton > button {
    width: 100%;
    height: 90px;
    border-radius: 16px;
    font-size: 32px;
    font-weight: 900;
    background: linear-gradient(145deg,#252d52,#171e39);
    color: #00eaff;
    border: 2px solid #52618e;
    transition: 0.2s;
}
div.stButton > button:hover {
    background: #343e70;
    border: 2px solid #00eaff;
    box-shadow: 0 0 18px #00cfff;
}
div[data-testid="stAlert"] {
    border-radius: 14px;
}
hr {
    border-color: #424c78;
}
</style>
""", unsafe_allow_html=True)

# ================= WINNING PATTERNS =================
WINS = [
    (0,1,2), (3,4,5), (6,7,8),
    (0,3,6), (1,4,7), (2,5,8),
    (0,4,8), (2,4,6)
]

# ================= SESSION STATE =================
defaults = {
    "board": [""] * 9,
    "scores": {"You": 0, "AI": 0, "Draw": 0},
    "history": [],
    "finished": False,
    "message": "",
    "mode": "Player vs AI",
    "level": "Impossible",
    "turn": "X",
    "ai_explanation": "Waiting for your move.",
    "rounds": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, (list, dict)) else value

# ================= GAME LOGIC =================
def get_winner(board):
    for line in WINS:
        a, b, c = line
        if board[a] == board[b] == board[c] != "":
            return board[a], line
    return None, None

def minimax(board, is_ai, depth=0):
    result, _ = get_winner(board)

    if result == "O":
        return 10 - depth
    if result == "X":
        return depth - 10
    if "" not in board:
        return 0

    scores = []

    for i in range(9):
        if board[i] == "":
            board[i] = "O" if is_ai else "X"
            scores.append(minimax(board, not is_ai, depth + 1))
            board[i] = ""

    return max(scores) if is_ai else min(scores)

def best_move(board):
    best_score = -999
    move = None

    for i in range(9):
        if board[i] == "":
            board[i] = "O"
            score = minimax(board, False)
            board[i] = ""

            if score > best_score:
                best_score = score
                move = i

    return move

def choose_ai_move(board, level):
    empty = [i for i in range(9) if board[i] == ""]

    if level == "Easy":
        return random.choice(empty), "AI selected a random available position."

    if level == "Medium":
        # Check whether AI can win
        for i in empty:
            board[i] = "O"
            won = get_winner(board)[0] == "O"
            board[i] = ""
            if won:
                return i, "AI found a winning move."

        # Block the player's winning move
        for i in empty:
            board[i] = "X"
            player_wins = get_winner(board)[0] == "X"
            board[i] = ""
            if player_wins:
                return i, "AI blocked your winning move."

        move = random.choice(empty)
        return move, "AI selected a strategic available position."

    # Impossible: optimal Minimax
    move = best_move(board)

    board[move] = "O"
    if get_winner(board)[0] == "O":
        reason = "AI selected a winning move."
    else:
        board[move] = "X"
        if get_winner(board)[0] == "X":
            reason = "AI blocked a possible winning move."
        elif move == 4:
            reason = "AI selected the center for strategic advantage."
        else:
            reason = "AI evaluated future possibilities using Minimax."

    board[move] = ""
    return move, reason

def reset_game():
    st.session_state.board = [""] * 9
    st.session_state.history = []
    st.session_state.finished = False
    st.session_state.message = ""
    st.session_state.turn = "X"
    st.session_state.ai_explanation = "Waiting for your move."

def finish_game():
    result, _ = get_winner(st.session_state.board)

    if result == "X":
        st.session_state.finished = True
        st.session_state.message = (
            "🎉 YOU WIN!" if st.session_state.mode == "Player vs AI"
            else "🎉 PLAYER X WINS!"
        )
        st.session_state.scores["You"] += 1

    elif result == "O":
        st.session_state.finished = True
        st.session_state.message = (
            "🤖 AI WINS!" if st.session_state.mode == "Player vs AI"
            else "🎉 PLAYER O WINS!"
        )
        if st.session_state.mode == "Player vs AI":
            st.session_state.scores["AI"] += 1
        else:
            st.session_state.scores["You"] += 1

    elif "" not in st.session_state.board:
        st.session_state.finished = True
        st.session_state.message = "🤝 IT'S A DRAW!"
        st.session_state.scores["Draw"] += 1

    if st.session_state.finished:
        st.session_state.rounds += 1

def player_move(i):
    board = st.session_state.board

    if st.session_state.finished or board[i] != "":
        return

    player = st.session_state.turn
    board[i] = player
    st.session_state.history.append(f"Player {player}: Position {i+1}")

    finish_game()

    if st.session_state.finished:
        return

    if st.session_state.mode == "Player vs AI":
        move, reason = choose_ai_move(board, st.session_state.level)
        board[move] = "O"
        st.session_state.ai_explanation = reason
        st.session_state.history.append(f"AI: Position {move+1}")
        finish_game()
    else:
        st.session_state.turn = "O" if player == "X" else "X"

# ================= HEADER =================
st.markdown("<h1>🎮 AI ARENA PRO</h1>", unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">THINK • PLAY • OUTSMART THE AI</p>',
    unsafe_allow_html=True
)

st.markdown("### ⚙️ GAME CONTROL")

mode = st.selectbox(
    "Choose Game Mode",
    ["Player vs AI", "Two Players"],
    key="mode_select"
)

level = st.selectbox(
    "AI Intelligence Level",
    ["Easy", "Medium", "Impossible"],
    index=2,
    disabled=(mode == "Two Players"),
    key="level_select"
)

if mode != st.session_state.mode:
    st.session_state.mode = mode
    reset_game()

st.session_state.level = level

# ================= SCOREBOARD =================
st.markdown("### 🏆 LIVE SCOREBOARD")

a, b, c = st.columns(3)
a.metric("YOU / PLAYER X", st.session_state.scores["You"])
b.metric(
    "AI / PLAYER O",
    st.session_state.scores["AI"] if mode == "Player vs AI"
    else st.session_state.scores["You"]
)
c.metric("DRAWS", st.session_state.scores["Draw"])

total = st.session_state.rounds
win_rate = (
    st.session_state.scores["You"] / total * 100
    if total else 0
)

st.progress(int(win_rate), text=f"Player X win rate: {win_rate:.1f}%")

st.divider()

# ================= GAME BOARD =================
st.markdown("### 🎯 GAME ZONE")

if st.session_state.finished:
    st.success(st.session_state.message)
else:
    if mode == "Player vs AI":
        st.info("Your turn: X")
    else:
        st.info(f"Player {st.session_state.turn}'s turn")

result, winning_line = get_winner(st.session_state.board)

for row in range(3):
    cols = st.columns(3)

    for col in range(3):
        i = row * 3 + col
        value = st.session_state.board[i]

        if winning_line and i in winning_line:
            label = f"🏆 {value}"
        elif value == "X":
            label = "❌"
        elif value == "O":
            label = "⭕"
        else:
            label = " "

        cols[col].button(
            label,
            key=f"cell_{i}",
            disabled=(value != "" or st.session_state.finished),
            on_click=player_move,
            args=(i,)
        )

# ================= GAME CONTROLS =================
st.divider()

left, right = st.columns(2)

with left:
    st.button(
        "🔄 NEW GAME",
        use_container_width=True,
        on_click=reset_game
    )

with right:
    if st.button("🧹 RESET SCORES", use_container_width=True):
        st.session_state.scores = {"You": 0, "AI": 0, "Draw": 0}
        st.session_state.rounds = 0
        reset_game()

# ================= AI INSIGHTS =================
st.markdown("### 🧠 AI INTELLIGENCE CENTER")

st.info(st.session_state.ai_explanation)

with st.expander("How does our AI think?"):
    st.write("""
    **Minimax Algorithm**

    1. AI examines all possible moves.
    2. It predicts future game situations.
    3. It evaluates winning, losing and draw outcomes.
    4. It chooses the move with the best score.

    Impossible mode uses optimal Minimax decision-making.
    """)

with st.expander("📜 Match History"):
    if st.session_state.history:
        for item in st.session_state.history:
            st.write("•", item)
    else:
        st.write("No moves played yet.")

with st.expander("ℹ️ About This Project"):
    st.write("""
    **AI ARENA PRO – Intelligent Tic Tac Toe**

    An interactive AI-powered gaming project that demonstrates
    decision-making through the Minimax algorithm.

    **Technologies:** Python, Streamlit, Artificial Intelligence.

    **Core concept:** Game Theory and Adversarial Search.
    """)

st.divider()

st.markdown(
    "<p style='text-align:center;color:#8d9abb;'>"
    "AI ARENA PRO | PLAY WITH INTELLIGENCE 🚀"
    "</p>",
    unsafe_allow_html=True
)
