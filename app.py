

import streamlit as st
import streamlit.components.v1 as components
import csv
from io import StringIO
from datetime import datetime

from game_logic import check_winner, is_draw, get_game_status
from ai_engine import get_ai_move


# ==========================================
# SMART ARENA - MAIN APPLICATION
# ==========================================

st.set_page_config(
    page_title="Smart Arena | Tic Tac Toe AI",
    page_icon="🎮",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "board": [""] * 9,
    "player_score": 0,
    "ai_score": 0,
    "draw_score": 0,
    "game_over": False,
    "difficulty": "Impossible",
    "history": [],
    "undo_stack": [],
    "ai_explanation": "Waiting for your move...",
    "status": "Your turn! You are X.",
    "celebrate": False,
    "sound_enabled": True
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: #101827;
    color: white;
}

.main-title {
    font-size: 43px;
    font-weight: 800;
    color: #67E8F9;
    text-align: center;
}

.subtitle {
    text-align: center;
    color: #D1D5DB;
    margin-bottom: 25px;
}

.stat-card {
    background: #263449;
    padding: 20px;
    border: 1px solid #38BDF8;
    border-radius: 14px;
    text-align: center;
}

.stat-number {
    color: #67E8F9;
    font-size: 32px;
    font-weight: bold;
}

.stat-label {
    color: white;
    font-size: 14px;
}

div.stButton > button {
    background: #263449;
    color: white;
    border: 2px solid #38BDF8;
    border-radius: 12px;
    height: 85px;
    font-size: 32px;
    font-weight: bold;
}

div.stButton > button:hover {
    background: #0E7490;
    color: white;
    border-color: #67E8F9;
}

section[data-testid="stSidebar"] {
    background: #182438;
}

div[data-testid="stAlert"] {
    background: #263449;
}

/* CHAMPION CELEBRATION */

.winner-card {
    background: linear-gradient(
        135deg,
        #164E63,
        #312E81,
        #581C87
    );
    border: 3px solid #67E8F9;
    border-radius: 22px;
    padding: 35px 20px;
    text-align: center;
    margin: 25px 0;
    box-shadow: 0 0 25px rgba(103,232,249,0.5);
    animation: winnerGlow 1.5s infinite alternate;
}

.trophy-icon {
    font-size: 85px;
    line-height: 1.4;
    animation: trophyBounce 1s ease-in-out infinite alternate;
}

.winner-heading {
    color: #FFFFFF;
    font-size: 36px;
    font-weight: 900;
    margin-top: 10px;
    letter-spacing: 2px;
}

.winner-description {
    color: #A5F3FC;
    font-size: 19px;
    margin-top: 12px;
}

.victory-tag {
    display: inline-block;
    margin-top: 18px;
    padding: 10px 25px;
    background: #FDE68A;
    color: #172554;
    font-size: 17px;
    font-weight: bold;
    border-radius: 30px;
}

@keyframes trophyBounce {
    from {
        transform: translateY(0px) scale(1);
    }
    to {
        transform: translateY(-12px) scale(1.08);
    }
}

@keyframes winnerGlow {
    from {
        box-shadow: 0 0 12px #38BDF8;
    }
    to {
        box-shadow: 0 0 35px #A78BFA;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SOUND EFFECTS
# ==========================================

def play_sound(sound_type="move"):

    if not st.session_state.sound_enabled:
        return

    frequencies = {
        "move": 440,
        "ai": 520,
        "win": 750,
        "lose": 250,
        "draw": 350
    }

    frequency = frequencies.get(sound_type, 440)

    components.html(
        f"""
        <script>
        try {{
            const audioContext = new (
                window.AudioContext ||
                window.webkitAudioContext
            )();

            const oscillator = audioContext.createOscillator();
            const gain = audioContext.createGain();

            oscillator.type = "sine";
            oscillator.frequency.value = {frequency};

            gain.gain.setValueAtTime(
                0.12,
                audioContext.currentTime
            );

            gain.gain.exponentialRampToValueAtTime(
                0.001,
                audioContext.currentTime + 0.15
            );

            oscillator.connect(gain);
            gain.connect(audioContext.destination);

            oscillator.start();
            oscillator.stop(audioContext.currentTime + 0.15);

        }} catch (error) {{
            console.log("Sound unavailable:", error);
        }}
        </script>
        """,
        height=0
    )


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def save_undo_state():

    st.session_state.undo_stack.append({
        "board": st.session_state.board.copy(),
        "game_over": st.session_state.game_over,
        "player_score": st.session_state.player_score,
        "ai_score": st.session_state.ai_score,
        "draw_score": st.session_state.draw_score,
        "history_length": len(st.session_state.history),
        "ai_explanation": st.session_state.ai_explanation,
        "status": st.session_state.status
    })


def finish_game():

    winner = check_winner(st.session_state.board)

    if winner == "X":

        st.session_state.player_score += 1
        st.session_state.status = "🎉 Congratulations! You Won!"
        st.session_state.celebrate = True

        result = "Player Won"

        play_sound("win")

    elif winner == "O":

        st.session_state.ai_score += 1
        st.session_state.status = "🤖 AI Wins! Better Luck Next Time!"

        result = "AI Won"

        play_sound("lose")

    else:

        st.session_state.draw_score += 1
        st.session_state.status = "🤝 Match Draw!"

        result = "Draw"

        play_sound("draw")

    st.session_state.game_over = True

    st.session_state.history.append({
        "Match": len(st.session_state.history) + 1,
        "Result": result,
        "Difficulty": st.session_state.difficulty,
        "Date": datetime.now().strftime("%d-%m-%Y %H:%M")
    })


def restart_game():

    st.session_state.board = [""] * 9
    st.session_state.game_over = False
    st.session_state.undo_stack = []
    st.session_state.ai_explanation = "Waiting for your move..."
    st.session_state.status = "Your turn! You are X."
    st.session_state.celebrate = False


def undo_move():

    if st.session_state.undo_stack:

        previous = st.session_state.undo_stack.pop()

        st.session_state.board = previous["board"]
        st.session_state.game_over = previous["game_over"]

        st.session_state.player_score = previous["player_score"]
        st.session_state.ai_score = previous["ai_score"]
        st.session_state.draw_score = previous["draw_score"]

        st.session_state.history = (
            st.session_state.history[:previous["history_length"]]
        )

        st.session_state.ai_explanation = previous["ai_explanation"]
        st.session_state.status = previous["status"]
        st.session_state.celebrate = False


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.markdown("## SMART ARENA")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Game Arena",
        "AI Control Center",
        "Performance Dashboard",
        "Game History",
        "How AI Works"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### AI SETTINGS")

st.session_state.difficulty = st.sidebar.selectbox(
    "Select AI Difficulty",
    ["Easy", "Medium", "Impossible"],
    index=["Easy", "Medium", "Impossible"].index(
        st.session_state.difficulty
    )
)

st.sidebar.info("Human = X | AI = O")

st.session_state.sound_enabled = st.sidebar.checkbox(
    "🔊 Enable Sound Effects",
    value=st.session_state.sound_enabled
)

# ==========================================
# WINNER CELEBRATION
# ==========================================

if st.session_state.celebrate:

    st.balloons()

    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #164e63, #1e293b);
        border: 2px solid #67e8f9;
        border-radius: 20px;
        padding: 30px;
        text-align: center;
        margin: 20px 0;
    ">
        <div style="font-size: 65px;">🏆</div>
        <h1 style="color: #67e8f9;">
            YOU ARE THE CHAMPION!
        </h1>
        <p style="color: white; font-size: 18px;">
            Incredible strategy! You defeated the AI!
        </p>
        <h3 style="color: #facc15;">
            ★ VICTORY UNLOCKED ★
        </h3>
    </div>
    """, unsafe_allow_html=True)

    st.session_state.celebrate = False

# ==========================================
# TROPHY AND BALLOON CELEBRATION
# ==========================================

if st.session_state.celebrate:

    # Streamlit balloon animation
    st.balloons()

    # Custom champion screen
    st.markdown("""
    <div class="winner-card">

        <div class="trophy-icon">
            🏆
        </div>

        <div class="winner-heading">
            YOU ARE THE CHAMPION!
        </div>

        <div class="winner-description">
            Incredible strategy! You defeated the AI!
        </div>

        <div class="victory-tag">
            ★ VICTORY UNLOCKED ★
        </div>

    </div>
    """, unsafe_allow_html=True)

    st.session_state.celebrate = False


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">SMART ARENA</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Challenge the AI. Test your strategy. Become a champion!'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# GAME ARENA
# ==========================================

if page == "Game Arena":

    st.markdown("## GAME ARENA")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">
                {st.session_state.player_score}
            </div>
            <div class="stat-label">YOUR WINS</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">
                {st.session_state.ai_score}
            </div>
            <div class="stat-label">AI WINS</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">
                {st.session_state.draw_score}
            </div>
            <div class="stat-label">DRAWS</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### HUMAN X vs AI O")

    st.info(f"Difficulty: {st.session_state.difficulty}")

    if st.session_state.game_over:

        if "You Won" in st.session_state.status:
            st.success(st.session_state.status)

        elif "Draw" in st.session_state.status:
            st.warning(st.session_state.status)

        else:
            st.error(st.session_state.status)

    else:

        st.info(st.session_state.status)

    # GAME BOARD

    st.markdown("### Your Game Board")

    for row in range(3):

        columns = st.columns(3)

        for col in range(3):

            index = row * 3 + col

            with columns[col]:

                symbol = st.session_state.board[index]

                if symbol == "X":
                    label = "X"

                elif symbol == "O":
                    label = "O"

                else:
                    label = " "

                if st.button(
                    label,
                    key=f"game_cell_{index}",
                    use_container_width=True,
                    disabled=(
                        st.session_state.game_over
                        or symbol != ""
                    )
                ):

                    save_undo_state()

                    # HUMAN MOVE

                    st.session_state.board[index] = "X"

                    play_sound("move")

                    if (
                        check_winner(st.session_state.board)
                        or is_draw(st.session_state.board)
                    ):

                        finish_game()

                    else:

                        # AI MOVE

                        ai_move, explanation, nodes = get_ai_move(
                            st.session_state.board.copy(),
                            st.session_state.difficulty
                        )

                        if ai_move is not None:

                            st.session_state.board[ai_move] = "O"

                            play_sound("ai")

                            st.session_state.ai_explanation = (
                                f"AI selected cell {ai_move + 1}. "
                                f"{explanation} "
                                f"Nodes evaluated: {nodes}."    
                            )

                        if (
                            check_winner(st.session_state.board)
                            or is_draw(st.session_state.board)
                        ):

                            finish_game()

                        else:

                            st.session_state.status = (
                                "Your turn! Select an empty cell."
                            )

                    st.rerun()

    st.markdown("---")

    # GAME CONTROLS

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "UNDO LAST TURN",
            use_container_width=True,
            disabled=not st.session_state.undo_stack
        ):

            undo_move()
            st.rerun()

    with col2:

        if st.button(
            "RESTART MATCH",
            use_container_width=True
        ):

            restart_game()
            st.rerun()

    st.markdown("### AI THINKING CENTER")

    st.info(st.session_state.ai_explanation)


# ==========================================
# AI CONTROL CENTER
# ==========================================

elif page == "AI Control Center":

    st.markdown("## AI CONTROL CENTER")

    st.write("Current AI difficulty:")

    st.success(st.session_state.difficulty)

    st.markdown("""
    **Easy:** Random moves.

    **Medium:** Checks winning and blocking opportunities.

    **Impossible:** Uses Minimax with Alpha-Beta Pruning.
    """)


# ==========================================
# PERFORMANCE DASHBOARD
# ==========================================

elif page == "Performance Dashboard":

    st.markdown("## 📊 PERFORMANCE DASHBOARD")

    player = st.session_state.player_score
    ai = st.session_state.ai_score
    draws = st.session_state.draw_score

    total = player + ai + draws

    st.markdown("---")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Matches", total)
    c2.metric("Your Wins", player)
    c3.metric("AI Wins", ai)
    c4.metric("Draws", draws)

    st.markdown("---")

    st.markdown("### Your Performance")

    if total > 0:

        win_percentage = (player / total) * 100
        ai_percentage = (ai / total) * 100
        draw_percentage = (draws / total) * 100

        st.write(
            f"**Your Win Rate: {win_percentage:.1f}%**"
        )

        st.progress(win_percentage / 100)

        st.write(
            f"**AI Win Rate: {ai_percentage:.1f}%**"
        )

        st.progress(ai_percentage / 100)

        st.write(
            f"**Draw Rate: {draw_percentage:.1f}%**"
        )

        st.progress(draw_percentage / 100)

        st.markdown("### Match Statistics Chart")

        st.bar_chart({
            "Matches": {
                "Your Wins": player,
                "AI Wins": ai,
                "Draws": draws
            }
        })

    else:

        st.info("Play some matches to view your performance!")

    st.markdown("---")

    st.markdown("### Performance Summary")

    if total == 0:
        st.write("No matches have been completed yet.")

    elif player > ai:
        st.success("Great performance! You are ahead of the AI.")

    elif ai > player:
        st.warning("The AI is ahead. Keep practising!")

    else:
        st.info("You and the AI are currently tied.")

# ==========================================
# GAME HISTORY
# ==========================================

elif page == "Game History":

    st.markdown("## 📜 GAME HISTORY")

    if st.session_state.history:

        st.dataframe(
            st.session_state.history,
            use_container_width=True,
            hide_index=True
        )

        # Prepare downloadable CSV
        output = StringIO()

        fieldnames = [
            "Match",
            "Result",
            "Difficulty",
            "Date"
        ]

        writer = csv.DictWriter(
            output,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(st.session_state.history)

        st.download_button(
            label="⬇️ Download Match History",
            data=output.getvalue(),
            file_name="smart_arena_game_history.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:

        st.info("No completed matches yet. Start playing!")
# ==========================================
# HOW AI WORKS
# ==========================================

elif page == "How AI Works":

    st.markdown("## HOW AI WORKS")

    st.write("""
    Smart Arena uses the Minimax algorithm.

    The AI explores possible future moves and
    selects the best possible move.

    **AI scoring:**

    +10 = AI wins

    0 = Draw

    -10 = Human wins

    Alpha-Beta Pruning reduces unnecessary
    calculations and makes decision-making faster.
    """)

    st.success(
        "Impossible mode is designed to be unbeatable!"
    )
