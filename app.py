import json
import chess
from engine import YitexChessEngine
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="yenilmez-bot-yitex",
    page_icon="♔",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #000000 !important;
        color: #f1f5f9 !important;
    }
    .block-container {
        max-width: 560px;
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }
    .start-hero {
        text-align: center;
        margin-top: 1.6rem;
        margin-bottom: 1.8rem;
    }
    .start-title {
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: 2px;
        color: #ffffff;
        margin-bottom: 0.35rem;
    }
    .start-sub {
        font-size: 0.88rem;
        color: #71717a;
        letter-spacing: 0.6px;
    }
    div.stButton > button {
        width: 100%;
        background-color: #111318;
        color: #f8fafc;
        border: 1px solid #272b36;
        border-radius: 10px;
        padding: 0.65rem 1rem;
        font-weight: 600;
    }
    div.stButton > button:hover {
        background-color: #1a1e28;
        border-color: #64748b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "started" not in st.session_state:
  st.session_state.started = False
if "player_color" not in st.session_state:
  st.session_state.player_color = "white"
if "board" not in st.session_state:
  st.session_state.board = chess.Board()
if "last_uci" not in st.session_state:
  st.session_state.last_uci = ""
if "sound_event" not in st.session_state:
  st.session_state.sound_event = "none"


def get_bot_reply(fen_str: str, player_is_white: bool) -> dict:
  temp_board = chess.Board(fen_str)
  bot_turn = (temp_board.turn == chess.BLACK) if player_is_white else (
      temp_board.turn == chess.WHITE
  )
  if temp_board.is_game_over() or not bot_turn:
    return {
        "fen": temp_board.fen(),
        "lastMove": "",
        "sound": "end" if temp_board.is_game_over() else "none",
        "gameOver": temp_board.is_game_over(),
        "result": temp_board.result() if temp_board.is_game_over() else "",
        "isCheck": temp_board.is_check(),
    }

  bot = YitexChessEngine(skill_level=20, movetime=0.2)
  bot_move, _ = bot.get_best_move(temp_board)
  if bot_move and bot_move in temp_board.legal_moves:
    is_cap = temp_board.is_capture(bot_move)
    temp_board.push(bot_move)
    if temp_board.is_game_over():
      snd = "end"
    elif temp_board.is_check():
      snd = "check"
    elif is_cap:
      snd = "capture"
    else:
      snd = "move"

    return {
        "fen": temp_board.fen(),
        "lastMove": bot_move.uci(),
        "sound": snd,
        "gameOver": temp_board.is_game_over(),
        "result": temp_board.result() if temp_board.is_game_over() else "",
        "isCheck": temp_board.is_check(),
    }

  return {
      "fen": temp_board.fen(),
      "lastMove": "",
      "sound": "none",
      "gameOver": temp_board.is_game_over(),
      "result": temp_board.result() if temp_board.is_game_over() else "",
      "isCheck": temp_board.is_check(),
  }


if not st.session_state.started:
  st.markdown(
      """
      <div class="start-hero">
        <div class="start-title">yenilmez-bot-yitex</div>
        <div class="start-sub">TARAFINI SEÇ VE BAŞLA</div>
      </div>
      """,
      unsafe_allow_html=True,
  )

  c1, c2 = st.columns(2)
  with c1:
    if st.button("♔  Beyaz", use_container_width=True):
      st.session_state.player_color = "white"
      st.rerun()
  with c2:
    if st.button("♚  Siyah", use_container_width=True):
      st.session_state.player_color = "black"
      st.rerun()

  secili = "♔ Beyaz" if st.session_state.player_color == "white" else "♚ Siyah"
  st.markdown(
      f'<div style="text-align:center;color:#cbd5e1;margin:0.8rem 0 1rem 0;">Seçili Taraf: <b>{secili}</b></div>',
      unsafe_allow_html=True,
  )

  if st.button("Oyuna Başla", use_container_width=True):
    st.session_state.board = chess.Board()
    st.session_state.last_uci = ""
    st.session_state.sound_event = "move"
    st.session_state.started = True

    if st.session_state.player_color == "black":
      bot = YitexChessEngine(skill_level=20, movetime=0.2)
      bot_move, _ = bot.get_best_move(st.session_state.board)
      if bot_move:
        st.session_state.board.push(bot_move)
        st.session_state.last_uci = bot_move.uci()
    st.rerun()

else:
  board: chess.Board = st.session_state.board
  player_is_white = st.session_state.player_color == "white"
  user_turn = (board.turn == chess.WHITE) if player_is_white else (
      board.turn == chess.BLACK
  )

  # Her yasal hamle için bot yanıtını haritala
  move_table: dict[str, dict] = {}
  if user_turn and not board.is_game_over():
    for m in board.legal_moves:
      promo = (
          chess.Move(m.from_square, m.to_square, promotion=chess.QUEEN)
          if m.promotion is not None and m.promotion != chess.QUEEN
          else m
      )
      if promo not in board.legal_moves:
        promo = m
      b_next = board.copy()
      b_next.push(promo)
      u_cap = board.is_capture(promo)
      u_snd = (
          "end"
          if b_next.is_game_over()
          else ("check" if b_next.is_check() else ("capture" if u_cap else "move"))
      )
      move_table[promo.uci()[:4]] = {
          "userUci": promo.uci(),
          "userSound": u_snd,
          "afterUserFen": b_next.fen(),
          "bot": get_bot_reply(b_next.fen(), player_is_white=player_is_white),
      }

  pieces: dict[str, str] = {}
  for sq in chess.SQUARES:
    p = board.piece_at(sq)
    if p:
      pieces[chess.square_name(sq)] = p.symbol()

  state_payload = {
      "pieces": pieces,
      "moveTable": move_table,
      "orientation": st.session_state.player_color,
      "lastMove": st.session_state.last_uci,
      "soundEvent": st.session_state.sound_event,
      "gameOver": board.is_game_over(),
      "result": board.result() if board.is_game_over() else "",
      "isCheck": board.is_check(),
      "canMove": bool(user_turn and not board.is_game_over()),
  }
  st.session_state.sound_event = "none"

  html_app = f"""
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
        color: #f8fafc;
        font-family: system-ui, -apple-system, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
      }}
      .board {{
        width: min(92vw, 480px);
        height: min(92vw, 480px);
        display: grid;
        grid-template-columns: repeat(8, 1fr);
        grid-template-rows: repeat(8, 1fr);
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.92);
      }}
      .sq {{
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
      }}
      .light {{ background-color: #ebecd0; }}
      .dark  {{ background-color: #779556; }}
      .sq.last-from {{ background-color: rgba(245, 246, 130, 0.55); }}
      .sq.last-to   {{ background-color: rgba(185, 202, 67, 0.72); }}
      .sq.selected {{ background-color: rgba(185, 202, 67, 0.85) !important; }}
      .sq.dot::after {{
        content: "";
        position: absolute;
        width: 30%;
        height: 30%;
        border-radius: 50%;
        background: rgba(20, 20, 20, 0.28);
        z-index: 3;
        pointer-events: none;
      }}
      .sq.dot.has-enemy::after {{
        width: 82%;
        height: 82%;
        background: transparent;
        border: 5px solid rgba(20, 20, 20, 0.28);
        border-radius: 50%;
      }}
      .piece-img {{
        width: 88%;
        height: 88%;
        object-fit: contain;
        z-index: 2;
        pointer-events: none;
        filter: drop-shadow(0 2px 2px rgba(0,0,0,0.25));
      }}
      .status {{
        margin-top: 12px;
        font-size: 0.95rem;
        color: #d4d4d8;
        min-height: 22px;
        text-align: center;
      }}
    </style>
    </head>
    <body>
      <div id="board" class="board"></div>
      <div id="status" class="status"></div>

      <script>
        let state = {json.dumps(state_payload)};
        let selectedSq = null;
        let targets = [];
        let audioCtx = null;

        // Satranç sitelerinde kullanılan klasik taş görselleri (Lichess cburnett SVG)
        const PIECE_URLS = {{
          "wP": "https://lichess1.org/assets/piece/cburnett/wP.svg",
          "wN": "https://lichess1.org/assets/piece/cburnett/wN.svg",
          "wB": "https://lichess1.org/assets/piece/cburnett/wB.svg",
          "wR": "https://lichess1.org/assets/piece/cburnett/wR.svg",
          "wQ": "https://lichess1.org/assets/piece/cburnett/wQ.svg",
          "wK": "https://lichess1.org/assets/piece/cburnett/wK.svg",
          "bP": "https://lichess1.org/assets/piece/cburnett/bP.svg",
          "bN": "https://lichess1.org/assets/piece/cburnett/bN.svg",
          "bB": "https://lichess1.org/assets/piece/cburnett/bB.svg",
          "bR": "https://lichess1.org/assets/piece/cburnett/bR.svg",
          "bQ": "https://lichess1.org/assets/piece/cburnett/bQ.svg",
          "bK": "https://lichess1.org/assets/piece/cburnett/bK.svg"
        }};

        function symToKey(sym) {{
          if (!sym) return null;
          const color = sym === sym.toUpperCase() ? "w" : "b";
          return color + sym.toUpperCase();
        }}

        function playSound(ev) {{
          if (!ev || ev === "none") return;
          try {{
            if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            const now = audioCtx.currentTime;

            if (ev === "capture") {{
              osc.type = "triangle";
              osc.frequency.setValueAtTime(240, now);
              osc.frequency.exponentialRampToValueAtTime(110, now + 0.09);
              gain.gain.setValueAtTime(0.08, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
              osc.start(now); osc.stop(now + 0.095);
            }} else if (ev === "check") {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(520, now);
              osc.frequency.setValueAtTime(680, now + 0.06);
              gain.gain.setValueAtTime(0.07, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
              osc.start(now); osc.stop(now + 0.145);
            }} else if (ev === "end") {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(440, now);
              osc.frequency.setValueAtTime(310, now + 0.14);
              gain.gain.setValueAtTime(0.07, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
              osc.start(now); osc.stop(now + 0.26);
            }} else {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(370, now);
              gain.gain.setValueAtTime(0.05, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
              osc.start(now); osc.stop(now + 0.06);
            }}
          }} catch (e) {{}}
        }}

        function fenToPieces(fen) {{
          const rows = fen.split(" ")[0].split("/");
          const files = ["a","b","c","d","e","f","g","h"];
          const pMap = {{}};
          for (let r = 0; r < 8; r++) {{
            let fIdx = 0;
            for (const ch of rows[r]) {{
              if (/[1-8]/.test(ch)) {{
                fIdx += parseInt(ch, 10);
              }} else {{
                pMap[files[fIdx] + (8 - r)] = ch;
                fIdx += 1;
              }}
            }}
          }}
          return pMap;
        }}

        function getTargetsForSquare(sq) {{
          const list = [];
          for (const k of Object.keys(state.moveTable || {{}})) {{
            if (k.slice(0, 2) === sq) {{
              list.push(k.slice(2, 4));
            }}
          }}
          return list;
        }}

        function isEnemyPiece(sym) {{
          if (!sym) return false;
          if (state.orientation === "white") return sym === sym.toLowerCase();
          return sym === sym.toUpperCase();
        }}

        function getSquares() {{
          const files = ["a","b","c","d","e","f","g","h"];
          const ranks = state.orientation === "white"
            ? ["8","7","6","5","4","3","2","1"]
            : ["1","2","3","4","5","6","7","8"];
          const fList = state.orientation === "white" ? files : [...files].reverse();
          const out = [];
          for (let r = 0; r < 8; r++) {{
            for (let f = 0; f < 8; f++) {{
              out.push({{ sq: fList[f] + ranks[r], isLight: (r + f) % 2 === 0 }});
            }}
          }}
          return out;
        }}

        function onTap(sq) {{
          if (!state.canMove || state.gameOver) return;

          if (selectedSq && targets.includes(sq)) {{
            const key = selectedSq + sq;
            const entry = state.moveTable[key];
            if (entry) {{
              state.canMove = false;
              state.pieces = fenToPieces(entry.afterUserFen);
              state.lastMove = entry.userUci;
              selectedSq = null;
              targets = [];
              playSound(entry.userSound);
              render("YITEX düşünüyor...");

              setTimeout(() => {{
                const bot = entry.bot;
                if (bot && bot.fen) {{
                  state.pieces = fenToPieces(bot.fen);
                  state.lastMove = bot.lastMove || entry.userUci;
                  state.gameOver = Boolean(bot.gameOver);
                  state.result = bot.result || "";
                  state.isCheck = Boolean(bot.isCheck);
                  playSound(bot.sound);
                }}
                render("");
              }}, 220);
              return;
            }}
          }}

          const nextTargets = getTargetsForSquare(sq);
          if (nextTargets.length > 0) {{
            selectedSq = sq;
            targets = nextTargets;
            playSound("move");
            render("");
          }} else {{
            selectedSq = null;
            targets = [];
            render("");
          }}
        }}

        function render(overrideStatus) {{
          const boardEl = document.getElementById("board");
          boardEl.innerHTML = "";
          const squares = getSquares();
          const lastFrom = state.lastMove ? state.lastMove.slice(0, 2) : "";
          const lastTo = state.lastMove ? state.lastMove.slice(2, 4) : "";

          for (const item of squares) {{
            const div = document.createElement("div");
            div.className = "sq " + (item.isLight ? "light" : "dark");
            if (item.sq === lastFrom) div.classList.add("last-from");
            if (item.sq === lastTo) div.classList.add("last-to");
            if (item.sq === selectedSq) div.classList.add("selected");

            const pSym = state.pieces[item.sq];
            if (targets.includes(item.sq)) {{
              div.classList.add("dot");
              if (isEnemyPiece(pSym)) div.classList.add("has-enemy");
            }}

            const pKey = symToKey(pSym);
            if (pKey && PIECE_URLS[pKey]) {{
              const img = document.createElement("img");
              img.className = "piece-img";
              img.src = PIECE_URLS[pKey];
              img.alt = pSym;
              div.appendChild(img);
            }}

            div.addEventListener("click", () => onTap(item.sq));
            boardEl.appendChild(div);
          }}

          const statusEl = document.getElementById("status");
          if (overrideStatus) {{
            statusEl.textContent = overrideStatus;
          }} else if (state.gameOver) {{
            statusEl.textContent = "Oyun bitti • Sonuç: " + state.result;
          }} else if (state.isCheck) {{
            statusEl.textContent = "Şah!";
          }} else {{
            statusEl.textContent = "";
          }}
        }}

        render("");
        playSound(state.soundEvent);
      </script>
    </body>
    </html>
    """

  components.html(html_app, height=540, scrolling=False)

  if st.button("Yeni Oyun", use_container_width=True):
    st.session_state.started = False
    st.session_state.board = chess.Board()
    st.session_state.last_uci = ""
    st.session_state.sound_event = "none"
    st.rerun()
