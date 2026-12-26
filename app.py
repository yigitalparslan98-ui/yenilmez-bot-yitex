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
        background-color: #0b0d11 !important;
        color: #e2e8f0 !important;
    }
    .block-container {
        max-width: 520px;
        padding-top: 1.1rem;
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
        color: #f1f5f9;
        margin-bottom: 0.35rem;
    }
    .start-sub {
        font-size: 0.88rem;
        color: #8b95a5;
        letter-spacing: 0.6px;
    }
    div.stButton > button {
        width: 100%;
        background-color: #141821;
        color: #e2e8f0;
        border: 1px solid #283042;
        border-radius: 10px;
        padding: 0.58rem 0.85rem;
        font-weight: 600;
    }
    div.stButton > button:hover {
        background-color: #1c2230;
        border-color: #64748b;
    }
    div[data-testid="stPopover"] > button {
        width: 44px !important;
        height: 44px !important;
        padding: 0 !important;
        font-size: 1.2rem !important;
        border-radius: 10px !important;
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
if "bot_error" not in st.session_state:
  st.session_state.bot_error = ""


def play_bot_move(board: chess.Board, player_is_white: bool):
  st.session_state.bot_error = ""
  bot_turn = (board.turn == chess.BLACK) if player_is_white else (
      board.turn == chess.WHITE
  )
  if board.is_game_over() or not bot_turn:
    return

  try:
    bot = YitexChessEngine(skill_level=20, movetime=0.15)
    bot_move, _ = bot.get_best_move(board)
    if bot_move and bot_move in board.legal_moves:
      is_cap = board.is_capture(bot_move)
      board.push(bot_move)
      st.session_state.last_uci = bot_move.uci()
      if board.is_game_over():
        st.session_state.sound_event = "end"
      elif board.is_check():
        st.session_state.sound_event = "check"
      elif is_cap:
        st.session_state.sound_event = "capture"
      else:
        st.session_state.sound_event = "move"
  except Exception as exc:
    st.session_state.bot_error = f"Stockfish bağlantı hatası: {exc}"


def build_legal_moves_data(
    board: chess.Board, player_is_white: bool
) -> dict[str, list[str]]:
  user_turn = (board.turn == chess.WHITE) if player_is_white else (
      board.turn == chess.BLACK
  )
  legals: dict[str, list[str]] = {}
  if board.is_game_over() or not user_turn:
    return legals
  for m in board.legal_moves:
    src = chess.square_name(m.from_square)
    uci_str = m.uci()
    if uci_str not in legals.get(src, []):
      legals.setdefault(src, []).append(uci_str)
  return legals


def get_end_banner(
    board: chess.Board, player_is_white: bool
) -> tuple[str, str]:
  outcome = board.outcome()
  res = board.result()
  if outcome is None or outcome.winner is None:
    return "Berabere", f"Sonuç: {res}"
  won = (outcome.winner == chess.WHITE) if player_is_white else (
      outcome.winner == chess.BLACK
  )
  if won:
    return "Kazandın!", f"Sonuç: {res}"
  return "Yenildin", f"YITEX oyunu kazandı • Sonuç: {res}"


def reset_to_start():
  st.session_state.started = False
  st.session_state.board = chess.Board()
  st.session_state.last_uci = ""
  st.session_state.bot_error = ""
  st.session_state.sound_event = "none"


# 1) GİRİŞ EKRANI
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
    st.session_state.bot_error = ""
    st.session_state.sound_event = "move"
    st.session_state.started = True

    if st.session_state.player_color == "black":
      play_bot_move(st.session_state.board, player_is_white=False)
    st.rerun()

# 2) OYUN EKRANI
else:
  # Sağ üst açılıp kapanan üç çizgi menü
  top_left, top_right = st.columns([8, 1])
  with top_right:
    with st.popover("☰"):
      if st.button("Yeni Oyun", key="menu_new_game", use_container_width=True):
        reset_to_start()
        st.rerun()
      if st.button(
          "Taraf Değiştir", key="menu_swap_side", use_container_width=True
      ):
        st.session_state.player_color = (
            "black" if st.session_state.player_color == "white" else "white"
        )
        st.session_state.board = chess.Board()
        st.session_state.last_uci = ""
        st.session_state.bot_error = ""
        st.session_state.sound_event = "move"
        if st.session_state.player_color == "black":
          play_bot_move(st.session_state.board, player_is_white=False)
        st.rerun()

  board: chess.Board = st.session_state.board
  player_is_white = st.session_state.player_color == "white"
  user_turn = (board.turn == chess.WHITE) if player_is_white else (
      board.turn == chess.BLACK
  )

  q_move = st.query_params.get("move", "")
  if q_move and user_turn and not board.is_game_over():
    try:
      mv = chess.Move.from_uci(q_move.strip().lower())
      if mv in board.legal_moves:
        is_cap = board.is_capture(mv)
        board.push(mv)
        st.session_state.last_uci = mv.uci()
        if board.is_game_over():
          st.session_state.sound_event = "end"
        elif board.is_check():
          st.session_state.sound_event = "check"
        elif is_cap:
          st.session_state.sound_event = "capture"
        else:
          st.session_state.sound_event = "move"
        play_bot_move(board, player_is_white=player_is_white)
    except ValueError:
      pass
    finally:
      st.query_params.clear()
      st.rerun()
  elif q_move:
    st.query_params.clear()

  if st.session_state.bot_error:
    st.error(st.session_state.bot_error)

  pieces: dict[str, str] = {}
  for sq in chess.SQUARES:
    p = board.piece_at(sq)
    if p:
      pieces[chess.square_name(sq)] = p.symbol()

  end_title, end_sub = (
      get_end_banner(board, player_is_white=player_is_white)
      if board.is_game_over()
      else ("", "")
  )

  payload = {
      "pieces": pieces,
      "legalMovesByFrom": build_legal_moves_data(board, player_is_white),
      "orientation": st.session_state.player_color,
      "lastMove": st.session_state.last_uci,
      "soundEvent": st.session_state.sound_event,
      "gameOver": board.is_game_over(),
      "endTitle": end_title,
      "endSub": end_sub,
      "isCheck": board.is_check(),
      "userTurn": bool(user_turn and not board.is_game_over()),
  }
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
        background: #0b0d11;
        color: #e2e8f0;
        font-family: system-ui, -apple-system, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
      }}
      .status {{
        font-size: 0.95rem;
        color: #cbd5e1;
        margin-bottom: 10px;
        min-height: 22px;
        text-align: center;
      }}
      .board-wrap {{
        position: relative;
        width: min(92vw, 448px);
        height: min(92vw, 448px);
        aspect-ratio: 1 / 1;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #283042;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.75);
      }}
      .board {{
        width: 100%;
        height: 100%;
        display: grid;
        grid-template-columns: repeat(8, minmax(0, 1fr));
        grid-template-rows: repeat(8, minmax(0, 1fr));
      }}
      .sq {{
        width: 100%;
        height: 100%;
        aspect-ratio: 1 / 1;
        overflow: hidden;
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
      }}
      .light {{ background-color: #d6dbe2; }}
      .dark  {{ background-color: #4f5b6b; }}
      .sq.last-from {{ background-color: rgba(125, 211, 252, 0.35); }}
      .sq.last-to   {{ background-color: rgba(56, 189, 248, 0.48); }}
      .sq.selected {{ background-color: rgba(125, 211, 252, 0.68) !important; }}
      .sq.dot::after {{
        content: "";
        position: absolute;
        width: 28%;
        height: 28%;
        border-radius: 50%;
        background: rgba(15, 23, 42, 0.45);
        z-index: 3;
        pointer-events: none;
      }}
      .sq.dot.has-enemy::after {{
        width: 82%;
        height: 82%;
        background: transparent;
        border: 4px solid rgba(15, 23, 42, 0.45);
        border-radius: 50%;
      }}
      .piece-svg {{
        width: 84%;
        height: 84%;
        z-index: 2;
        pointer-events: none;
        filter: drop-shadow(0 2px 2px rgba(0, 0, 0, 0.35));
      }}
      .promo-bar {{
        margin-top: 12px;
        display: none;
        gap: 8px;
        width: min(92vw, 448px);
        justify-content: center;
      }}
      .promo-bar.show {{
        display: flex;
      }}
      .promo-btn {{
        flex: 1;
        background: #141821;
        color: #f1f5f9;
        border: 1px solid #334155;
        border-radius: 9px;
        padding: 8px 6px;
        font-size: 0.9rem;
        font-weight: 600;
        cursor: pointer;
      }}
      .promo-btn:hover {{
        background: #1e2534;
        border-color: #94a3b8;
      }}
      .end-box {{
        margin-top: 12px;
        width: min(92vw, 448px);
        background: #12161f;
        border: 1px solid #283042;
        border-radius: 12px;
        padding: 14px;
        text-align: center;
        display: none;
      }}
      .end-box.show {{
        display: block;
      }}
      .end-title {{
        font-size: 1.35rem;
        font-weight: 700;
        color: #f8fafc;
        margin-bottom: 4px;
      }}
      .end-sub {{
        font-size: 0.88rem;
        color: #94a3b8;
      }}
    </style>
    </head>
    <body>
      <div id="status" class="status"></div>
      <div class="board-wrap">
        <div id="board" class="board"></div>
      </div>

      <div id="promoBar" class="promo-bar">
        <button class="promo-btn" onclick="choosePromo('q')">♛ Vezir</button>
        <button class="promo-btn" onclick="choosePromo('r')">♜ Kale</button>
        <button class="promo-btn" onclick="choosePromo('b')">♝ Fil</button>
        <button class="promo-btn" onclick="choosePromo('n')">♞ At</button>
      </div>

      <div id="endBox" class="end-box">
        <div id="endTitle" class="end-title"></div>
        <div id="endSub" class="end-sub"></div>
      </div>

      <script>
        const state = {json.dumps(payload)};
        let selectedSq = null;
        let targetMap = {{}};
        let pendingPromoMoves = null;
        let audioCtx = null;

        function pieceSvg(sym) {{
          const isWhite = sym === sym.toUpperCase();
          const fill = isWhite ? "#f8fafc" : "#1e293b";
          const stroke = isWhite ? "#334155" : "#0f172a";
          const accent = isWhite ? "#cbd5e1" : "#475569";
          const t = sym.toLowerCase();

          if (t === "p") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <circle cx="22.5" cy="13.5" r="6" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.1"/>
              <path d="M13 36 C14 27, 17.5 22, 22.5 22 C27.5 22, 31 27, 32 36 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.1" stroke-linejoin="round"/>
              <rect x="10" y="35.5" width="25" height="4" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          if (t === "r") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <path d="M12 11 H16 V15 H20.5 V11 H24.5 V15 H29 V11 H33 V19 L29.5 22 V35 H15.5 V22 L12 19 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.1" stroke-linejoin="round"/>
              <rect x="10" y="35" width="25" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          if (t === "n") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <path d="M14 35 C14 25, 17 19, 23 15 L20 10 L26 9 C32 10, 35 16, 33 23 C31.5 27, 28 29, 28 35 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.1" stroke-linejoin="round"/>
              <circle cx="25" cy="14" r="1.6" fill="${{stroke}}"/>
              <rect x="11" y="35" width="23" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          if (t === "b") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <path d="M22.5 8 C17 14, 14 20, 15.5 27 C16.5 31, 18 33, 17 35 H28 C27 33, 28.5 31, 29.5 27 C31 20, 28 14, 22.5 8 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.1" stroke-linejoin="round"/>
              <circle cx="22.5" cy="7.5" r="2.1" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.8"/>
              <line x1="19" y1="21" x2="26" y2="21" stroke="${{stroke}}" stroke-width="2" stroke-linecap="round"/>
              <rect x="11" y="35" width="23" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          if (t === "q") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <path d="M11 15 L16 25 L22.5 12 L29 25 L34 15 L31 35 H14 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.1" stroke-linejoin="round"/>
              <circle cx="11" cy="13.5" r="2" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.6"/>
              <circle cx="22.5" cy="10.5" r="2.2" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.6"/>
              <circle cx="34" cy="13.5" r="2" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.6"/>
              <rect x="11" y="35" width="23" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          return `<svg class="piece-svg" viewBox="0 0 45 45">
            <line x1="22.5" y1="6" x2="22.5" y2="14" stroke="${{stroke}}" stroke-width="2.4" stroke-linecap="round"/>
            <line x1="18.5" y1="10" x2="26.5" y2="10" stroke="${{stroke}}" stroke-width="2.4" stroke-linecap="round"/>
            <path d="M14 35 C12 27, 13 18, 22.5 16 C32 18, 33 27, 31 35 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.1" stroke-linejoin="round"/>
            <rect x="11" y="35" width="23" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
          </svg>`;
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
              osc.frequency.exponentialRampToValueAtTime(115, now + 0.09);
              gain.gain.setValueAtTime(0.06, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
              osc.start(now); osc.stop(now + 0.095);
            }} else if (ev === "check") {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(500, now);
              osc.frequency.setValueAtTime(640, now + 0.06);
              gain.gain.setValueAtTime(0.05, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
              osc.start(now); osc.stop(now + 0.145);
            }} else if (ev === "end") {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(420, now);
              osc.frequency.setValueAtTime(310, now + 0.14);
              gain.gain.setValueAtTime(0.05, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
              osc.start(now); osc.stop(now + 0.26);
            }} else {{
              osc.type = "sine";
              osc.frequency.setValueAtTime(360, now);
              gain.gain.setValueAtTime(0.04, now);
              gain.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
              osc.start(now); osc.stop(now + 0.06);
            }}
          }} catch (e) {{}}
        }}

        function isEnemy(sym) {{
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

        function choosePromo(pieceCode) {{
          if (!pendingPromoMoves) return;
          const chosen = pendingPromoMoves.find(u => u.endsWith(pieceCode)) || pendingPromoMoves[0];
          pendingPromoMoves = null;
          document.getElementById("promoBar").classList.remove("show");
          finalizeMove(chosen);
        }}

        function finalizeMove(uci) {{
          const src = uci.slice(0, 2);
          const dst = uci.slice(2, 4);
          const movingPiece = state.pieces[src];
          const captured = Boolean(state.pieces[dst]);
          delete state.pieces[src];
          state.pieces[dst] = movingPiece;
          state.lastMove = uci;
          selectedSq = null;
          targetMap = {{}};
          state.userTurn = false;
          playSound(captured ? "capture" : "move");
          render("YITEX düşünüyor...");

          try {{
            const url = new URL(window.parent.location.href);
            url.searchParams.set("move", uci);
            window.parent.location.replace(url.toString());
          }} catch (e) {{
            window.location.href = "?move=" + encodeURIComponent(uci);
          }}
        }}

        function onTap(sq) {{
          if (!state.userTurn || state.gameOver || pendingPromoMoves) return;

          if (selectedSq && targetMap[sq]) {{
            const uciList = targetMap[sq];
            const hasPromo = uciList.some(u => u.length === 5);
            if (hasPromo) {{
              pendingPromoMoves = uciList;
              document.getElementById("promoBar").classList.add("show");
              document.getElementById("status").textContent = "Piyon terfisi — hangi taşa dönüşsün?";
              return;
            }}
            finalizeMove(uciList[0]);
            return;
          }}

          const list = state.legalMovesByFrom[sq] || [];
          if (list.length > 0) {{
            selectedSq = sq;
            targetMap = {{}};
            for (const u of list) {{
              const dst = u.slice(2, 4);
              if (!targetMap[dst]) targetMap[dst] = [];
              targetMap[dst].push(u);
            }}
            playSound("move");
            render("");
          }} else {{
            selectedSq = null;
            targetMap = {{}};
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
            if (targetMap[item.sq]) {{
              div.classList.add("dot");
              if (isEnemy(pSym)) div.classList.add("has-enemy");
            }}

            if (pSym) {{
              div.innerHTML = pieceSvg(pSym);
            }}

            div.addEventListener("click", () => onTap(item.sq));
            boardEl.appendChild(div);
          }}

          const statusEl = document.getElementById("status");
          if (overrideStatus) {{
            statusEl.textContent = overrideStatus;
          }} else if (state.gameOver) {{
            statusEl.textContent = "";
          }} else if (state.isCheck) {{
            statusEl.textContent = state.userTurn ? "Şah! • Sıra sende" : "Şah! • YITEX düşünüyor...";
          }} else {{
            statusEl.textContent = state.userTurn ? "Sıra sende" : "YITEX hamle yapıyor...";
          }}

          const endBox = document.getElementById("endBox");
          if (state.gameOver) {{
            document.getElementById("endTitle").textContent = state.endTitle;
            document.getElementById("endSub").textContent = state.endSub;
            endBox.classList.add("show");
          }} else {{
            endBox.classList.remove("show");
          }}
        }}

        render("");
        playSound(state.soundEvent);
      </script>
    </body>
    </html>
    """

  components.html(html_board, height=560, scrolling=False)
