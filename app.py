import base64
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
        padding-top: 1.2rem;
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
    .status-line {
        text-align: center;
        font-size: 0.95rem;
        color: #cbd5e1;
        margin-bottom: 0.6rem;
        min-height: 24px;
    }
    .board-grid {
        display: grid;
        grid-template-columns: repeat(8, 1fr);
        width: 100%;
        max-width: 448px;
        aspect-ratio: 1 / 1;
        margin: 0 auto 0.9rem auto;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #283042;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.7);
    }
    .sq-cell {
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .sq-light { background-color: #d6dbe2; }
    .sq-dark  { background-color: #4f5b6b; }
    .sq-last-light { background-color: #b7d3e8; }
    .sq-last-dark  { background-color: #356080; }
    .sq-selected   { background-color: #7ab8d9 !important; }
    .sq-dot::after {
        content: "";
        position: absolute;
        width: 28%;
        height: 28%;
        border-radius: 50%;
        background: rgba(15, 23, 42, 0.45);
        z-index: 3;
    }
    .sq-capture::after {
        content: "";
        position: absolute;
        width: 82%;
        height: 82%;
        border-radius: 50%;
        border: 4px solid rgba(15, 23, 42, 0.45);
        background: transparent;
        z-index: 3;
    }
    .piece-img {
        width: 84%;
        height: 84%;
        object-fit: contain;
        z-index: 2;
        filter: drop-shadow(0 2px 2px rgba(0, 0, 0, 0.35));
    }
    .end-card {
        text-align: center;
        background: #12161f;
        border: 1px solid #262d3d;
        border-radius: 14px;
        padding: 1.1rem;
        margin: 0.7rem 0 0.9rem 0;
    }
    .end-title {
        font-size: 1.4rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
        color: #f1f5f9;
    }
    .end-sub {
        font-size: 0.9rem;
        color: #94a3b8;
    }
    div.stButton > button {
        width: 100%;
        background-color: #141821;
        color: #e2e8f0;
        border: 1px solid #283042;
        border-radius: 10px;
        padding: 0.58rem 0.85rem;
        font-weight: 600;
        transition: all 0.12s ease;
    }
    div.stButton > button:hover {
        background-color: #1c2230;
        border-color: #64748b;
    }
    div[data-testid="stHorizontalBlock"] div.stButton > button {
        height: 44px;
        padding: 0 !important;
        margin: 0 !important;
        border-radius: 6px;
        font-size: 0.88rem;
        font-weight: 600;
        line-height: 1;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def make_piece_data_uri(piece_type: str, is_white: bool) -> str:
  """Her satranç taşı için bağımsız, yumuşak hatlı SVG üretir."""
  fill = "#f8fafc" if is_white else "#1e293b"
  stroke = "#334155" if is_white else "#0f172a"
  accent = "#cbd5e1" if is_white else "#475569"

  shapes = {
      "p": (
          f'<circle cx="22.5" cy="13.5" r="6" fill="{fill}" stroke="{stroke}" stroke-width="2.1"/>'
          f'<path d="M13 36 C14 27, 17.5 22, 22.5 22 C27.5 22, 31 27, 32 36 Z" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-linejoin="round"/>'
          f'<rect x="10" y="35.5" width="25" height="4" rx="2" fill="{accent}" stroke="{stroke}" stroke-width="1.8"/>'
      ),
      "r": (
          f'<path d="M12 11 H16 V15 H20.5 V11 H24.5 V15 H29 V11 H33 V19 L29.5 22 V35 H15.5 V22 L12 19 Z" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-linejoin="round"/>'
          f'<rect x="10" y="35" width="25" height="4.5" rx="2" fill="{accent}" stroke="{stroke}" stroke-width="1.8"/>'
      ),
      "n": (
          f'<path d="M14 35 C14 25, 17 19, 23 15 L20 10 L26 9 C32 10, 35 16, 33 23 C31.5 27, 28 29, 28 35 Z" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-linejoin="round"/>'
          f'<circle cx="25" cy="14" r="1.6" fill="{stroke}"/>'
          f'<rect x="11" y="35" width="23" height="4.5" rx="2" fill="{accent}" stroke="{stroke}" stroke-width="1.8"/>'
      ),
      "b": (
          f'<path d="M22.5 8 C17 14, 14 20, 15.5 27 C16.5 31, 18 33, 17 35 H28 C27 33, 28.5 31, 29.5 27 C31 20, 28 14, 22.5 8 Z" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-linejoin="round"/>'
          f'<circle cx="22.5" cy="7.5" r="2.1" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
          f'<line x1="19" y1="21" x2="26" y2="21" stroke="{stroke}" stroke-width="2" stroke-linecap="round"/>'
          f'<rect x="11" y="35" width="23" height="4.5" rx="2" fill="{accent}" stroke="{stroke}" stroke-width="1.8"/>'
      ),
      "q": (
          f'<path d="M11 15 L16 25 L22.5 12 L29 25 L34 15 L31 35 H14 Z" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-linejoin="round"/>'
          f'<circle cx="11" cy="13.5" r="2" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
          f'<circle cx="22.5" cy="10.5" r="2.2" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
          f'<circle cx="34" cy="13.5" r="2" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
          f'<rect x="11" y="35" width="23" height="4.5" rx="2" fill="{accent}" stroke="{stroke}" stroke-width="1.8"/>'
      ),
      "k": (
          f'<line x1="22.5" y1="6" x2="22.5" y2="14" stroke="{stroke}" stroke-width="2.4" stroke-linecap="round"/>'
          f'<line x1="18.5" y1="10" x2="26.5" y2="10" stroke="{stroke}" stroke-width="2.4" stroke-linecap="round"/>'
          f'<path d="M14 35 C12 27, 13 18, 22.5 16 C32 18, 33 27, 31 35 Z" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-linejoin="round"/>'
          f'<rect x="11" y="35" width="23" height="4.5" rx="2" fill="{accent}" stroke="{stroke}" stroke-width="1.8"/>'
      ),
  }

  svg = (
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 45 45">'
      f"{shapes[piece_type]}"
      "</svg>"
  )
  b64 = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
  return f"data:image/svg+xml;base64,{b64}"


# 12 taşın her biri bağımsız SVG olarak hazırlanır
PIECE_URIS = {
    sym: make_piece_data_uri(sym.lower(), is_white=sym.isupper())
    for sym in ["P", "N", "B", "R", "Q", "K", "p", "n", "b", "r", "q", "k"]
}

if "started" not in st.session_state:
  st.session_state.started = False
if "player_color" not in st.session_state:
  st.session_state.player_color = "white"
if "board" not in st.session_state:
  st.session_state.board = chess.Board()
if "selected_from" not in st.session_state:
  st.session_state.selected_from = None
if "pending_promo" not in st.session_state:
  st.session_state.pending_promo = None
if "last_move" not in st.session_state:
  st.session_state.last_move = None
if "sound_event" not in st.session_state:
  st.session_state.sound_event = "none"
if "bot_error" not in st.session_state:
  st.session_state.bot_error = ""


def play_soft_sound(event_type: str):
  if not event_type or event_type == "none":
    return
  sound_html = f"""
    <script>
      (function() {{
        try {{
          const ctx = new (window.AudioContext || window.webkitAudioContext)();
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.connect(gain);
          gain.connect(ctx.destination);
          const now = ctx.currentTime;
          const ev = "{event_type}";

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
      }})();
    </script>
    """
  components.html(sound_html, height=0, width=0)


def run_bot_turn(board: chess.Board, player_is_white: bool):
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
      is_capture = board.is_capture(bot_move)
      board.push(bot_move)
      st.session_state.last_move = bot_move
      if board.is_game_over():
        st.session_state.sound_event = "end"
      elif board.is_check():
        st.session_state.sound_event = "check"
      elif is_capture:
        st.session_state.sound_event = "capture"
      else:
        st.session_state.sound_event = "move"
  except Exception as exc:
    st.session_state.bot_error = f"Stockfish bağlantı hatası: {exc}"


def commit_user_move(board: chess.Board, move: chess.Move, player_is_white: bool):
  is_capture = board.is_capture(move)
  board.push(move)
  st.session_state.last_move = move
  st.session_state.selected_from = None
  st.session_state.pending_promo = None

  if board.is_game_over():
    st.session_state.sound_event = "end"
  elif board.is_check():
    st.session_state.sound_event = "check"
  elif is_capture:
    st.session_state.sound_event = "capture"
  else:
    st.session_state.sound_event = "move"

  run_bot_turn(board, player_is_white=player_is_white)


def get_game_end_info(board: chess.Board, player_is_white: bool) -> tuple[str, str]:
  outcome = board.outcome()
  result = board.result()
  if outcome is None or outcome.winner is None:
    return "Berabere", f"Sonuç: {result}"

  player_won = (outcome.winner == chess.WHITE) if player_is_white else (
      outcome.winner == chess.BLACK
  )
  if player_won:
    return "Kazandın!", f"Sonuç: {result}"
  return "Yenildin", f"YITEX oyunu kazandı • Sonuç: {result}"


def render_independent_board(
    board: chess.Board,
    orientation: chess.Color,
    last_move: chess.Move | None,
    selected_sq: int | None,
    target_squares: set[int],
):
  ranks = (
      list(range(7, -1, -1)) if orientation == chess.WHITE else list(range(8))
  )
  files = list(range(8)) if orientation == chess.WHITE else list(range(7, -1, -1))

  last_set = set()
  if last_move is not None:
    last_set.add(last_move.from_square)
    last_set.add(last_move.to_square)

  cells_html = []
  for r in ranks:
    for f in files:
      sq = chess.square(f, r)
      is_light = (r + f) % 2 == 1
      if sq in last_set:
        cls = "sq-cell sq-last-light" if is_light else "sq-cell sq-last-dark"
      else:
        cls = "sq-cell sq-light" if is_light else "sq-cell sq-dark"

      if sq == selected_sq:
        cls += " sq-selected"

      piece = board.piece_at(sq)
      if sq in target_squares:
        cls += " sq-capture" if piece is not None else " sq-dot"

      img_html = ""
      if piece is not None:
        uri = PIECE_URIS[piece.symbol()]
        img_html = f'<img class="piece-img" src="{uri}" alt="{piece.symbol()}"/>'

      cells_html.append(f'<div class="{cls}">{img_html}</div>')

  board_html = f'<div class="board-grid">{"".join(cells_html)}</div>'
  st.markdown(board_html, unsafe_allow_html=True)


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
    st.session_state.selected_from = None
    st.session_state.pending_promo = None
    st.session_state.last_move = None
    st.session_state.bot_error = ""
    st.session_state.started = True
    st.session_state.sound_event = "move"

    if st.session_state.player_color == "black":
      run_bot_turn(st.session_state.board, player_is_white=False)
    st.rerun()

# 2) OYUN EKRANI
else:
  board: chess.Board = st.session_state.board
  player_is_white = st.session_state.player_color == "white"
  orientation = chess.WHITE if player_is_white else chess.BLACK
  user_turn = (board.turn == chess.WHITE) if player_is_white else (
      board.turn == chess.BLACK
  )

  if st.session_state.sound_event != "none":
    play_soft_sound(st.session_state.sound_event)
    st.session_state.sound_event = "none"

  if st.session_state.bot_error:
    st.error(st.session_state.bot_error)

  if board.is_game_over():
    status_msg = ""
  elif board.is_check():
    status_msg = "Şah! • Sıra sende" if user_turn else "Şah! • YITEX düşünüyor..."
  else:
    status_msg = "Sıra sende" if user_turn else "YITEX hamle yapıyor..."

  if status_msg:
    st.markdown(
        f'<div class="status-line">{status_msg}</div>', unsafe_allow_html=True
    )

  movable_from = (
      {m.from_square for m in board.legal_moves}
      if (user_turn and not board.is_game_over())
      else set()
  )
  target_moves_by_to: dict[int, list[chess.Move]] = {}
  if (
      user_turn
      and not board.is_game_over()
      and st.session_state.selected_from is not None
  ):
    for m in board.legal_moves:
      if m.from_square == st.session_state.selected_from:
        target_moves_by_to.setdefault(m.to_square, []).append(m)

  # Bağımsız SVG taşlı ve koyu-açık kareli satranç tahtası
  render_independent_board(
      board=board,
      orientation=orientation,
      last_move=st.session_state.last_move,
      selected_sq=st.session_state.selected_from,
      target_squares=set(target_moves_by_to.keys()),
  )

  if board.is_game_over():
    end_title, end_sub = get_game_end_info(board, player_is_white=player_is_white)
    st.markdown(
        f"""
        <div class="end-card">
          <div class="end-title">{end_title}</div>
          <div class="end-sub">{end_sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

  elif st.session_state.pending_promo is not None and user_turn:
    from_sq, to_sq = st.session_state.pending_promo
    st.markdown(
        '<div class="status-line">Piyon terfisi — hangi taşa dönüşsün?</div>',
        unsafe_allow_html=True,
    )
    promo_options = [
        ("♛ Vezir", chess.QUEEN),
        ("♜ Kale", chess.ROOK),
        ("♝ Fil", chess.BISHOP),
        ("♞ At", chess.KNIGHT),
    ]
    p_cols = st.columns(4)
    for idx, (p_label, p_piece) in enumerate(promo_options):
      if p_cols[idx].button(p_label, key=f"promo_{p_piece}", use_container_width=True):
        promo_move = chess.Move(from_sq, to_sq, promotion=p_piece)
        if promo_move in board.legal_moves:
          commit_user_move(board, promo_move, player_is_white=player_is_white)
          st.rerun()

  elif user_turn:
    ranks = (
        list(range(7, -1, -1)) if orientation == chess.WHITE else list(range(8))
    )
    files = list(range(8)) if orientation == chess.WHITE else list(range(7, -1, -1))

    for r in ranks:
      row_cols = st.columns(8, gap="small")
      for c_idx, f in enumerate(files):
        sq = chess.square(f, r)
        sq_name = chess.square_name(sq).upper()

        if st.session_state.selected_from == sq:
          cell_label = f"[{sq_name}]"
        elif sq in target_moves_by_to:
          cell_label = f"• {sq_name}"
        else:
          cell_label = sq_name

        if row_cols[c_idx].button(
            cell_label, key=f"sq_{sq}", use_container_width=True
        ):
          if sq in target_moves_by_to:
            m_list = target_moves_by_to[sq]
            if any(m.promotion is not None for m in m_list):
              st.session_state.pending_promo = (
                  st.session_state.selected_from,
                  sq,
              )
            else:
              commit_user_move(
                  board, m_list[0], player_is_white=player_is_white
              )
            st.rerun()
          elif sq in movable_from:
            st.session_state.selected_from = (
                None if st.session_state.selected_from == sq else sq
            )
            st.rerun()
          else:
            st.session_state.selected_from = None
            st.rerun()

  st.markdown("<br>", unsafe_allow_html=True)
  if st.button("Yeni Oyun", use_container_width=True):
    st.session_state.started = False
    st.session_state.board = chess.Board()
    st.session_state.selected_from = None
    st.session_state.pending_promo = None
    st.session_state.last_move = None
    st.session_state.bot_error = ""
    st.session_state.sound_event = "none"
    st.rerun()
