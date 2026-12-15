
import streamlit as st
import random

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="AI ARENA PRO",
    page_icon="🎮",
    layout="centered"
)

# ================= PREMIUM DESIGN =================
st.markdown("""
<style>
.stApp {
    background:
    radial-gradient(circle at 50% 0%, #292052, transparent 50%),
    linear-gradient(135deg, #090d1c, #15152d, #101b35);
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
    text-shadow: 0 0 20px #00cfff;
}

.subtitle {
    text-align: center;
    color: #b9c5e8;
    font-size: 17px;
    margin-bottom: 30px;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#252b50,#151a32);
    border: 1px solid #46578c;
    padding: 15px;
    border-radius: 15px;
}

div[data-testid="stMetricValue"] {
    color: #00eaff;
    font-weight: bold;
}

div.stButton > button {
    width: 100%;
    height: 95px;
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


# ================= WINNING COMBINATIONS =================
WINS = [
    (0,1,2), (3,4,5), (6,7,8),
    (0,3,6), (1,4,7), (2,5,8),
    (0,4,8), (2,4,6)
]


# ================= SESSION STATE =================
def initialize():
    defaults = {
        "board": [""] * 9,
        "scores": {"X": 0, "O": 0, "Draw": 0},
        "history": [],
        "finished": False,
        "message": "",
        "turn": "X",
        "mode": "Player vs AI",
        "level": "Impossible",
        "ai_reason": "Waiting for your move."
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, (dict, list)) else value

initialize()


# ================= GAME FUNCTIONS =================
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

    if not empty:
        return None, "No moves available."

    if level == "Easy":
        return random.choice(empty), "AI selected a random move."

    if level == "Medium":
        # AI tries to win
        for i in empty:
            board[i] = "O"
            won = get_winner(board)[0] == "O"
            board[i] = ""

            if won:
                return i, "AI found a winning opportunity."

        # AI blocks player
        for i in empty:
            board[i] = "X"
            won = get_winner(board)[0] == "X"
            board[i] = ""

            if won:
                return i, "AI blocked your winning opportunity."

        # Prefer center
        if 4 in empty:
            return 4, "AI selected the center position."

        return random.choice(empty), "AI selected a strategic move."

    # Impossible mode: Minimax
    move = best_move(board)

    board[move] = "O"
    if get_winner(board)[0] == "O":
        reason = "AI calculated a winning move."
    else:
        board[move] = "X"
        if get_winner(board)[0] == "X":
            reason = "AI blocked a possible winning move."
        elif move == 4:
            reason = "AI selected the center for strategic advantage."
        else:
            reason = "AI evaluated future moves using Minimax."

    board[move] = ""

    return move, reason


# ================= RESET FUNCTIONS =================
def new_game():
    st.session_state.board = [""] * 9
    st.session_state.history = []
    st.session_state.finished = False
    st.session_state.message = ""
    st.session_state.turn = "X"
    st.session_state.ai_reason = "Waiting for your move."


def reset_scores():
    st.session_state.scores = {"X": 0, "O": 0, "Draw": 0}
    new_game()


def change_mode():
    st.session_state.mode = st.session_state.mode_select
    new_game()


# ================= RESULT CHECK =================
def check_result():
    result, _ = get_winner(st.session_state.board)

    if result == "X":
        st.session_state.finished = True
        st.session_state.message = (
            "🎉 YOU WIN!" if st.session_state.mode == "Player vs AI"
            else "🎉 PLAYER X WINS!"
        )
        st.session_state.scores["X"] += 1

    elif result == "O":
        st.session_state.finished = True
        st.session_state.message = (
            "🤖 AI WINS!" if st.session_state.mode == "Player vs AI"
            else "🎉 PLAYER O WINS!"
        )
        st.session_state.scores["O"] += 1

    elif "" not in st.session_state.board:
        st.session_state.finished = True
        st.session_state.message = "🤝 IT'S A DRAW!"
        st.session_state.scores["Draw"] += 1


# ================= PLAYER MOVE =================
def player_move(i):
    board = st.session_state.board

    if st.session_state.finished or board[i] != "":
        return

    player = st.session_state.turn

    board[i] = player
    st.session_state.history.append(
        f"Player {player} played position {i + 1}"
    )

    check_result()

    if st.session_state.finished:
        return

    # AI automatically responds
    if st.session_state.mode == "Player vs AI":

        move, reason = choose_ai_move(
            board, st.session_state.level
        )

        if move is not None:
            board[move] = "O"
            st.session_state.ai_reason = reason

            st.session_state.history.append(
                f"AI played position {move + 1}"
            )

        check_result()

    else:
        st.session_state.turn = "O" if player == "X" else "X"


# ================= HEADER =================
st.markdown(
    "<h1>🎮 AI ARENA PRO</h1>",
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">THINK • PLAY • OUTSMART THE AI</p>',
    unsafe_allow_html=True
)

st.divider()


# ================= SETTINGS =================
st.markdown("### ⚙️ GAME SETTINGS")

st.selectbox(
    "Game Mode",
    ["Player vs AI", "Two Players"],
    key="mode_select",
    index=0 if st.session_state.mode == "Player vs AI" else 1,
    on_change=change_mode
)

st.selectbox(
    "AI Difficulty",
    ["Easy", "Medium", "Impossible"],
    index=["Easy", "Medium", "Impossible"].index(
        st.session_state.level
    ),
    disabled=(st.session_state.mode == "Two Players"),
    key="level_select"
)

st.session_state.level = st.session_state.level_select


# ================= SCOREBOARD =================
st.markdown("### 🏆 LIVE SCOREBOARD")

a, b, c = st.columns(3)

a.metric(
    "PLAYER X / YOU",
    st.session_state.scores["X"]
)

b.metric(
    "AI / PLAYER O",
    st.session_state.scores["O"]
)

c.metric(
    "DRAWS",
    st.session_state.scores["Draw"]
)

total = sum(st.session_state.scores.values())

if total > 0:
    win_rate = st.session_state.scores["X"] / total * 100
else:
    win_rate = 0

st.progress(
    int(win_rate),
    text=f"Player X win percentage: {win_rate:.1f}%"
)

st.divider()


# ================= GAME BOARD =================
st.markdown("### 🎯 BATTLE ARENA")

if st.session_state.finished:
    st.success(st.session_state.message)

else:
    if st.session_state.mode == "Player vs AI":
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
            disabled=(
                value != "" or st.session_state.finished
            ),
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
        on_click=new_game
    )

with right:
    st.button(
        "🧹 RESET SCORES",
        use_container_width=True,
        on_click=reset_scores
    )


# ================= AI CENTER =================
st.markdown("### 🧠 AI INTELLIGENCE CENTER")

st.info(st.session_state.ai_reason)

with st.expander("How does the AI think?"):
    st.write("""
    **Minimax Algorithm**

    1. AI examines all available moves.
    2. It predicts possible future game situations.
    3. It evaluates winning, losing and draw outcomes.
    4. It selects the move with the best score.

    Impossible mode uses optimal Minimax decision-making.
    """)

with st.expander("📜 MATCH HISTORY"):
    if st.session_state.history:
        for item in st.session_state.history:
            st.write("•", item)
    else:
        st.write("No moves played yet.")

with st.expander("ℹ️ ABOUT THIS PROJECT"):
    st.write("""
    **AI ARENA PRO – Intelligent Tic Tac Toe**

    An AI-powered gaming application demonstrating
    intelligent decision-making through the Minimax algorithm.

    **Technologies:**
    - Python
    - Streamlit
    - Artificial Intelligence
    - Game Theory
    - Minimax Algorithm

    **Objective:** Demonstrate how AI evaluates choices
    and selects optimal moves in a competitive environment.
    """)

st.divider()

st.markdown(
    "<p style='text-align:center;color:#91a0c5;'>"
    "AI ARENA PRO | PLAY WITH INTELLIGENCE 🚀"
    "</p>",
    unsafe_allow_html=True
)
