import base64
import chess
import chess.svg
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
    .board-frame {
        display: flex;
        justify-content: center;
        margin: 0.35rem 0 0.85rem 0;
    }
    .board-frame img {
        border-radius: 14px;
        border: 1px solid #1e293b;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.9);
        filter: contrast(0.94) saturate(0.88);
        max-width: 100%;
        height: auto;
    }
    .status-line {
        text-align: center;
        font-size: 0.96rem;
        color: #e2e8f0;
        margin-bottom: 0.65rem;
        min-height: 24px;
    }
    .end-card {
        text-align: center;
        background: #0d1017;
        border: 1px solid #272c38;
        border-radius: 14px;
        padding: 1.2rem;
        margin: 0.7rem 0 1rem 0;
    }
    .end-title {
        font-size: 1.45rem;
        font-weight: 700;
        margin-bottom: 0.35rem;
    }
    .end-sub {
        font-size: 0.9rem;
        color: #94a3b8;
    }
    div.stButton > button {
        width: 100%;
        background-color: #111318;
        color: #f8fafc;
        border: 1px solid #272b36;
        border-radius: 10px;
        padding: 0.62rem 0.9rem;
        font-weight: 600;
        transition: all 0.15s ease;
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
if "selected_from" not in st.session_state:
  st.session_state.selected_from = None
if "pending_promo" not in st.session_state:
  st.session_state.pending_promo = None  # (from_sq, to_sq)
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
            osc.frequency.setValueAtTime(250, now);
            osc.frequency.exponentialRampToValueAtTime(115, now + 0.09);
            gain.gain.setValueAtTime(0.08, now);
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
            osc.start(now); osc.stop(now + 0.095);
          }} else if (ev === "check") {{
            osc.type = "sine";
            osc.frequency.setValueAtTime(540, now);
            osc.frequency.setValueAtTime(680, now + 0.06);
            gain.gain.setValueAtTime(0.07, now);
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
            osc.start(now); osc.stop(now + 0.145);
          }} else if (ev === "end") {{
            osc.type = "sine";
            osc.frequency.setValueAtTime(440, now);
            osc.frequency.setValueAtTime(320, now + 0.14);
            gain.gain.setValueAtTime(0.07, now);
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
            osc.start(now); osc.stop(now + 0.26);
          }} else {{
            osc.type = "sine";
            osc.frequency.setValueAtTime(380, now);
            gain.gain.setValueAtTime(0.05, now);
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


def render_svg_board(
    board: chess.Board, orientation: chess.Color, last_move, selected_sq
):
  fill_squares = {}
  if selected_sq is not None:
    fill_squares[selected_sq] = "#7dd3fc66"
    for m in board.legal_moves:
      if m.from_square == selected_sq:
        fill_squares[m.to_square] = (
            "#86efac88" if board.is_capture(m) else "#86efac55"
        )

  svg = chess.svg.board(
      board=board,
      orientation=orientation,
      lastmove=last_move,
      fill=fill_squares,
      colors={
          "square light": "#e2e8f0",
          "square dark": "#475569",
          "square light lastmove": "#bae6fd",
          "square dark lastmove": "#0369a1",
          "margin": "#090d16",
          "coord": "#94a3b8",
      },
      size=450,
  )

  soft_filter = """
    <defs>
      <filter id="softPiece" x="-15%" y="-15%" width="130%" height="130%">
        <feDropShadow dx="0" dy="1.5" stdDeviation="1.2" flood-color="#000000" flood-opacity="0.35"/>
      </filter>
    </defs>
    """
  if "<g " in svg:
    svg = svg.replace("<g ", soft_filter + '<g filter="url(#softPiece)" ', 1)

  b64 = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
  st.markdown(
      f'<div class="board-frame"><img src="data:image/svg+xml;base64,{b64}" alt="Satranç Tahtası"/></div>',
      unsafe_allow_html=True,
  )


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

  render_svg_board(
      board, orientation, st.session_state.last_move, st.session_state.selected_from
  )

  # Oyun sonu ekranı (Kazanma / Yenilme / Berabere)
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

  # Piyon terfisi seçim ekranı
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

  # Sıra kullanıcıdaysa taş ve hedef kare seçimi
  elif user_turn:
    movable_squares = sorted(
        {m.from_square for m in board.legal_moves},
        key=lambda sq: chess.square_name(sq),
    )
    movable_names = [chess.square_name(sq) for sq in movable_squares]

    if st.session_state.selected_from not in movable_squares:
      st.session_state.selected_from = (
          movable_squares[0] if movable_squares else None
      )

    selected_name = st.selectbox(
        "Taş karesi",
        options=movable_names,
        index=(
            movable_names.index(
                chess.square_name(st.session_state.selected_from)
            )
            if st.session_state.selected_from is not None
            else 0
        ),
        format_func=lambda sq_name: (
            f"{sq_name.upper()} ("
            f"{board.piece_at(chess.parse_square(sq_name)).symbol().upper()}"
            ")"
        ),
    )
    st.session_state.selected_from = chess.parse_square(selected_name)

    from_moves = [
        m
        for m in board.legal_moves
        if m.from_square == st.session_state.selected_from
    ]

    # Aynı hedef kareye birden fazla terfi hamlesi varsa tek düğmede topla
    unique_targets: dict[int, list[chess.Move]] = {}
    for m in from_moves:
      unique_targets.setdefault(m.to_square, []).append(m)

    if unique_targets:
      st.caption("Hedef kare seç:")
      t_items = list(unique_targets.items())
      cols = st.columns(min(len(t_items), 4))
      for idx, (dst_sq, m_list) in enumerate(t_items):
        col = cols[idx % len(cols)]
        dst_name = chess.square_name(dst_sq).upper()
        has_promo = any(m.promotion is not None for m in m_list)
        btn_text = f"• {dst_name} (Terfi)" if has_promo else f"• {dst_name}"

        if col.button(btn_text, key=f"dst_{dst_sq}", use_container_width=True):
          if has_promo:
            st.session_state.pending_promo = (
                st.session_state.selected_from,
                dst_sq,
            )
            st.rerun()
          else:
            commit_user_move(board, m_list[0], player_is_white=player_is_white)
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
