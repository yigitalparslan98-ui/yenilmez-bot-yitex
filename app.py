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
        padding-top: 1.5rem;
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


def get_bot_reply_for_fen(fen_str: str, player_is_white: bool):
  """Verilen FEN pozisyonundan sonra botun hamlesini hesaplar ve güncel FEN + ses olayını döner."""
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

  bot = YitexChessEngine(skill_level=20, movetime=0.25)
  bot_move, _ = bot.get_best_move(temp_board)
  if bot_move:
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


def build_legal_map(board: chess.Board, player_is_white: bool) -> dict[str, list[str]]:
  user_turn = (board.turn == chess.WHITE) if player_is_white else (
      board.turn == chess.BLACK
  )
  legal_map: dict[str, list[str]] = {}
  if board.is_game_over() or not user_turn:
    return legal_map
  for m in board.legal_moves:
    src = chess.square_name(m.from_square)
    dst = chess.square_name(m.to_square)
    if dst not in legal_map.get(src, []):
      legal_map.setdefault(src, []).append(dst)
  return legal_map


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
      bot = YitexChessEngine(skill_level=20, movetime=0.25)
      bot_move, _ = bot.get_best_move(st.session_state.board)
      if bot_move:
        st.session_state.board.push(bot_move)
        st.session_state.last_uci = bot_move.uci()
    st.rerun()

else:
  board: chess.Board = st.session_state.board
  player_is_white = st.session_state.player_color == "white"

  # Mevcut pozisyondan sonra botun olası tüm yanıtlarını önceden hesaplayıp haritala
  # Böylece kullanıcı dokunduğu noktaya tıkladığı an gecikmesiz taş hareket eder ve bot cevaplar.
  bot_responses: dict[str, dict] = {}
  user_turn = (board.turn == chess.WHITE) if player_is_white else (
      board.turn == chess.BLACK
  )
  if user_turn and not board.is_game_over():
    seen_after_fen: dict[str, chess.Board] = {}
    for m in board.legal_moves:
      # Terfi varsa vezirle yap
      promo_move = (
          chess.Move(m.from_square, m.to_square, promotion=chess.QUEEN)
          if m.promotion is not None and m.promotion != chess.QUEEN
          else m
      )
      if promo_move not in board.legal_moves:
        promo_move = m
      b_copy = board.copy()
      b_copy.push(promo_move)
      after_fen = b_copy.fen()
      if after_fen not in seen_after_fen:
        seen_after_fen[after_fen] = b_copy
        user_cap = board.is_capture(promo_move)
        user_snd = (
            "end"
            if b_copy.is_game_over()
            else ("check" if b_copy.is_check() else ("capture" if user_cap else "move"))
        )
        bot_info = get_bot_reply_for_fen(after_fen, player_is_white=player_is_white)
        bot_responses[promo_move.uci()[:4]] = {
            "userMoveUci": promo_move.uci(),
            "userSound": user_snd,
            "afterUserFen": after_fen,
            "bot": bot_info,
        }

  pieces: dict[str, str] = {}
  for sq in chess.SQUARES:
    p = board.piece_at(sq)
    if p:
      pieces[chess.square_name(sq)] = p.symbol()

  initial_state = {
      "pieces": pieces,
      "legalMap": build_legal_map(board, player_is_white),
      "botResponses": bot_responses,
      "orientation": st.session_state.player_color,
      "lastMove": st.session_state.last_uci,
      "soundEvent": st.session_state.sound_event,
      "gameOver": board.is_game_over(),
      "result": board.result() if board.is_game_over() else "",
      "isCheck": board.is_check(),
  }
  st.session_state.sound_event = "none"

  html_code = f"""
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
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #27272a;
        box-shadow: 0 16px 36px rgba(0, 0, 0, 0.9);
      }}
      .sq {{
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
      }}
      .light {{ background-color: #e2e8f0; }}
      .dark  {{ background-color: #475569; }}
      .sq.last-from {{ background-color: rgba(125, 211, 252, 0.45); }}
      .sq.last-to   {{ background-color: rgba(56, 189, 248, 0.55); }}
      .sq.selected {{
        background-color: rgba(125, 211, 252, 0.72) !important;
      }}
      /* Gidilebilir karelerdeki nokta */
      .sq.dot::after {{
        content: "";
        position: absolute;
        width: 30%;
        height: 30%;
        border-radius: 50%;
        background: rgba(15, 23, 42, 0.48);
        pointer-events: none;
      }}
      /* Rakip taş alınabilecek karelerde halka/nokta */
      .sq.dot.has-enemy::after {{
        width: 78%;
        height: 78%;
        background: transparent;
        border: 4px solid rgba(220, 38, 38, 0.65);
        border-radius: 50%;
      }}
      .piece-svg {{
        width: 82%;
        height: 82%;
        z-index: 2;
        pointer-events: none;
        filter: drop-shadow(0 2px 2px rgba(0, 0, 0, 0.35));
      }}
      .status {{
        margin-top: 12px;
        font-size: 0.95rem;
        color: #cbd5e1;
        min-height: 22px;
        text-align: center;
      }}
    </style>
    </head>
    <body>
      <div id="board" class="board"></div>
      <div id="status" class="status"></div>

      <script>
        let state = {json.dumps(initial_state)};
        let selectedSq = null;
        let targets = [];
        let audioCtx = null;

        // Yumuşak SVG taş çizimleri (Beyaz: P,N,B,R,Q,K | Siyah: p,n,b,r,q,k)
        function pieceSvg(sym) {{
          const isWhite = sym === sym.toUpperCase();
          const fill = isWhite ? "#f8fafc" : "#1e293b";
          const stroke = isWhite ? "#334155" : "#020617";
          const accent = isWhite ? "#cbd5e1" : "#475569";
          const t = sym.toLowerCase();

          if (t === "p") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <circle cx="22.5" cy="14" r="6.2" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.2"/>
              <path d="M13 36 C14 27, 18 22, 22.5 22 C27 22, 31 27, 32 36 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.2" stroke-linejoin="round"/>
              <rect x="10" y="35.5" width="25" height="4" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          if (t === "r") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <path d="M12 11 H16 V15 H20.5 V11 H24.5 V15 H29 V11 H33 V19 L29.5 22 V35 H15.5 V22 L12 19 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.2" stroke-linejoin="round"/>
              <rect x="10" y="35" width="25" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          if (t === "n") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <path d="M14 35 C14 25, 17 19, 23 15 L20 10 L26 9 C32 10, 35 16, 33 23 C31.5 27, 28 29, 28 35 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.2" stroke-linejoin="round"/>
              <circle cx="25" cy="14" r="1.6" fill="${{stroke}}"/>
              <rect x="11" y="35" width="23" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          if (t === "b") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <path d="M22.5 8 C17 14, 14 20, 15.5 27 C16.5 31, 18 33, 17 35 H28 C27 33, 28.5 31, 29.5 27 C31 20, 28 14, 22.5 8 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.2" stroke-linejoin="round"/>
              <circle cx="22.5" cy="7.5" r="2.2" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.8"/>
              <line x1="19" y1="21" x2="26" y2="21" stroke="${{stroke}}" stroke-width="2" stroke-linecap="round"/>
              <rect x="11" y="35" width="23" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          if (t === "q") {{
            return `<svg class="piece-svg" viewBox="0 0 45 45">
              <path d="M11 15 L16 25 L22.5 12 L29 25 L34 15 L31 35 H14 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.2" stroke-linejoin="round"/>
              <circle cx="11" cy="13.5" r="2" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.6"/>
              <circle cx="22.5" cy="10.5" r="2.2" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.6"/>
              <circle cx="34" cy="13.5" r="2" fill="${{fill}}" stroke="${{stroke}}" stroke-width="1.6"/>
              <rect x="11" y="35" width="23" height="4.5" rx="2" fill="${{accent}}" stroke="${{stroke}}" stroke-width="1.8"/>
            </svg>`;
          }}
          return `<svg class="piece-svg" viewBox="0 0 45 45">
            <line x1="22.5" y1="6" x2="22.5" y2="14" stroke="${{stroke}}" stroke-width="2.4" stroke-linecap="round"/>
            <line x1="18.5" y1="10" x2="26.5" y2="10" stroke="${{stroke}}" stroke-width="2.4" stroke-linecap="round"/>
            <path d="M14 35 C12 27, 13 18, 22.5 16 C32 18, 33 27, 31 35 Z" fill="${{fill}}" stroke="${{stroke}}" stroke-width="2.2" stroke-linejoin="round"/>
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

        function fenToPiecesAndTurn(fen) {{
          const parts = fen.split(" ");
          const rows = parts[0].split("/");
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
          return {{ pieces: pMap, turn: parts[1] }};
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
          if (state.gameOver) return;

          // Seçili taşın hedef noktalarından birine dokunulduysa
          if (selectedSq && targets.includes(sq)) {{
            const key = selectedSq + sq;
            const entry = state.botResponses[key];
            if (entry) {{
              // Önce kullanıcının hamlesini tahtada göster
              const afterUser = fenToPiecesAndTurn(entry.afterUserFen);
              state.pieces = afterUser.pieces;
              state.lastMove = entry.userMoveUci;
              selectedSq = null;
              targets = [];
              state.legalMap = {{}};
              playSound(entry.userSound);
              render("YITEX düşünüyor...");

              // Kısa bir an sonra botun cevabını uygula
              setTimeout(() => {{
                const botData = entry.bot;
                if (botData && botData.fen) {{
                  const afterBot = fenToPiecesAndTurn(botData.fen);
                  state.pieces = afterBot.pieces;
                  state.lastMove = botData.lastMove || entry.userMoveUci;
                  state.gameOver = Boolean(botData.gameOver);
                  state.result = botData.result || "";
                  state.isCheck = Boolean(botData.isCheck);
                  playSound(botData.sound);
                }}
                // Yeni hamleler için sayfayı tazele
                const url = new URL(window.parent.location.href);
                url.searchParams.set("fen", encodeURIComponent(botData.fen));
                url.searchParams.set("last", state.lastMove || "");
                window.parent.location.href = url.toString();
              }}, 180);
              return;
            }}
          }}

          // Kendi taşlarından birine dokunulduysa noktaları göster
          if (state.legalMap[sq] && state.legalMap[sq].length > 0) {{
            selectedSq = sq;
            targets = state.legalMap[sq];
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

  # URL'den gelen güncel FEN varsa senkronize et
  qp_fen = st.query_params.get("fen", "")
  qp_last = st.query_params.get("last", "")
  if qp_fen:
    try:
      decoded_fen = json.loads(json.dumps(qp_fen))
      from urllib.parse import unquote

      st.session_state.board = chess.Board(unquote(decoded_fen))
      st.session_state.last_uci = unquote(qp_last)
    except Exception:
      pass
    finally:
      st.query_params.clear()
      st.rerun()

  components.html(html_code, height=540, scrolling=False)

  if st.button("Yeni Oyun", use_container_width=True):
    st.session_state.started = False
    st.session_state.board = chess.Board()
    st.session_state.last_uci = ""
    st.session_state.sound_event = "none"
    st.rerun()
