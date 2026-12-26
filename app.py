import json
import chess
from engine import YitexChessEngine
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="yenilmez-bot-yitex",
    page_icon="♟️",
    layout="centered",
)

# Tamamen siyah arka plan ve sade görünüm
st.markdown(
    """
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #000000 !important;
        color: #f5f5f5 !important;
    }
    .block-container {
        max-width: 620px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .start-title {
        text-align: center;
        font-size: 1.8rem;
        font-weight: 700;
        letter-spacing: 1px;
        margin-bottom: 1.5rem;
        color: #ffffff;
    }
    div.stButton > button {
        width: 100%;
        background-color: #141414;
        color: #ffffff;
        border: 1px solid #333333;
        border-radius: 10px;
        padding: 0.7rem 1rem;
        font-size: 1rem;
        font-weight: 600;
    }
    div.stButton > button:hover {
        background-color: #222222;
        border-color: #666666;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Oturum değişkenleri
if "started" not in st.session_state:
  st.session_state.started = False
if "player_color" not in st.session_state:
  st.session_state.player_color = "white"  # "white" veya "black"
if "board" not in st.session_state:
  st.session_state.board = chess.Board()
if "sound_event" not in st.session_state:
  st.session_state.sound_event = "none"  # move, capture, check, end, none
if "last_uci" not in st.session_state:
  st.session_state.last_uci = ""


def play_bot_if_needed(board: chess.Board, player_is_white: bool):
  bot_turn = (board.turn == chess.BLACK) if player_is_white else (
      board.turn == chess.WHITE
  )
  if not board.is_game_over() and bot_turn:
    bot = YitexChessEngine(skill_level=20, movetime=0.2)
    bot_move, _ = bot.get_best_move(board)
    if bot_move:
      is_capture = board.is_capture(bot_move)
      board.push(bot_move)
      st.session_state.last_uci = bot_move.uci()
      if board.is_game_over():
        st.session_state.sound_event = "end"
      elif board.is_check():
        st.session_state.sound_event = "check"
      elif is_capture:
        st.session_state.sound_event = "capture"
      else:
        st.session_state.sound_event = "move"


# 1) GİRİŞ EKRANI: Sadece renk seçimi ve "Oyuna Başla"
if not st.session_state.started:
  st.markdown(
      '<div class="start-title">yenilmez-bot-yitex</div>', unsafe_allow_html=True
  )

  chosen = st.radio(
      "Tarafını seç",
      options=["white", "black"],
      format_func=lambda x: "Beyaz" if x == "white" else "Siyah",
      horizontal=True,
      label_visibility="collapsed",
  )

  st.markdown("<br>", unsafe_allow_html=True)

  if st.button("Oyuna Başla"):
    st.session_state.player_color = chosen
    st.session_state.board = chess.Board()
    st.session_state.last_uci = ""
    st.session_state.sound_event = "move"
    st.session_state.started = True

    # Kullanıcı Siyah seçtiyse ilk hamleyi Beyaz olarak bot yapar
    if chosen == "black":
      play_bot_if_needed(st.session_state.board, player_is_white=False)
    st.rerun()

# 2) OYUN EKRANI: Odaklanmış siyah ekran ve dokunmatik tahta
else:
  board: chess.Board = st.session_state.board
  player_is_white = st.session_state.player_color == "white"
  user_turn = (board.turn == chess.WHITE) if player_is_white else (
      board.turn == chess.BLACK
  )

  # Yasal hamleleri kare bazında haritala (örn. {"e2": ["e4", "e3"]})
  legal_map: dict[str, list[str]] = {}
  if user_turn and not board.is_game_over():
    for m in board.legal_moves:
      src = chess.square_name(m.from_square)
      dst = chess.square_name(m.to_square)
      legal_map.setdefault(src, []).append(dst)

  # Tahtadaki taşları hazırla
  pieces: dict[str, str] = {}
  for sq in chess.SQUARES:
    piece = board.piece_at(sq)
    if piece:
      pieces[chess.square_name(sq)] = piece.symbol()

  # Kullanıcıdan gelen hamleyi URL query param üzerinden al
  clicked_uci = st.query_params.get("move", "")
  if clicked_uci and user_turn and not board.is_game_over():
    try:
      move = chess.Move.from_uci(clicked_uci.lower())
      # Terfi gerekiyorsa otomatik Vezir yap
      if (
          move not in board.legal_moves
          and chess.Move.from_uci(clicked_uci.lower() + "q")
          in board.legal_moves
      ):
        move = chess.Move.from_uci(clicked_uci.lower() + "q")

      if move in board.legal_moves:
        is_capture = board.is_capture(move)
        board.push(move)
        st.session_state.last_uci = move.uci()
        if board.is_game_over():
          st.session_state.sound_event = "end"
        elif board.is_check():
          st.session_state.sound_event = "check"
        elif is_capture:
          st.session_state.sound_event = "capture"
        else:
          st.session_state.sound_event = "move"

        play_bot_if_needed(board, player_is_white=player_is_white)
    finally:
      st.query_params.clear()
      st.rerun()
  elif clicked_uci:
    st.query_params.clear()

  # Dokunmatik tahta + hafif ses efektleri
  payload = json.dumps({
      "pieces": pieces,
      "legalMap": legal_map,
      "orientation": st.session_state.player_color,
      "lastMove": st.session_state.last_uci,
      "soundEvent": st.session_state.sound_event,
      "canMove": bool(user_turn and not board.is_game_over()),
      "isCheck": bool(board.is_check()),
      "gameOver": bool(board.is_game_over()),
      "result": board.result() if board.is_game_over() else "",
  })

  # Ses olayını tek sefer çaldıktan sonra sıfırla
  st.session_state.sound_event = "none"

  html_board = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
      * {{ box-sizing: border-box; user-select: none; -webkit-tap-highlight-color: transparent; }}
      html, body {{
        margin: 0;
        padding: 0;
        background: #000000;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-family: system-ui, -apple-system, sans-serif;
        color: #ffffff;
      }}
      .board {{
        width: min(92vw, 500px);
        height: min(92vw, 500px);
        display: grid;
        grid-template-columns: repeat(8, 1fr);
        grid-template-rows: repeat(8, 1fr);
        border: 2px solid #262626;
        border-radius: 8px;
        overflow: hidden;
      }}
      .sq {{
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: clamp(26px, 6.5vw, 48px);
        cursor: pointer;
      }}
      .light {{ background-color: #d8dee9; color: #111111; }}
      .dark  {{ background-color: #3b4252; color: #111111; }}
      .sq.last {{ outline: inset 3px solid rgba(94, 129, 172, 0.9); }}
      .sq.selected {{ background-color: #88c0d0 !important; }}
      .sq.target::after {{
        content: "";
        width: 28%;
        height: 28%;
        border-radius: 50%;
        background: rgba(16, 185, 129, 0.75);
      }}
      .status {{
        margin-top: 12px;
        font-size: 0.95rem;
        color: #b5b5b5;
        min-height: 22px;
      }}
    </style>
    </head>
    <body>
      <div id="board" class="board"></div>
      <div id="status" class="status"></div>

      <script>
        const state = {payload};
        const glyphs = {{
          "P": "♙", "N": "♘", "B": "♗", "R": "♖", "Q": "♕", "K": "♔",
          "p": "♟", "n": "♞", "b": "♝", "r": "♜", "q": "♛", "k": "♚"
        }};

        let audioCtx = null;
        function playSoftSound(type) {{
          if (!type || type === "none") return;
          try {{
            if (!audioCtx) {{
              audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            }}
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.connect(gain);
            gain.connect(audioCtx.destination);

            const now = audioCtx.currentTime;
            if (type === "capture") {{
              osc.type = "triangle";
              osc.frequency.setValueAtTime(240, now);
              osc.frequency.exponentialRampToValueAtTime(110, now + 0.09);
              gain.gain.setValueAtTime(0.08, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
              osc.start(now); osc.stop(now + 0.095);
            }} else if (type === "check") {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(520, now);
              osc.frequency.setValueAtTime(660, now + 0.06);
              gain.gain.setValueAtTime(0.07, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
              osc.start(now); osc.stop(now + 0.145);
            }} else if (type === "end") {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(440, now);
              osc.frequency.setValueAtTime(330, now + 0.12);
              gain.gain.setValueAtTime(0.07, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
              osc.start(now); osc.stop(now + 0.26);
            }} else {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(360, now);
              gain.gain.setValueAtTime(0.05, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
              osc.start(now); osc.stop(now + 0.06);
            }}
          }} catch (e) {{}}
        }}

        let selectedSq = null;
        let validTargets = [];

        function getSquaresOrder() {{
          const files = ["a","b","c","d","e","f","g","h"];
          const ranks = state.orientation === "white"
            ? ["8","7","6","5","4","3","2","1"]
            : ["1","2","3","4","5","6","7","8"];
          const orderedFiles = state.orientation === "white" ? files : [...files].reverse();
          const list = [];
          for (let r = 0; r < 8; r++) {{
            for (let f = 0; f < 8; f++) {{
              const sq = orderedFiles[f] + ranks[r];
              const isLight = (r + f) % 2 === 0;
              list.push({{ sq, isLight }});
            }}
          }}
          return list;
        }}

        function sendMove(uci) {{
          playSoftSound("move");
          const url = new URL(window.parent.location.href);
          url.searchParams.set("move", uci);
          window.parent.location.href = url.toString();
        }}

        function handleSquareTap(sq) {{
          if (!state.canMove) return;

          if (selectedSq && validTargets.includes(sq)) {{
            const uci = selectedSq + sq;
            selectedSq = null;
            validTargets = [];
            sendMove(uci);
            return;
          }}

          if (state.legalMap[sq] && state.legalMap[sq].length > 0) {{
            selectedSq = sq;
            validTargets = state.legalMap[sq];
            playSoftSound("move");
            render();
          }} else {{
            selectedSq = null;
            validTargets = [];
            render();
          }}
        }}

        function render() {{
          const boardEl = document.getElementById("board");
          boardEl.innerHTML = "";
          const squares = getSquaresOrder();
          const lastFrom = state.lastMove ? state.lastMove.slice(0, 2) : "";
          const lastTo = state.lastMove ? state.lastMove.slice(2, 4) : "";

          for (const item of squares) {{
            const div = document.createElement("div");
            div.className = "sq " + (item.isLight ? "light" : "dark");
            if (item.sq === lastFrom || item.sq === lastTo) div.classList.add("last");
            if (item.sq === selectedSq) div.classList.add("selected");
            if (validTargets.includes(item.sq)) div.classList.add("target");

            const p = state.pieces[item.sq];
            if (p) div.textContent = glyphs[p] || "";

            div.addEventListener("click", () => handleSquareTap(item.sq));
            boardEl.appendChild(div);
          }}

          const statusEl = document.getElementById("status");
          if (state.gameOver) {{
            statusEl.textContent = "Oyun bitti: " + state.result;
          }} else if (state.isCheck) {{
            statusEl.textContent = "Şah!";
          }} else if (!state.canMove) {{
            statusEl.textContent = "Hamle hazırlanıyor...";
          }} else {{
            statusEl.textContent = "";
          }}
        }}

        render();
        window.addEventListener("load", () => playSoftSound(state.soundEvent), {{ once: true }});
      </script>
    </body>
    </html>
    """

  components.html(html_board, height=560, scrolling=False)

  if st.button("Yeni Oyun"):
    st.session_state.started = False
    st.session_state.board = chess.Board()
    st.session_state.last_uci = ""
    st.session_state.sound_event = "none"
    st.rerun()
