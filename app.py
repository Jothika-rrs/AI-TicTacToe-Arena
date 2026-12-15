
import streamlit as st
import random
import time

st.set_page_config(
    page_title="NEXUS 3D | AI Arena",
    page_icon="🎮",
    layout="wide"
)

# -------------------- DESIGN --------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Inter:wght@400;600;700&display=swap');

.stApp {
    background:
      radial-gradient(ellipse at 10% 10%, #17245a 0%, transparent 38%),
      radial-gradient(ellipse at 90% 80%, #35134f 0%, transparent 38%),
      linear-gradient(135deg,#070b18,#10152b,#080b18);
    color: #eef5ff;
    font-family: 'Inter', sans-serif;
}

header, footer {visibility:hidden;}

.block-container {
    padding-top: 2rem;
    max-width: 1150px;
}

h1,h2,h3 {
    font-family: 'Orbitron', sans-serif !important;
}

.hero {
    text-align:center;
    padding: 28px 15px;
    border: 1px solid rgba(91,190,255,.25);
    border-radius: 22px;
    background: linear-gradient(120deg,rgba(21,42,87,.85),rgba(48,20,83,.75));
    box-shadow: 0 0 35px rgba(0,180,255,.12), inset 0 0 30px rgba(120,80,255,.08);
    margin-bottom: 25px;
}

.hero h1 {
    font-size: clamp(32px,5vw,55px);
    letter-spacing: 5px;
    background: linear-gradient(90deg,#55eaff,#a88aff,#ff5ce1);
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;
    margin-bottom: 5px;
}

.hero p {
    color:#b9c9ec;
    letter-spacing:3px;
    font-size:12px;
}

.panel {
    background:linear-gradient(145deg,rgba(28,43,77,.88),rgba(15,22,45,.94));
    border:1px solid rgba(107,190,255,.2);
    border-radius:17px;
    padding:18px;
    box-shadow:0 12px 30px rgba(0,0,0,.3);
    margin-bottom:15px;
}

.stat {
    background:linear-gradient(145deg,#17294c,#10172e);
    border:1px solid rgba(91,190,255,.3);
    border-radius:15px;
    padding:16px;
    text-align:center;
    box-shadow:0 7px 0 #080e20, 0 12px 25px rgba(0,0,0,.3);
}

.stat h2 {
    color:#5ceaff;
    margin:0;
    font-size:29px;
}

.stat p {
    color:#aab9d9;
    margin:4px 0 0 0;
    font-size:12px;
    letter-spacing:1px;
}

div.stButton > button {
    border-radius:14px;
    border:1px solid rgba(89,210,255,.45);
    background:linear-gradient(145deg,#263c68,#111c39);
    color:#ffffff;
    font-family:'Orbitron',sans-serif;
    font-weight:700;
    box-shadow:0 7px 0 #080d1c, 0 12px 20px rgba(0,0,0,.35);
    transition:all .15s ease;
    min-height:55px;
}

div.stButton > button:hover {
    border-color:#58eaff;
    color:#65edff;
    transform:translateY(-3px);
    box-shadow:0 10px 0 #080d1c,0 0 22px rgba(45,210,255,.3);
}

div.stButton > button:active {
    transform:translateY(4px);
    box-shadow:0 2px 0 #080d1c;
}

[data-testid="stSidebar"] {
    background:linear-gradient(180deg,#101b37,#100e27);
    border-right:1px solid rgba(90,190,255,.2);
}

div[data-testid="stSelectbox"] label {
    color:#b8d8ff;
}

.status {
    text-align:center;
    padding:16px;
    border-radius:14px;
    background:rgba(31,57,99,.55);
    border:1px solid rgba(91,210,255,.25);
    color:#70eaff;
    font-family:'Orbitron',sans-serif;
    letter-spacing:1px;
    margin:15px 0;
}

.small {
    color:#91a6ce;
    font-size:12px;
    text-align:center;
}
</style>
""", unsafe_allow_html=True)


# -------------------- GAME LOGIC --------------------

def check_winner(b):
    lines = [
        (0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)
    ]
    for a, c, d in lines:
        if b[a] and b[a] == b[c] == b[d]:
            return b[a]
    if "" not in b:
        return "Draw"
    return None


def minimax(board, is_max):
    result = check_winner(board)

    if result == "O":
        return 10
    if result == "X":
        return -10
    if result == "Draw":
        return 0

    if is_max:
        best = -1000
        for i in range(9):
            if board[i] == "":
                board[i] = "O"
                best = max(best, minimax(board, False))
                board[i] = ""
        return best
    else:
        best = 1000
        for i in range(9):
            if board[i] == "":
                board[i] = "X"
                best = min(best, minimax(board, True))
                board[i] = ""
        return best


def ai_move(board, difficulty):
    available = [i for i in range(9) if board[i] == ""]

    if not available:
        return None

    if difficulty == "Easy":
        return random.choice(available)

    if difficulty == "Medium":
        # Try to win
        for i in available:
            board[i] = "O"
            if check_winner(board) == "O":
                board[i] = ""
                return i
            board[i] = ""

        # Block the player
        for i in available:
            board[i] = "X"
            if check_winner(board) == "X":
                board[i] = ""
                return i
            board[i] = ""

        if 4 in available:
            return 4
        return random.choice(available)

    # Impossible: Minimax
    best_score = -1000
    best_moves = []

    for i in available:
        board[i] = "O"
        score = minimax(board, False)
        board[i] = ""

        if score > best_score:
            best_score = score
            best_moves = [i]
        elif score == best_score:
            best_moves.append(i)

    return random.choice(best_moves)


# -------------------- SESSION STATE --------------------

defaults = {
    "board": [""] * 9,
    "finished": False,
    "result": None,
    "x_wins": 0,
    "o_wins": 0,
    "draws": 0,
    "moves": 0,
    "last_mode": "AI Battle",
    "history": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def new_game():
    st.session_state.board = [""] * 9
    st.session_state.finished = False
    st.session_state.result = None
    st.session_state.moves = 0


def record_result(result):
    if st.session_state.finished:
        return

    st.session_state.finished = True
    st.session_state.result = result

    if result == "X":
        st.session_state.x_wins += 1
    elif result == "O":
        st.session_state.o_wins += 1
    else:
        st.session_state.draws += 1

    st.session_state.history.insert(0, result)
    st.session_state.history = st.session_state.history[:10]


# -------------------- SIDEBAR --------------------

with st.sidebar:
    st.markdown("## ⚙️ GAME CONTROL")

    mode = st.selectbox(
        "Game Mode",
        ["AI Battle", "Two Players"]
    )

    difficulty = st.selectbox(
        "AI Difficulty",
        ["Easy", "Medium", "Impossible"],
        index=2,
        disabled=(mode == "Two Players")
    )

    st.markdown("---")
    st.markdown("### 🧠 AI PROFILE")

    if mode == "AI Battle":
        st.markdown("""
        <div class="panel">
        <h3 style="color:#65eaff;">NEXUS AI</h3>
        <p>Neural decision engine</p>
        <p>⚡ Tactical analysis</p>
        <p>🎯 Winning move detection</p>
        <p>🛡️ Defensive strategy</p>
        <p style="color:#5effb1;">● SYSTEM ONLINE</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Two players take turns on the same board.")

    if st.button("🔄 NEW GAME", use_container_width=True):
        new_game()
        st.rerun()

    if st.button("🗑️ RESET ALL SCORES", use_container_width=True):
        st.session_state.x_wins = 0
        st.session_state.o_wins = 0
        st.session_state.draws = 0
        st.session_state.history = []
        new_game()
        st.rerun()


# Reset the board when switching modes
if mode != st.session_state.last_mode:
    new_game()
    st.session_state.last_mode = mode


# -------------------- HEADER --------------------

st.markdown("""
<div class="hero">
    <h1>NEXUS 3D ARENA</h1>
    <p>ARTIFICIAL INTELLIGENCE • STRATEGY • GAMING</p>
    <div style="color:#5effb1;font-size:12px;">● AI CORE ACTIVE</div>
</div>
""", unsafe_allow_html=True)


# -------------------- SCOREBOARD --------------------

s1, s2, s3 = st.columns(3)

with s1:
    st.markdown(
        f'<div class="stat"><h2>{st.session_state.x_wins}</h2><p>PLAYER X WINS</p></div>',
        unsafe_allow_html=True
    )

with s2:
    st.markdown(
        f'<div class="stat"><h2>{st.session_state.o_wins}</h2><p>{"AI" if mode == "AI Battle" else "PLAYER O"} WINS</p></div>',
        unsafe_allow_html=True
    )

with s3:
    st.markdown(
        f'<div class="stat"><h2>{st.session_state.draws}</h2><p>DRAWS</p></div>',
        unsafe_allow_html=True
    )


# -------------------- GAME STATUS --------------------

board = st.session_state.board
result = check_winner(board)

if result and not st.session_state.finished:
    record_result(result)

if st.session_state.finished:
    if st.session_state.result == "Draw":
        message = "🤝 MATCH DRAW!"
    elif st.session_state.result == "X":
        message = "🏆 PLAYER X WINS!"
    else:
        message = "🏆 " + ("NEXUS AI WINS!" if mode == "AI Battle" else "PLAYER O WINS!")

    st.markdown(
        f'<div class="status">{message}</div>',
        unsafe_allow_html=True
    )
else:
    if mode == "AI Battle":
        st.markdown(
            '<div class="status">⚡ YOUR TURN — PLAYER X</div>',
            unsafe_allow_html=True
        )
    else:
        turn = "X" if board.count("X") == board.count("O") else "O"
        st.markdown(
            f'<div class="status">🎮 PLAYER {turn} TURN</div>',
            unsafe_allow_html=True
        )


# -------------------- GAME BOARD --------------------

left, center, right = st.columns([1, 2, 1])

with center:
    st.markdown(
        '<h3 style="text-align:center;color:#b6cfff;">◈ THE BATTLE GRID ◈</h3>',
        unsafe_allow_html=True
    )

    for row in range(3):
        cols = st.columns(3, gap="small")

        for col in range(3):
            index = row * 3 + col
            symbol = board[index]

            if symbol == "X":
                label = "✕"
            elif symbol == "O":
                label = "◯"
            else:
                label = "·"

            with cols[col]:
                if st.button(
                    label,
                    key=f"cell_{index}",
                    use_container_width=True,
                    disabled=(symbol != "" or st.session_state.finished)
                ):
                    if not st.session_state.finished:
                        # Human / Player X move
                        board[index] = "X"
                        st.session_state.moves += 1

                        outcome = check_winner(board)

                        if outcome:
                            record_result(outcome)

                        elif mode == "AI Battle":
                            # AI response
                            move = ai_move(board, difficulty)

                            if move is not None:
                                board[move] = "O"
                                st.session_state.moves += 1

                            outcome = check_winner(board)
                            if outcome:
                                record_result(outcome)

                        st.rerun()

    st.markdown(
        '<p class="small">SELECT A TILE TO MAKE YOUR MOVE</p>',
        unsafe_allow_html=True
    )


# -------------------- GAME INFORMATION --------------------

st.markdown("---")

a, b = st.columns(2)

with a:
    st.markdown("""
    <div class="panel">
    <h3 style="color:#62eaff;">🎯 HOW TO PLAY</h3>
    <p>✕ Player X starts the game.</p>
    <p>◯ AI or Player O responds.</p>
    <p>🏆 Match three symbols to win.</p>
    <p>🤝 Fill the board for a draw.</p>
    </div>
    """, unsafe_allow_html=True)

with b:
    st.markdown("""
    <div class="panel">
    <h3 style="color:#bd9aff;">🤖 AI TECHNOLOGY</h3>
    <p>• Minimax decision algorithm</p>
    <p>• Recursive game-tree search</p>
    <p>• Winning and blocking strategy</p>
    <p>• Different AI difficulty levels</p>
    </div>
    """, unsafe_allow_html=True)


# -------------------- MATCH HISTORY --------------------

with st.expander("📊 MATCH HISTORY"):
    if st.session_state.history:
        for i, item in enumerate(st.session_state.history, 1):
            if item == "Draw":
                st.write(f"{i}. 🤝 Draw")
            elif item == "X":
                st.write(f"{i}. 🏆 Player X won")
            else:
                st.write(f"{i}. 🏆 {'AI' if mode == 'AI Battle' else 'Player O'} won")
    else:
        st.write("No matches played yet. Start your first battle!")

st.markdown("""
<p class="small">
NEXUS 3D ARENA | AI-POWERED TIC-TAC-TOE
<br>Built for Game for Good 2026
</p>
""", unsafe_allow_html=True)
