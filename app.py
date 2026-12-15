
import streamlit as st
import sqlite3
import random
import math
import time
import json
import plotly.graph_objects as go
import streamlit.components.v1 as components

# =====================================================
# NEXUS AI 4.0
# =====================================================

st.set_page_config(
    page_title="NEXUS AI 4.0",
    page_icon="⚡",
    layout="wide"
)

DB = "nexus_ai.db"

# -------------------- DATABASE -----------------------

def connect():
    return sqlite3.connect(DB, check_same_thread=False)

def setup_db():
    with connect() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS q_values(
            state TEXT,
            action INTEGER,
            value REAL,
            PRIMARY KEY(state, action)
        )
        """)
        db.execute("""
        CREATE TABLE IF NOT EXISTS matches(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player TEXT,
            result TEXT,
            engine TEXT,
            mode TEXT,
            moves INTEGER,
            duration REAL,
            created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        db.execute("""
        CREATE TABLE IF NOT EXISTS leaderboard(
            player TEXT PRIMARY KEY,
            wins INTEGER DEFAULT 0,
            losses INTEGER DEFAULT 0,
            draws INTEGER DEFAULT 0
        )
        """)

setup_db()

def load_q():
    table = {}
    with connect() as db:
        rows = db.execute(
            "SELECT state,action,value FROM q_values"
        ).fetchall()

    for state, action, value in rows:
        table.setdefault(state, [0.0] * 9)
        table[state][action] = value

    return table

def save_q(table):
    rows = []
    for state, values in table.items():
        for action, value in enumerate(values):
            if value != 0:
                rows.append((state, action, float(value)))

    with connect() as db:
        db.executemany("""
        INSERT INTO q_values(state,action,value)
        VALUES(?,?,?)
        ON CONFLICT(state,action)
        DO UPDATE SET value=excluded.value
        """, rows)

def save_match(player, result, engine, mode, moves, duration):
    with connect() as db:
        db.execute("""
        INSERT OR IGNORE INTO leaderboard(player)
        VALUES(?)
        """, (player,))

        if result == "Win":
            db.execute(
                "UPDATE leaderboard SET wins=wins+1 WHERE player=?",
                (player,)
            )
        elif result == "Loss":
            db.execute(
                "UPDATE leaderboard SET losses=losses+1 WHERE player=?",
                (player,)
            )
        else:
            db.execute(
                "UPDATE leaderboard SET draws=draws+1 WHERE player=?",
                (player,)
            )

        db.execute("""
        INSERT INTO matches(player,result,engine,mode,moves,duration)
        VALUES(?,?,?,?,?,?)
        """, (player, result, engine, mode, moves, duration))

# -------------------- SESSION STATE ------------------

defaults = {
    "board": [""] * 9,
    "turn": "X",
    "finished": False,
    "winner": None,
    "winning_line": None,
    "scores": {"X": 0, "O": 0, "Draw": 0},
    "games": 0,
    "history": [],
    "undo": [],
    "reason": "Welcome to Nexus AI. Start your game!",
    "thinking": [],
    "player_moves": 0,
    "optimal_moves": 0,
    "streak": 0,
    "best_streak": 0,
    "achievements": [],
    "start_time": time.time(),
    "match_saved": False,
    "match_duration": 0,
    "tournament": {"X": 0, "O": 0, "Draw": 0},
    "training_games": 0,
    "q_table": None,
    "config": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

if st.session_state.q_table is None:
    st.session_state.q_table = load_q()

# -------------------- GAME ENGINE --------------------

LINES = [
    (0,1,2), (3,4,5), (6,7,8),
    (0,3,6), (1,4,7), (2,5,8),
    (0,4,8), (2,4,6)
]

def moves(board):
    return [i for i, v in enumerate(board) if v == ""]

def outcome(board):
    for line in LINES:
        a,b,c = line
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], line

    if "" not in board:
        return "Draw", None

    return None, None

def terminal_score(board, ai, depth):
    winner, _ = outcome(board)

    if winner == ai:
        return 10 - depth
    if winner is not None and winner != "Draw":
        return depth - 10
    if winner == "Draw":
        return 0

    return None

def minimax(board, turn, ai, depth=0,
            alpha=-math.inf, beta=math.inf):

    score = terminal_score(board, ai, depth)

    if score is not None:
        return score

    if turn == ai:
        best = -math.inf

        for pos in moves(board):
            board[pos] = turn

            value = minimax(
                board,
                "X" if turn == "O" else "O",
                ai,
                depth + 1,
                alpha,
                beta
            )

            board[pos] = ""
            best = max(best, value)
            alpha = max(alpha, best)

            if beta <= alpha:
                break

        return best

    best = math.inf

    for pos in moves(board):
        board[pos] = turn

        value = minimax(
            board,
            "X" if turn == "O" else "O",
            ai,
            depth + 1,
            alpha,
            beta
        )

        board[pos] = ""
        best = min(best, value)
        beta = min(beta, best)

        if beta <= alpha:
            break

    return best

def candidate_scores(board, symbol):
    scores = {}

    for pos in moves(board):
        board[pos] = symbol
        scores[pos] = minimax(
            board,
            "X" if symbol == "O" else "O",
            symbol,
            depth=1
        )
        board[pos] = ""

    return scores

def winning_move(board, symbol):
    for pos in moves(board):
        board[pos] = symbol
        winner, _ = outcome(board)
        board[pos] = ""

        if winner == symbol:
            return pos

    return None

# -------------------- STRATEGY EXPLANATIONS ----------

def explain(board, pos, symbol):
    if pos is None:
        return "No available move."

    test = board.copy()
    test[pos] = symbol
    winner, _ = outcome(test)

    if winner == symbol:
        return "Winning move: completes a winning combination."

    enemy = "O" if symbol == "X" else "X"

    if winning_move(board, enemy) == pos:
        return "Defensive move: prevents an immediate opponent win."

    if pos == 4:
        return "Centre control: creates multiple winning possibilities."

    if pos in [0,2,6,8]:
        return "Corner strategy: creates future attack opportunities."

    return "Strategic positioning: maintains future options."

# -------------------- AI PERSONALITIES ---------------

def minimax_ai(board, difficulty, personality):
    available = moves(board)

    if not available:
        return None

    win = winning_move(board, "O")
    block = winning_move(board, "X")

    if personality == "Aggressive" and win is not None:
        return win

    if personality == "Defensive" and block is not None:
        return block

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

    scores = candidate_scores(board, "O")
    best_score = max(scores.values())

    best = [
        pos for pos, score in scores.items()
        if score == best_score
    ]

    if personality == "Unpredictable":
        # Random choice among strategically equivalent moves.
        return random.choice(best)

    return random.choice(best)

# -------------------- Q LEARNING ---------------------

def state_key(board, player):
    return "".join(board) + "|" + player

def q_values(table, state):
    if state not in table:
        table[state] = [0.0] * 9
    return table[state]

def q_choose(table, board, player, epsilon=0):
    available = moves(board)

    if not available:
        return None

    values = q_values(table, state_key(board, player))

    if random.random() < epsilon:
        return random.choice(available)

    best = max(values[pos] for pos in available)
    choices = [p for p in available if values[p] == best]

    return random.choice(choices)

def train_ai(episodes=3000):
    table = st.session_state.q_table
    alpha = 0.25
    gamma = 0.90

    for episode in range(episodes):
        board = [""] * 9
        player = "X"
        epsilon = max(0.03, 0.30 * (1 - episode / episodes))

        for _ in range(9):
            state = state_key(board, player)
            action = q_choose(table, board, player, epsilon)

            if action is None:
                break

            board[action] = player
            winner, _ = outcome(board)

            if winner is not None:
                reward = (
                    1 if winner == player else
                    -1 if winner != "Draw" else 0
                )
                old = q_values(table, state)[action]
                target = reward
            else:
                next_player = "O" if player == "X" else "X"
                next_state = state_key(board, next_player)
                next_values = q_values(table, next_state)
                next_moves = moves(board)

                target = -gamma * max(
                    next_values[p] for p in next_moves
                )
                old = q_values(table, state)[action]

            q_values(table, state)[action] = (
                old + alpha * (target - old)
            )

            if winner is not None:
                break

            player = "O" if player == "X" else "X"

    st.session_state.q_table = table
    st.session_state.training_games += episodes
    save_q(table)

def q_ai(board):
    table = st.session_state.q_table
    state = state_key(board, "O")

    if state not in table:
        return minimax_ai(board, "Impossible", "Strategist")

    return q_choose(table, board, "O")

# -------------------- MATCH CONTROL ------------------

def reset_game():
    st.session_state.board = [""] * 9
    st.session_state.turn = "X"
    st.session_state.finished = False
    st.session_state.winner = None
    st.session_state.winning_line = None
    st.session_state.history = []
    st.session_state.undo = []
    st.session_state.reason = "New match started."
    st.session_state.thinking = []
    st.session_state.start_time = time.time()
    st.session_state.match_saved = False
    st.session_state.match_duration = 0

def save_snapshot():
    st.session_state.undo.append({
        "board": st.session_state.board.copy(),
        "turn": st.session_state.turn,
        "history": st.session_state.history.copy(),
        "reason": st.session_state.reason,
        "thinking": st.session_state.thinking.copy()
    })

def undo_game(mode):
    if not st.session_state.undo or st.session_state.finished:
        return

    if mode != "Two Players" and len(st.session_state.undo) >= 1:
        # Restore before the most recent player turn.
        st.session_state.undo.pop()

    if st.session_state.undo:
        snap = st.session_state.undo.pop()
    else:
        snap = {
            "board": [""] * 9,
            "turn": "X",
            "history": [],
            "reason": "Moves undone.",
            "thinking": []
        }

    st.session_state.board = snap["board"]
    st.session_state.turn = snap["turn"]
    st.session_state.history = snap["history"]
    st.session_state.reason = snap["reason"]
    st.session_state.thinking = snap["thinking"]

def finish_game(player, engine, mode):
    winner, line = outcome(st.session_state.board)

    if winner is None or st.session_state.finished:
        return False

    st.session_state.finished = True
    st.session_state.winner = winner
    st.session_state.winning_line = line
    st.session_state.scores[winner] += 1
    st.session_state.match_duration = (
        time.time() - st.session_state.start_time
    )

    if winner == "X":
        st.session_state.streak += 1
        st.session_state.best_streak = max(
            st.session_state.streak,
            st.session_state.best_streak
        )
        if st.session_state.streak >= 3:
            if "Winning Streak" not in st.session_state.achievements:
                st.session_state.achievements.append("Winning Streak")
        st.balloons()

    elif winner == "O":
        st.session_state.streak = 0

    if "First Match" not in st.session_state.achievements:
        st.session_state.achievements.append("First Match")

    if mode == "Tournament vs AI":
        st.session_state.tournament[winner] += 1

    if not st.session_state.match_saved and mode != "Two Players":
        result_name = (
            "Draw" if winner == "Draw" else
            "Win" if winner == "X" else "Loss"
        )

        save_match(
            player,
            result_name,
            engine,
            mode,
            len(st.session_state.history),
            st.session_state.match_duration
        )
        st.session_state.match_saved = True

    return True

# -------------------- CSS ----------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;800&display=swap');

.stApp {
    background:
    radial-gradient(circle at 10% 5%,#17365b 0%,transparent 35%),
    radial-gradient(circle at 90% 90%,#342052 0%,transparent 35%),
    #080d19;
    color:white;
}
.main-title {
    text-align:center;
    font-family:Orbitron,sans-serif;
    font-size:clamp(30px,5vw,55px);
    font-weight:800;
    color:#57e4ff;
    letter-spacing:4px;
    text-shadow:0 0 20px #168cbb;
}
.sub-title {
    text-align:center;
    color:#a8bbd8;
    letter-spacing:4px;
    font-size:12px;
    margin-bottom:28px;
}
.panel {
    background:linear-gradient(145deg,#192b46,#111b30);
    border:1px solid #315477;
    border-radius:15px;
    padding:17px;
    margin-bottom:12px;
}
.stat {
    background:#172944;
    border:1px solid #315477;
    border-radius:13px;
    text-align:center;
    padding:15px 5px;
}
.stat-value {
    font-family:Orbitron,sans-serif;
    color:#57e4ff;
    font-size:26px;
    font-weight:bold;
}
.stat-label {
    color:#a6b8d4;
    font-size:10px;
    letter-spacing:1px;
}
div.stButton>button {
    background:linear-gradient(140deg,#172d4a,#102038);
    color:#65e8ff;
    border:1px solid #315b84;
    border-radius:12px;
    min-height:76px;
    font-size:27px;
    font-weight:bold;
}
div.stButton>button:hover {
    background:#20446a;
    border-color:#62eaff;
    color:white;
    box-shadow:0 0 16px #20a8d0;
}
div.stButton>button:disabled {
    opacity:.88;
}
.footer {
    text-align:center;
    color:#788ba9;
    padding:25px;
    font-size:12px;
}
</style>
""", unsafe_allow_html=True)

# -------------------- HEADER -------------------------

st.markdown(
    '<div class="main-title">NEXUS AI 4.0</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="sub-title">INTELLIGENCE • STRATEGY • EVOLUTION</div>',
    unsafe_allow_html=True
)

# -------------------- SIDEBAR ------------------------

with st.sidebar:
    st.markdown("## ⚙️ COMMAND CENTER")

    player = st.text_input(
        "Player name",
        "Player 1",
        max_chars=25
    ).strip() or "Player 1"

    mode = st.selectbox(
        "Game mode",
        ["Player vs AI", "Two Players", "Tournament vs AI"]
    )

    engine = st.selectbox(
        "AI engine",
        ["Minimax AI", "Q-Learning AI"],
        disabled=mode == "Two Players"
    )

    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Impossible"],
        disabled=mode == "Two Players" or engine == "Q-Learning AI"
    )

    personality = st.selectbox(
        "AI personality",
        ["Strategist", "Aggressive", "Defensive", "Unpredictable"],
        disabled=mode == "Two Players" or engine == "Q-Learning AI"
    )

    st.markdown("---")
    st.markdown("### 🧠 AI LEARNING LAB")
    st.write("Training episodes:", st.session_state.training_games)
    st.write("Learned states:", len(st.session_state.q_table))

    if st.button("⚡ TRAIN Q-LEARNING AI", use_container_width=True):
        with st.spinner("Training AI through self-play..."):
            train_ai(3000)
        st.success("Training completed!")
        st.rerun()

    st.caption("Q-Learning improves its action values through self-play.")

# Reset game if the player changes game settings
current_config = (mode, engine, difficulty, personality)

if st.session_state.config is None:
    st.session_state.config = current_config
elif st.session_state.config != current_config:
    st.session_state.config = current_config
    reset_game()
    st.rerun()

# -------------------- SCOREBOARD ---------------------

wins = st.session_state.scores["X"]
losses = st.session_state.scores["O"]
draws = st.session_state.scores["Draw"]
games = st.session_state.games

rate = wins / games * 100 if games else 0

cols = st.columns(4)

for col, (label, value) in zip(cols, [
    ("PLAYER WINS", wins),
    ("AI WINS", losses),
    ("DRAWS", draws),
    ("WIN RATE", f"{rate:.1f}%")
]):
    with col:
        st.markdown(f"""
        <div class="stat">
            <div class="stat-value">{value}</div>
            <div class="stat-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)

st.write("")

# -------------------- MAIN GAME ----------------------

game_col, ai_col = st.columns([1.15, 1])

with game_col:
    st.markdown("### 🎮 GAME ARENA")

    if st.session_state.finished:
        if st.session_state.winner == "Draw":
            st.info("🤝 MATCH DRAW!")
        elif st.session_state.winner == "X":
            st.success("🏆 PLAYER X WINS!")
        else:
            st.error("🤖 PLAYER O WINS!")
    else:
        st.info("Current turn: " + st.session_state.turn)

    for r in range(3):
        row = st.columns(3)

        for c in range(3):
            pos = r * 3 + c
            value = st.session_state.board[pos]

            label = (
                "✕" if value == "X"
                else "○" if value == "O"
                else "·"
            )

            if (
                st.session_state.winning_line
                and pos in st.session_state.winning_line
            ):
                label = "🏆 " + label

            with row[c]:
                disabled = (
                    value != ""
                    or st.session_state.finished
                    or (
                        mode != "Two Players"
                        and st.session_state.turn != "X"
                    )
                )

                if st.button(
                    label,
                    key=f"cell_{pos}",
                    use_container_width=True,
                    disabled=disabled
                ):
                    save_snapshot()

                    board_before = st.session_state.board.copy()

                    if mode == "Two Players":
                        symbol = st.session_state.turn
                        st.session_state.board[pos] = symbol
                        st.session_state.history.append(
                            f"Player {symbol} → Position {pos+1}"
                        )
                        st.session_state.player_moves += 1

                        finish_game(player, engine, mode)

                        if not st.session_state.finished:
                            st.session_state.turn = (
                                "O" if symbol == "X" else "X"
                            )

                    else:
                        scores = candidate_scores(board_before, "X")

                        if scores:
                            best = max(scores.values())
                            if scores.get(pos) == best:
                                st.session_state.optimal_moves += 1

                        st.session_state.player_moves += 1
                        st.session_state.board[pos] = "X"
                        st.session_state.history.append(
                            f"Player X → Position {pos+1}"
                        )

                        st.session_state.reason = (
                            "Your move: " + explain(board_before, pos, "X")
                        )

                        if not finish_game(player, engine, mode):
                            board_before_ai = st.session_state.board.copy()

                            if engine == "Q-Learning AI":
                                ai_pos = q_ai(board_before_ai)
                            else:
                                ai_pos = minimax_ai(
                                    board_before_ai,
                                    difficulty,
                                    personality
                                )

                            candidates = candidate_scores(
                                board_before_ai, "O"
                            )

                            st.session_state.thinking = [
                                {"position": p+1, "score": score}
                                for p, score in candidates.items()
                            ]

                            if ai_pos is not None:
                                st.session_state.board[ai_pos] = "O"
                                st.session_state.history.append(
                                    f"AI O → Position {ai_pos+1}"
                                )
                                st.session_state.reason = (
                                    explain(board_before_ai, ai_pos, "O")
                                )

                            finish_game(player, engine, mode)

                    st.rerun()

    st.write("")

    b1, b2, b3 = st.columns(3)

    with b1:
        if st.button("🔄 NEW MATCH", use_container_width=True):
            reset_game()
            st.rerun()

    with b2:
        if st.button(
            "↩ UNDO",
            use_container_width=True,
            disabled=st.session_state.finished or not st.session_state.undo
        ):
            undo_game(mode)
            st.rerun()

    with b3:
        if st.button("💡 HINT", use_container_width=True):
            options = candidate_scores(
                st.session_state.board, "X"
            )
            if options:
                best = max(options.values())
                choices = [
                    p for p, score in options.items()
                    if score == best
                ]
                hint = random.choice(choices)
                st.session_state.reason = (
                    f"Recommended position: {hint+1}. "
                    + explain(st.session_state.board, hint, "X")
                )
            else:
                st.session_state.reason = "No moves available."
            st.rerun()

    if mode == "Tournament vs AI":
        st.markdown("#### 🏆 TOURNAMENT SCORE")
        t = st.session_state.tournament
        st.write(
            f"Player: {t['X']} | AI: {t['O']} | Draws: {t['Draw']}"
        )

        if t["X"] >= 3 or t["O"] >= 3:
            st.success(
                "Tournament champion: " +
                ("Player X" if t["X"] >= 3 else "AI O")
            )

        if st.button("RESET TOURNAMENT"):
            st.session_state.tournament = {
                "X": 0, "O": 0, "Draw": 0
            }
            reset_game()
            st.rerun()

# -------------------- INTELLIGENCE CENTER ------------

with ai_col:
    st.markdown("### 🧠 INTELLIGENCE CENTER")

    st.markdown(f"""
    <div class="panel">
        <p style="color:#57e4ff">ACTIVE AI ENGINE</p>
        <h3>{engine if mode != "Two Players" else "Human vs Human"}</h3>
        <p>Personality: {personality if mode != "Two Players" else "Two Players"}</p>
        <p>Difficulty: {difficulty if mode != "Two Players" else "N/A"}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### 💡 DECISION EXPLANATION")
    st.write(st.session_state.reason)

    st.markdown("---")
    st.markdown("#### 🔮 PREDICTIVE INTELLIGENCE")

    x_threat = winning_move(st.session_state.board, "X")
    o_threat = winning_move(st.session_state.board, "O")

    if o_threat is not None:
        st.success(f"AI winning opportunity: Position {o_threat+1}")
    elif x_threat is not None:
        st.warning(f"Player threat detected: Position {x_threat+1}")
    else:
        st.info("No immediate winning move detected.")

    st.markdown("---")
    st.markdown("#### 🌳 AI DECISION VISUALIZER")

    if st.session_state.thinking:
        fig = go.Figure(
            go.Bar(
                x=[
                    f"Position {x['position']}"
                    for x in st.session_state.thinking
                ],
                y=[
                    x["score"] for x in st.session_state.thinking
                ],
                text=[
                    x["score"] for x in st.session_state.thinking
                ],
                textposition="outside"
            )
        )

        fig.update_layout(
            title="Candidate move evaluation",
            height=300,
            margin=dict(l=10, r=10, t=50, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e8f4ff"),
            yaxis_title="Minimax score"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.caption("AI analysis appears after an AI move.")

    st.markdown("---")
    st.markdown("#### 📊 PLAYER ACCURACY")

    accuracy = (
        st.session_state.optimal_moves /
        st.session_state.player_moves * 100
        if st.session_state.player_moves else 0
    )

    st.metric("Optimal Move Rate", f"{accuracy:.1f}%")
    st.progress(int(min(accuracy, 100)))

# -------------------- VOICE COACH --------------------

st.markdown("---")
st.markdown("### 🎙️ AI VOICE COACH")

speech = json.dumps(st.session_state.reason)

components.html(f"""
<div style="background:#14243b;padding:14px;border-radius:12px;
border:1px solid #315477;font-family:Arial">
<button onclick="speak()" style="padding:11px 17px;
background:#17628b;color:white;border:0;border-radius:8px">
🔊 SPEAK EXPLANATION
</button>
<button onclick="stop()" style="padding:11px 17px;
background:#54345e;color:white;border:0;border-radius:8px">
■ STOP
</button>
<script>
function speak(){{
 if(!window.speechSynthesis) return;
 window.speechSynthesis.cancel();
 let u=new SpeechSynthesisUtterance({speech});
 u.rate=0.95;
 window.speechSynthesis.speak(u);
}}
function stop(){{
 if(window.speechSynthesis) window.speechSynthesis.cancel();
}}
</script>
</div>
""", height=75)

# -------------------- ANALYTICS ----------------------

st.markdown("---")
st.markdown("### 📈 PLAYER ANALYTICS")

a,b,c,d = st.columns(4)

a.metric("Matches", st.session_state.games)
b.metric("Optimal Moves", st.session_state.optimal_moves)
c.metric("Current Streak", st.session_state.streak)
d.metric("Best Streak", st.session_state.best_streak)

# -------------------- ACHIEVEMENTS --------------------

st.markdown("---")
st.markdown("### 🏅 ACHIEVEMENTS")

for name, description in [
    ("First Match", "Complete your first match."),
    ("Winning Streak", "Win three consecutive matches.")
]:
    unlocked = name in st.session_state.achievements
    st.markdown(
        f"**{'🏆' if unlocked else '🔒'} {name}** — "
        f"{'UNLOCKED' if unlocked else 'LOCKED'}"
    )
    st.caption(description)

# -------------------- LEADERBOARD --------------------

st.markdown("---")
st.markdown("### 🌍 LEADERBOARD")

with connect() as db:
    leaders = db.execute("""
    SELECT player,wins,losses,draws
    FROM leaderboard
    ORDER BY wins DESC
    LIMIT 20
    """).fetchall()

if leaders:
    st.dataframe(
        [
            {
                "Player": x[0],
                "Wins": x[1],
                "Losses": x[2],
                "Draws": x[3]
            }
            for x in leaders
        ],
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("Complete a match to appear on the leaderboard.")

# -------------------- MATCH HISTORY ------------------

st.markdown("---")
st.markdown("### 📜 MATCH HISTORY")

with connect() as db:
    records = db.execute("""
    SELECT player,result,engine,mode,moves,duration,created
    FROM matches
    ORDER BY id DESC
    LIMIT 20
    """).fetchall()

if records:
    st.dataframe(
        [
            {
                "Player": x[0],
                "Result": x[1],
                "AI": x[2],
                "Mode": x[3],
                "Moves": x[4],
                "Duration": f"{x[5]:.1f}s",
                "Date": x[6]
            }
            for x in records
        ],
        use_container_width=True,
        hide_index=True
    )
else:
    st.caption("Your completed matches will appear here.")

# -------------------- ABOUT --------------------------

st.markdown("---")

with st.expander("🚀 ABOUT NEXUS AI 4.0"):
    st.markdown("""
    **NEXUS AI 4.0** transforms classic Tic Tac Toe into
    an intelligent gaming and learning platform.

    **Artificial Intelligence**
    - Minimax with Alpha-Beta pruning
    - Q-Learning through self-play
    - Strategic candidate evaluation
    - Predictive threat detection

    **Platform**
    - Python
    - Streamlit
    - SQLite
    - Plotly

    **Social Impact**

    Encourages logical thinking, decision-making,
    strategic planning and problem-solving.

    **AI Transparency**

    Minimax searches future game states.
    Q-Learning updates action values through self-play.
    These are separate AI approaches.
    """)

st.markdown(
    '<div class="footer">NEXUS AI 4.0 | GAME FOR GOOD 2026 | '
    'INTELLIGENCE MEETS STRATEGY</div>',
    unsafe_allow_html=True
)
