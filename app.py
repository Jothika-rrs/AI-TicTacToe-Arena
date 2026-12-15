
import streamlit as st
import random

st.set_page_config(
    page_title="AI Tic Tac Toe Arena",
    page_icon="🎮",
    layout="centered"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#101020,#202044);
    color: white;
}
h1 {
    text-align:center;
    color:#00E5FF;
    font-size:42px;
}
.subtitle {
    text-align:center;
    color:#C4C4DD;
    margin-bottom:25px;
}
div.stButton > button {
    width:100%;
    height:85px;
    font-size:30px;
    font-weight:bold;
    border-radius:15px;
    background:#29294A;
    color:white;
    border:1px solid #55558A;
}
div.stButton > button:hover {
    background:#41417A;
    color:#00E5FF;
    border:1px solid #00E5FF;
}
</style>
""", unsafe_allow_html=True)

# ---------- GAME LOGIC ----------
WINS = [
    (0,1,2),(3,4,5),(6,7,8),
    (0,3,6),(1,4,7),(2,5,8),
    (0,4,8),(2,4,6)
]

def get_winner(board):
    for line in WINS:
        a,b,c = line
        if board[a] == board[b] == board[c] != "":
            return board[a], line
    return None, None

def minimax(board, is_ai, depth=0):
    result, _ = get_winner(board)

    if result == "O":
        return 10-depth
    if result == "X":
        return depth-10
    if "" not in board:
        return 0

    scores = []

    for i in range(9):
        if board[i] == "":
            board[i] = "O" if is_ai else "X"
            scores.append(minimax(board, not is_ai, depth+1))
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

def ai_move():
    board = st.session_state.board
    empty = [i for i in range(9) if board[i] == ""]

    if not empty:
        return

    level = st.session_state.level

    if level == "Easy":
        move = random.choice(empty)

    elif level == "Medium":
        move = None

        # Win if possible
        for i in empty:
            board[i] = "O"
            if get_winner(board)[0] == "O":
                move = i
            board[i] = ""
            if move is not None:
                break

        # Block player if necessary
        if move is None:
            for i in empty:
                board[i] = "X"
                if get_winner(board)[0] == "X":
                    move = i
                board[i] = ""
                if move is not None:
                    break

        if move is None:
            move = random.choice(empty)

    else:
        move = best_move(board)

    if move is not None:
        board[move] = "O"
        st.session_state.history.append(f"AI played position {move+1}")

def play(i):
    if st.session_state.finished:
        return

    board = st.session_state.board

    if board[i] != "":
        return

    board[i] = st.session_state.turn
    st.session_state.history.append(
        f"Player {st.session_state.turn} played position {i+1}"
    )

    result, _ = get_winner(board)

    if result:
        st.session_state.finished = True
        st.session_state.message = f"Player {result} wins!"
        st.session_state.scores[result] += 1
        return

    if "" not in board:
        st.session_state.finished = True
        st.session_state.message = "It's a Draw!"
        st.session_state.scores["Draw"] += 1
        return

    if st.session_state.mode == "Player vs AI":
        ai_move()
    else:
        st.session_state.turn = (
            "O" if st.session_state.turn == "X" else "X"
        )

    result, _ = get_winner(board)

    if result:
        st.session_state.finished = True
        st.session_state.message = (
            "AI wins!" if st.session_state.mode == "Player vs AI"
            else f"Player {result} wins!"
        )
        st.session_state.scores[result] += 1

    elif "" not in board:
        st.session_state.finished = True
        st.session_state.message = "It's a Draw!"
        st.session_state.scores["Draw"] += 1

def reset_game():
    st.session_state.board = [""] * 9
    st.session_state.finished = False
    st.session_state.message = ""
    st.session_state.turn = "X"
    st.session_state.history = []

# ---------- SESSION STATE ----------
defaults = {
    "board": [""] * 9,
    "scores": {"X": 0, "O": 0, "Draw": 0},
    "finished": False,
    "message": "",
    "turn": "X",
    "history": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------- HEADER ----------
st.markdown("<h1>🎮 AI ARENA</h1>", unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Challenge the Intelligence. Beat the AI.</p>',
    unsafe_allow_html=True
)

# ---------- SETTINGS ----------
mode = st.selectbox(
    "Game Mode",
    ["Player vs AI", "Two Players"]
)

level = st.selectbox(
    "AI Difficulty",
    ["Easy", "Medium", "Impossible"],
    disabled=(mode == "Two Players")
)

if mode != st.session_state.get("mode", mode):
    st.session_state.mode = mode
    st.session_state.level = level
    reset_game()

st.session_state.mode = mode
st.session_state.level = level

# ---------- SCOREBOARD ----------
c1,c2,c3 = st.columns(3)

c1.metric("PLAYER X", st.session_state.scores["X"])
c2.metric("PLAYER O / AI", st.session_state.scores["O"])
c3.metric("DRAWS", st.session_state.scores["Draw"])

st.divider()

# ---------- GAME BOARD ----------
result, winning_line = get_winner(st.session_state.board)

if st.session_state.finished:
    st.success(st.session_state.message)
else:
    if mode == "Player vs AI":
        st.info("Your turn: X")
    else:
        st.info(f"Player {st.session_state.turn}'s turn")

for row in range(3):
    cols = st.columns(3)

    for col in range(3):
        i = row*3+col
        value = st.session_state.board[i]

        label = value if value else " "

        if st.session_state.finished and winning_line and i in winning_line:
            label = f"🏆 {value}"

        cols[col].button(
            label,
            key=f"cell_{i}",
            disabled=(value != "" or st.session_state.finished),
            on_click=play,
            args=(i,)
        )

st.divider()

# ---------- CONTROLS ----------
a,b = st.columns(2)

with a:
    st.button("🔄 NEW GAME", on_click=reset_game, use_container_width=True)

with b:
    if st.button("🏆 RESET SCORES", use_container_width=True):
        st.session_state.scores = {"X":0, "O":0, "Draw":0}
        reset_game()

# ---------- MOVE HISTORY ----------
with st.expander("📜 Move History"):
    if st.session_state.history:
        for move in st.session_state.history:
            st.write("•", move)
    else:
        st.write("No moves yet.")

# ---------- AI INFORMATION ----------
with st.expander("🧠 How does the AI work?"):
    st.write("""
    This game uses Artificial Intelligence through the Minimax algorithm.

    1. AI checks possible moves.
    2. It predicts future game situations.
    3. It assigns scores to each possible outcome.
    4. It selects the best move.

    Impossible mode uses Minimax to play optimally.
    """)
    
st.caption("AI Tic Tac Toe Arena | Built with Python & Streamlit")
