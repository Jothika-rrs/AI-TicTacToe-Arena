
import streamlit as st
import random
import math
import time
import json

st.set_page_config(
    page_title="AI Evolution 3.0",
    page_icon="⚡",
    layout="wide"
)

# ===================== DESIGN =====================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600;800&family=Inter:wght@400;500;700;800&display=swap');

.stApp {
    background:
    radial-gradient(circle at 10% 10%, #172b4d 0%, transparent 35%),
    radial-gradient(circle at 90% 80%, #301b50 0%, transparent 35%),
    #080d19;
    color: white;
}
h1,h2,h3,h4,p,label,span {
    color: #edf5ff;
}
.main-title {
    font-family: 'Orbitron', sans-serif;
    text-align: center;
    font-size: clamp(28px, 5vw, 52px);
    font-weight: 800;
    color: #55e5ff;
    text-shadow: 0 0 20px #168cbb;
    letter-spacing: 3px;
}
.sub-title {
    text-align: center;
    color: #9eafd0;
    letter-spacing: 4px;
    font-size: 12px;
    margin-bottom: 28px;
}
.panel {
    background: linear-gradient(145deg, #17243c, #101a2c);
    border: 1px solid #294466;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 12px;
    box-shadow: 0 8px 25px #0005;
}
.stat {
    background: linear-gradient(145deg,#192d49,#111c31);
    border: 1px solid #2a4b6e;
    border-radius: 14px;
    text-align: center;
    padding: 15px 5px;
}
.stat-value {
    font-family: 'Orbitron', sans-serif;
    color: #5be5ff;
    font-size: 27px;
    font-weight: 800;
}
.stat-label {
    color: #a4b6d4;
    font-size: 11px;
    letter-spacing: 1px;
}
.glow {
    color: #55e5ff;
    font-weight: bold;
}
div.stButton > button {
    min-height: 75px;
    border-radius: 13px;
    border: 1px solid #315b83;
    background: linear-gradient(145deg,#172a48,#101c30);
    color: #63e5ff;
    font-size: 29px;
    font-weight: 800;
    box-shadow: 0 4px 12px #0005;
    transition: all .2s ease;
}
div.stButton > button:hover {
    border: 1px solid #61eaff;
    background: #1b385a;
    color: white;
    box-shadow: 0 0 18px #29b9e8;
    transform: translateY(-2px);
}
div.stButton > button:disabled {
    opacity: 0.9;
}
div[data-testid="stMetric"] {
    background: #15243b;
    border: 1px solid #294466;
    border-radius: 12px;
    padding: 12px;
}
.footer {
    text-align: center;
    color: #7587a8;
    padding: 30px 0;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

# ===================== GAME ENGINE =====================

LINES = [
    (0,1,2),(3,4,5),(6,7,8),
    (0,3,6),(1,4,7),(2,5,8),
    (0,4,8),(2,4,6)
]

def result(board):
    for line in LINES:
        a,b,c = line
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], line
    if "" not in board:
        return "Draw", None
    return None, None

def minimax(board, maximizing, ai):
    winner, _ = result(board)
    human = "X" if ai == "O" else "O"

    if winner == ai:
        return 10
    if winner == human:
        return -10
    if winner == "Draw":
        return 0

    if maximizing:
        best = -math.inf
        for i in range(9):
            if board[i] == "":
                board[i] = ai
                score = minimax(board, False, ai)
                board[i] = ""
                best = max(best, score)
        return best

    best = math.inf
    for i in range(9):
        if board[i] == "":
            board[i] = human
            score = minimax(board, True, ai)
            board[i] = ""
            best = min(best, score)
    return best

def winning_move(board, symbol):
    for i in range(9):
        if board[i] == "":
            board[i] = symbol
            winner, _ = result(board)
            board[i] = ""
            if winner == symbol:
                return i
    return None

def strategic_move(board, ai="O"):
    best_score = -math.inf
    best = []

    for i in range(9):
        if board[i] == "":
            board[i] = ai
            score = minimax(board, False, ai)
            board[i] = ""

            if score > best_score:
                best_score = score
                best = [i]
            elif score == best_score:
                best.append(i)

    return random.choice(best) if best else None

def ai_decision(board, personality, difficulty):
    available = [i for i in range(9) if board[i] == ""]
    if not available:
        return None

    win = winning_move(board, "O")
    block = winning_move(board, "X")

    if personality == "Aggressive":
        if win is not None:
            return win
        if difficulty == "Easy":
            return random.choice(available)
        return strategic_move(board)

    if personality == "Defensive":
        if block is not None:
            return block
        if difficulty == "Easy":
            return random.choice(available)
        return strategic_move(board)

    if personality == "Unpredictable":
        if difficulty == "Easy":
            return random.choice(available)
        if difficulty == "Medium":
            if win is not None:
                return win
            return random.choice(available)
        return random.choice(
            [strategic_move(board), random.choice(available)]
        )

    # Strategist
    if difficulty == "Easy":
        return random.choice(available)

    if difficulty == "Medium":
        if win is not None:
            return win
        if block is not None:
            return block
        if 4 in available:
            return 4
        return random.choice(available)

    return strategic_move(board)

def move_reason(board, move, symbol):
    if move is None:
        return "No moves available."

    test = board.copy()
    test[move] = symbol
    winner, _ = result(test)

    if winner == symbol:
        return "Winning opportunity: completes a three-in-a-row."

    opponent = "X" if symbol == "O" else "O"
    if winning_move(board, opponent) == move:
        return "Defensive decision: blocks an immediate opponent win."

    if move == 4:
        return "Center control: opens several possible winning paths."

    if move in [0,2,6,8]:
        return "Corner strategy: creates multiple future threats."

    return "Positioning decision: maintains strategic board control."

# ===================== STATE =====================

defaults = {
    "board": [""]*9,
    "turn": "X",
    "finished": False,
    "winner": None,
    "winning_line": None,
    "scores": {"X":0,"O":0,"Draw":0},
    "games": 0,
    "history": [],
    "reason": "Welcome! Make your first move.",
    "thinking": [],
    "player_moves": 0,
    "optimal_moves": 0,
    "streak": 0,
    "best_streak": 0,
    "achievements": [],
    "last_move_time": time.time(),
    "elapsed": 0,
    "sound": True
}

for k,v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def reset_board():
    st.session_state.board = [""]*9
    st.session_state.turn = "X"
    st.session_state.finished = False
    st.session_state.winner = None
    st.session_state.winning_line = None
    st.session_state.history = []
    st.session_state.reason = "New match started."
    st.session_state.thinking = []
    st.session_state.last_move_time = time.time()
    st.session_state.elapsed = 0

def finish():
    winner, line = result(st.session_state.board)
    if winner is not None:
        st.session_state.finished = True
        st.session_state.winner = winner
        st.session_state.winning_line = line
        st.session_state.scores[winner] += 1
        st.session_state.games += 1

        if winner == "X":
            st.session_state.streak += 1
            st.session_state.best_streak = max(
                st.session_state.best_streak,
                st.session_state.streak
            )
            if st.session_state.streak >= 3:
                if "Winning Streak" not in st.session_state.achievements:
                    st.session_state.achievements.append("Winning Streak")
            st.balloons()
        elif winner == "O":
            st.session_state.streak = 0

        if st.session_state.games >= 1:
            if "First Match" not in st.session_state.achievements:
                st.session_state.achievements.append("First Match")

        return True
    return False

def record_player(position):
    before = st.session_state.board.copy()
    optimal = strategic_move(before, "X")

    st.session_state.player_moves += 1
    if position == optimal:
        st.session_state.optimal_moves += 1
        quality = "Optimal"
    else:
        quality = "Alternative"

    st.session_state.reason = (
        f"Your move quality: {quality}. "
        + move_reason(before, position, "X")
    )

    st.session_state.board[position] = "X"
    st.session_state.history.append(
        f"Player X → Position {position+1} ({quality})"
    )

    return finish()

def perform_ai():
    board_before = st.session_state.board.copy()
    personality = st.session_state.personality
    difficulty = st.session_state.difficulty

    if difficulty == "Adaptive":
        difficulty = (
            "Impossible"
            if st.session_state.scores["X"] >= 2
            else "Medium"
        )

    move = ai_decision(board_before, personality, difficulty)
    st.session_state.thinking = []

    # Evaluate possible moves for the thinking visualizer.
    for i in range(9):
        if board_before[i] == "":
            test = board_before.copy()
            test[i] = "O"
            score = minimax(test, False, "O")
            st.session_state.thinking.append({
                "position": i+1,
                "score": score
            })

    if move is not None:
        st.session_state.board[move] = "O"
        st.session_state.reason = move_reason(
            board_before, move, "O"
        )
        st.session_state.history.append(
            f"AI O ({personality}) → Position {move+1}"
        )

    return finish()

def undo():
    if st.session_state.history and not st.session_state.finished:
        if len(st.session_state.history) >= 2:
            st.session_state.history.pop()
            st.session_state.history.pop()
            st.session_state.board = [""]*9
            st.session_state.turn = "X"
            st.session_state.finished = False
            st.session_state.winner = None
            st.session_state.winning_line = None
            st.session_state.reason = "Last round of moves undone."
            st.session_state.thinking = []

            for item in st.session_state.history:
                parts = item.split("Position ")
                if len(parts) > 1:
                    pos = int(parts[1].split()[0])-1
                    symbol = "X" if item.startswith("Player X") else "O"
                    st.session_state.board[pos] = symbol

            st.session_state.turn = "X"

# ===================== HEADER =====================

st.markdown(
    '<div class="main-title">AI EVOLUTION 3.0</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="sub-title">INTELLIGENCE • STRATEGY • COMPETITION</div>',
    unsafe_allow_html=True
)

# ===================== SIDEBAR =====================

with st.sidebar:
    st.markdown("## ⚙️ COMMAND CENTER")

    mode = st.selectbox(
        "Game mode",
        ["Player vs AI", "Two Players"]
    )

    st.session_state.personality = st.selectbox(
        "AI personality",
        ["Strategist","Aggressive","Defensive","Unpredictable"],
        disabled=(mode == "Two Players")
    )

    st.session_state.difficulty = st.selectbox(
        "AI difficulty",
        ["Easy","Medium","Impossible","Adaptive"],
        disabled=(mode == "Two Players")
    )

    st.session_state.sound = st.toggle(
        "Sound effects",
        value=st.session_state.sound
    )

    st.markdown("---")
    st.markdown("### AI SYSTEM")
    st.write("Algorithm: Minimax")
    st.write("Search: Game Tree")
    st.write("Decision: Strategic Evaluation")
    st.write("Engine: Python")

    st.markdown("---")
    st.caption("GAME FOR GOOD 2026")

# ===================== SCOREBOARD =====================

wins = st.session_state.scores["X"]
ai_wins = st.session_state.scores["O"]
draws = st.session_state.scores["Draw"]
games = st.session_state.games

rate = wins/games*100 if games else 0

cols = st.columns(4)
stats = [
    ("PLAYER WINS",wins),
    ("AI WINS",ai_wins),
    ("DRAWS",draws),
    ("WIN RATE",f"{rate:.1f}%")
]

for col,(label,value) in zip(cols,stats):
    with col:
        st.markdown(f"""
        <div class="stat">
            <div class="stat-value">{value}</div>
            <div class="stat-label">{label}</div>
        </div>
        """,unsafe_allow_html=True)

st.write("")

# ===================== MAIN INTERFACE =====================

game, intelligence = st.columns([1.15,1])

with game:
    st.markdown("### 🎮 GAME ARENA")

    if st.session_state.finished:
        if st.session_state.winner == "Draw":
            st.info("🤝 MATCH DRAW!")
        elif st.session_state.winner == "X":
            st.success("🏆 PLAYER X WINS!")
        else:
            st.error("🤖 PLAYER O WINS!")

    else:
        st.info(
            f"Current turn: {'Player X' if st.session_state.turn == 'X' else 'Player O'}"
        )

    for r in range(3):
        row = st.columns(3)
        for c in range(3):
            i = r*3+c
            val = st.session_state.board[i]

            if val == "X":
                label = "✕"
            elif val == "O":
                label = "○"
            else:
                label = "·"

            if st.session_state.winning_line and i in st.session_state.winning_line:
                label = "🏆 " + label

            with row[c]:
                disabled = (
                    val != ""
                    or st.session_state.finished
                    or (
                        mode == "Player vs AI"
                        and st.session_state.turn != "X"
                    )
                )

                if st.button(
                    label,
                    key=f"cell{i}",
                    use_container_width=True,
                    disabled=disabled
                ):
                    st.session_state.elapsed = int(
                        time.time()-st.session_state.last_move_time
                    )

                    if mode == "Player vs AI":
                        if not record_player(i):
                            st.session_state.turn = "O"
                            if not perform_ai():
                                st.session_state.turn = "X"
                    else:
                        st.session_state.board[i] = st.session_state.turn
                        st.session_state.history.append(
                            f"Player {st.session_state.turn} → Position {i+1}"
                        )
                        if not finish():
                            st.session_state.turn = (
                                "O" if st.session_state.turn == "X" else "X"
                            )

                    st.session_state.last_move_time = time.time()
                    st.rerun()

    st.write("")

    a,b,c = st.columns(3)

    with a:
        if st.button("🔄 NEW GAME",use_container_width=True):
            reset_board()
            st.rerun()

    with b:
        if st.button("↩ UNDO",use_container_width=True):
            undo()
            st.rerun()

    with c:
        if st.button("💡 HINT",use_container_width=True):
            hint = strategic_move(st.session_state.board,"X")
            st.session_state.reason = (
                f"Hint: Try position {hint+1}."
                if hint is not None else "No available moves."
            )
            st.rerun()

    if st.button("🗑 RESET ALL SCORES",use_container_width=True):
        st.session_state.scores = {"X":0,"O":0,"Draw":0}
        st.session_state.games = 0
        st.session_state.player_moves = 0
        st.session_state.optimal_moves = 0
        st.session_state.streak = 0
        st.session_state.best_streak = 0
        st.session_state.achievements = []
        reset_board()
        st.rerun()

# ===================== INTELLIGENCE CENTER =====================

with intelligence:
    st.markdown("### 🧠 INTELLIGENCE CENTER")

    st.markdown(
        f"""
        <div class="panel">
            <p class="glow">AI PERSONALITY</p>
            <h3>{st.session_state.personality if mode == "Player vs AI" else "Two Player Mode"}</h3>
            <p>Difficulty: {st.session_state.difficulty if mode == "Player vs AI" else "Not applicable"}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("#### 💡 STRATEGY EXPLANATION")
    st.write(st.session_state.reason)

    st.markdown("---")
    st.markdown("#### 🔍 AI THINKING VISUALIZER")

    if st.session_state.thinking:
        st.caption("Evaluation of possible AI moves")
        for item in st.session_state.thinking:
            score = item["score"]
            label = (
                "Strong"
                if score > 0 else
                "Neutral"
                if score == 0 else
                "Risky"
            )
            st.write(
                f"Position {item['position']} — {label} "
                f"(evaluation: {score})"
            )
    else:
        st.caption("AI analysis will appear after the first AI turn.")

    st.markdown("---")
    st.markdown("#### 📈 PLAYER PERFORMANCE")

    accuracy = (
        st.session_state.optimal_moves/
        st.session_state.player_moves*100
        if st.session_state.player_moves else 0
    )

    st.metric("Optimal Move Rate",f"{accuracy:.1f}%")
    st.progress(int(min(accuracy,100)))

# ===================== ACHIEVEMENTS =====================

st.markdown("---")
st.markdown("### 🏅 PLAYER ACHIEVEMENTS")

achievement_names = [
    ("First Match","Play your first completed match"),
    ("Winning Streak","Win three consecutive matches")
]

ach_cols = st.columns(2)

for col,(name,description) in zip(ach_cols,achievement_names):
    with col:
        unlocked = name in st.session_state.achievements
        st.markdown(f"""
        <div class="panel">
            <h3>{'🏆' if unlocked else '🔒'} {name}</h3>
            <p>{description}</p>
            <p class="glow">{'UNLOCKED' if unlocked else 'LOCKED'}</p>
        </div>
        """,unsafe_allow_html=True)

# ===================== MATCH HISTORY =====================

st.markdown("---")
st.markdown("### 📜 MATCH HISTORY")

if st.session_state.history:
    for item in reversed(st.session_state.history[-12:]):
        st.write("•",item)
else:
    st.caption("Your match history will appear here.")

# ===================== PROJECT INFORMATION =====================

st.markdown("---")

with st.expander("🚀 ABOUT AI EVOLUTION"):
    st.markdown("""
    **AI Evolution 3.0** is an intelligent remake of the
    classic Tic Tac Toe game.

    **Core technologies**
    - Python
    - Streamlit
    - Minimax Algorithm
    - Game Tree Search

    **Innovative features**
    - Multiple AI personalities
    - Strategic recommendations
    - AI decision visualization
    - Player performance analytics
    - Achievement system

    **Social impact**

    Encourages logical reasoning, strategic planning
    and problem-solving through interactive gaming.
    """)

st.markdown(
    '<div class="footer">AI EVOLUTION 3.0 | BUILT FOR GAME FOR GOOD 2026</div>',
    unsafe_allow_html=True
)
