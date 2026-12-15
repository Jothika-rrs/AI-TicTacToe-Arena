
import streamlit as st
import random
import math

st.set_page_config(
    page_title="AI Evolution | Tic Tac Toe",
    page_icon="🎮",
    layout="wide"
)

# -------------------- DESIGN --------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080d1b, #11182d, #080d1b);
    color: white;
}
h1, h2, h3, p, label {
    color: #f1f5ff !important;
}
.main-title {
    text-align: center;
    font-size: 44px;
    font-weight: 900;
    color: #38d9ff;
    letter-spacing: 3px;
}
.subtitle {
    text-align: center;
    color: #a5b4d4;
    font-size: 15px;
    margin-bottom: 25px;
}
.stat-card {
    background: #17223b;
    padding: 18px;
    border: 1px solid #293d63;
    border-radius: 14px;
    text-align: center;
}
.stat-number {
    font-size: 30px;
    font-weight: bold;
    color: #38d9ff;
}
.stat-label {
    color: #a5b4d4;
    font-size: 13px;
}
div.stButton > button {
    border-radius: 12px;
    border: 1px solid #315477;
    background: #172642;
    color: white;
    font-size: 25px;
    font-weight: bold;
    height: 85px;
    transition: 0.2s;
}
div.stButton > button:hover {
    border: 1px solid #38d9ff;
    color: #38d9ff;
    background: #20395c;
}
div.stButton > button:disabled {
    opacity: 0.85;
}
.panel {
    background: #17223b;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #293d63;
    margin-bottom: 12px;
}
.highlight {
    color: #38d9ff;
    font-weight: bold;
}
.footer {
    text-align: center;
    color: #7183a7;
    font-size: 12px;
    padding: 25px;
}
</style>
""", unsafe_allow_html=True)

# -------------------- GAME LOGIC --------------------

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6)
]

def check_winner(board):
    for line in WIN_LINES:
        a, b, c = line
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], line

    if "" not in board:
        return "Draw", None

    return None, None


def minimax(board, is_maximizing, ai_symbol):
    result, _ = check_winner(board)
    human_symbol = "O" if ai_symbol == "X" else "X"

    if result == ai_symbol:
        return 10
    if result == human_symbol:
        return -10
    if result == "Draw":
        return 0

    if is_maximizing:
        best = -math.inf
        for i in range(9):
            if board[i] == "":
                board[i] = ai_symbol
                score = minimax(board, False, ai_symbol)
                board[i] = ""
                best = max(best, score)
        return best

    best = math.inf
    for i in range(9):
        if board[i] == "":
            board[i] = human_symbol
            score = minimax(board, True, ai_symbol)
            board[i] = ""
            best = min(best, score)
    return best


def best_move(board, ai_symbol):
    best_score = -math.inf
    move = None

    for i in range(9):
        if board[i] == "":
            board[i] = ai_symbol
            score = minimax(board, False, ai_symbol)
            board[i] = ""

            if score > best_score:
                best_score = score
                move = i

    return move


def find_winning_move(board, symbol):
    for i in range(9):
        if board[i] == "":
            board[i] = symbol
            winner, _ = check_winner(board)
            board[i] = ""
            if winner == symbol:
                return i
    return None


def ai_move(board, difficulty):
    available = [i for i in range(9) if board[i] == ""]

    if not available:
        return None

    if difficulty == "Easy":
        return random.choice(available)

    # Medium: win if possible, block the opponent,
    # otherwise choose a strategic move.
    if difficulty == "Medium":
        win = find_winning_move(board, "O")
        if win is not None:
            return win

        block = find_winning_move(board, "X")
        if block is not None:
            return block

        if 4 in available:
            return 4

        corners = [i for i in [0, 2, 6, 8] if i in available]
        return random.choice(corners or available)

    # Impossible: optimal Minimax decision
    return best_move(board, "O")


def explain_move(board, move, symbol):
    if move is None:
        return "No more moves are available."

    test = board.copy()
    test[move] = symbol

    winner, _ = check_winner(test)
    if winner == symbol:
        return "This move completes a winning combination."

    opponent = "O" if symbol == "X" else "X"
    if find_winning_move(board, opponent) == move:
        return "This move blocks the opponent from winning."

    if move == 4:
        return "The centre controls several possible winning lines."

    if move in [0, 2, 6, 8]:
        return "A corner offers multiple future winning opportunities."

    return "This move maintains board control and creates future options."


# -------------------- SESSION STATE --------------------

def initialize():
    defaults = {
        "board": [""] * 9,
        "turn": "X",
        "scores": {"X": 0, "O": 0, "Draw": 0},
        "history": [],
        "finished": False,
        "last_result": None,
        "winning_line": None,
        "ai_reason": "Make your first move to begin!",
        "games": 0,
        "player_moves": 0,
        "good_moves": 0
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize()


def reset_game():
    st.session_state.board = [""] * 9
    st.session_state.turn = "X"
    st.session_state.history = []
    st.session_state.finished = False
    st.session_state.last_result = None
    st.session_state.winning_line = None
    st.session_state.ai_reason = "New game started!"


def finish_game():
    result, line = check_winner(st.session_state.board)

    if result is not None:
        st.session_state.finished = True
        st.session_state.last_result = result
        st.session_state.winning_line = line
        st.session_state.scores[result] += 1
        st.session_state.games += 1

        if result == "X":
            st.balloons()


def player_move(position, mode):
    if st.session_state.finished:
        return

    if st.session_state.board[position] != "":
        return

    if st.session_state.turn != "X":
        return

    # Record the player's move quality before placing it.
    original = st.session_state.board.copy()
    recommended = best_move(original, "X")

    st.session_state.board[position] = "X"
    st.session_state.player_moves += 1

    if recommended == position:
        st.session_state.good_moves += 1
        move_quality = "Optimal"
    else:
        move_quality = "Alternative"

    st.session_state.history.append(
        f"Player X → Position {position + 1} ({move_quality})"
    )

    st.session_state.ai_reason = (
        f"Your move: {move_quality}. "
        f"{explain_move(original, position, 'X')}"
    )

    finish_game()

    if st.session_state.finished:
        return

    if mode == "Two Players":
        st.session_state.turn = "O"
        return

    # Choose adaptive difficulty based on player wins.
    selected = st.session_state.difficulty

    if selected == "Adaptive":
        selected = (
            "Impossible"
            if st.session_state.scores["X"] >= 2
            else "Medium"
        )

    move = ai_move(st.session_state.board, selected)

    if move is not None:
        st.session_state.board[move] = "O"
        st.session_state.history.append(
            f"AI O → Position {move + 1}"
        )
        st.session_state.ai_reason = explain_move(
            original if False else st.session_state.board[:],
            move,
            "O"
        )

    finish_game()

    if not st.session_state.finished:
        st.session_state.turn = "X"


def second_player_move(position):
    if st.session_state.finished:
        return

    if st.session_state.board[position] != "":
        return

    if st.session_state.turn != "O":
        return

    st.session_state.board[position] = "O"
    st.session_state.history.append(
        f"Player O → Position {position + 1}"
    )

    finish_game()

    if not st.session_state.finished:
        st.session_state.turn = "X"


# -------------------- HEADER --------------------

st.markdown(
    '<div class="main-title">TIC TAC TOE</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">AI EVOLUTION • THINK SMARTER • PLAY BETTER</div>',
    unsafe_allow_html=True
)

# -------------------- SETTINGS --------------------

with st.sidebar:
    st.markdown("## ⚙️ GAME CONTROL")

    mode = st.selectbox(
        "Game Mode",
        ["Player vs AI", "Two Players"]
    )

    st.session_state.difficulty = st.selectbox(
        "AI Intelligence",
        ["Easy", "Medium", "Impossible", "Adaptive"],
        disabled=(mode == "Two Players")
    )

    st.markdown("---")
    st.markdown("### 🧠 AI INFORMATION")
    st.write("Algorithm: Minimax")
    st.write("Decision system: Game Tree Search")
    st.write("AI opponent: Player O")

    st.markdown("---")
    st.caption("AI Evolution | Game for Good 2026")


# -------------------- SCOREBOARD --------------------

wins = st.session_state.scores["X"]
losses = st.session_state.scores["O"]
draws = st.session_state.scores["Draw"]
games = st.session_state.games

win_rate = (wins / games * 100) if games else 0

s1, s2, s3, s4 = st.columns(4)

stats = [
    (s1, "PLAYER WINS", wins),
    (s2, "AI WINS", losses),
    (s3, "DRAWS", draws),
    (s4, "WIN RATE", f"{win_rate:.1f}%")
]

for col, label, value in stats:
    with col:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-number">{value}</div>
                <div class="stat-label">{label}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.write("")


# -------------------- MAIN GAME --------------------

game_col, analysis_col = st.columns([1.25, 1])

with game_col:
    st.markdown("### 🎮 GAME ARENA")

    if st.session_state.finished:
        if st.session_state.last_result == "Draw":
            st.info("🤝 Game ended in a draw!")
        elif st.session_state.last_result == "X":
            st.success("🏆 Player X wins!")
        else:
            st.error("🤖 AI / Player O wins!")

    else:
        current = st.session_state.turn
        if current == "X":
            st.info("🟢 Player X's turn")
        else:
            st.info("🔵 Player O's turn")

    board = st.session_state.board

    for row in range(3):
        cols = st.columns(3)

        for col in range(3):
            index = row * 3 + col
            value = board[index]

            if st.session_state.winning_line and index in st.session_state.winning_line:
                label = f"🏆 {value}"
            elif value == "X":
                label = "✕"
            elif value == "O":
                label = "○"
            else:
                label = "·"

            with cols[col]:
                disabled = (
                    value != ""
                    or st.session_state.finished
                    or (
                        mode == "Player vs AI"
                        and st.session_state.turn != "X"
                    )
                    or (
                        mode == "Two Players"
                        and st.session_state.turn != "X"
                        and st.session_state.turn != "O"
                    )
                )

                if st.button(
                    label,
                    key=f"cell_{index}",
                    use_container_width=True,
                    disabled=disabled
                ):
                    if mode == "Player vs AI":
                        player_move(index, mode)
                    elif st.session_state.turn == "X":
                        player_move(index, mode)
                    else:
                        second_player_move(index)

                    st.rerun()

    st.write("")

    c1, c2 = st.columns(2)

    with c1:
        if st.button("🔄 NEW GAME", use_container_width=True):
            reset_game()
            st.rerun()

    with c2:
        if st.button("🗑 RESET SCORES", use_container_width=True):
            st.session_state.scores = {
                "X": 0, "O": 0, "Draw": 0
            }
            st.session_state.games = 0
            st.session_state.player_moves = 0
            st.session_state.good_moves = 0
            reset_game()
            st.rerun()


# -------------------- STRATEGY ANALYZER --------------------

with analysis_col:
    st.markdown("### 🧠 AI STRATEGY ANALYZER")

    current_board = st.session_state.board

    if not st.session_state.finished:
        if mode == "Player vs AI":
            suggestion = best_move(current_board, "X")

            if suggestion is not None:
                st.markdown(
                    f"""
                    <div class="panel">
                        <p class="highlight">RECOMMENDED PLAYER MOVE</p>
                        <h2>Position {suggestion + 1}</h2>
                        <p>{explain_move(current_board, suggestion, "X")}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.caption(
                    "Choose the recommended position on the game board."
                )
        else:
            st.markdown(
                '<div class="panel">Two-player strategy mode is active.</div>',
                unsafe_allow_html=True
            )
    else:
        st.markdown(
            f"""
            <div class="panel">
                <p class="highlight">GAME ANALYSIS</p>
                <h3>{st.session_state.last_result}</h3>
                <p>Game completed. Start a new match to continue.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("#### 💡 DECISION EXPLANATION")
    st.write(st.session_state.ai_reason)

    st.markdown("---")
    st.markdown("#### 📊 PLAYER PERFORMANCE")

    accuracy = (
        st.session_state.good_moves /
        st.session_state.player_moves * 100
        if st.session_state.player_moves else 0
    )

    st.metric("Optimal Move Rate", f"{accuracy:.1f}%")
    st.progress(int(accuracy) if accuracy <= 100 else 100)

    st.caption(
        "Measures how often your moves match the recommended "
        "Minimax move."
    )


# -------------------- MOVE HISTORY --------------------

st.markdown("---")
st.markdown("### 📜 MATCH HISTORY")

if st.session_state.history:
    for item in reversed(st.session_state.history[-10:]):
        st.write("•", item)
else:
    st.caption("Your moves will appear here.")

# -------------------- PROJECT INFORMATION --------------------

st.markdown("---")

with st.expander("🚀 ABOUT THIS PROJECT"):
    st.write("""
    **Tic Tac Toe – AI Evolution**

    This project transforms the classic Tic Tac Toe game
    into an intelligent gaming experience.

    **Key technologies:**
    - Python
    - Streamlit
    - Minimax Algorithm
    - Game Tree Search

    **Main innovation:**
    The AI analyzes possible game states, recommends
    strategic moves and competes with the player.

    **Social impact:**
    Encourages logical thinking, strategic planning
    and problem-solving skills through interactive gaming.
    """)

st.markdown(
    '<div class="footer">BUILT WITH PYTHON | AI EVOLUTION | GAME FOR GOOD 2026</div>',
    unsafe_allow_html=True
)
