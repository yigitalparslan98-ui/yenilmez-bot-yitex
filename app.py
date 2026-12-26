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
        max-width: 580px;
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }
    .start-hero {
        text-align: center;
        margin-top: 1.5rem;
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
        letter-spacing: 0.5px;
    }
    .board-frame {
        display: flex;
        justify-content: center;
        margin: 0.25rem 0 0.85rem 0;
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
        font-size: 0.95rem;
        color: #cbd5e1;
        margin-bottom: 0.65rem;
        min-height: 24px;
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
        background-color: #191d26;
        border-color: #64748b;
    }
    /* Tahta kare butonları */
    div[data-testid="stHorizontalBlock"] div.stButton > button {
        height: 54px;
        padding: 0 !important;
        margin: 0 !important;
        border-radius: 6px;
        font-size: 0.82rem;
        font-weight: 700;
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
if "last_move" not in st.session_state:
  st.session_state.last_move = None
if "sound_event" not in st.session_state:
  st.session_state.sound_event = "none"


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


def apply_move_and_bot(board: chess.Board, move: chess.Move, player_is_white: bool):
  is_capture = board.is_capture(move)
  board.push(move)
  st.session_state.last_move = move
  st.session_state.selected_from = None

  if board.is_game_over():
    st.session_state.sound_event = "end"
  elif board.is_check():
    st.session_state.sound_event = "check"
  elif is_capture:
    st.session_state.sound_event = "capture"
  else:
    st.session_state.sound_event = "move"

  bot_turn = (board.turn == chess.BLACK) if player_is_white else (
      board.turn == chess.WHITE
  )
  if not board.is_game_over() and bot_turn:
    bot = YitexChessEngine(skill_level=20, movetime=0.25)
    bot_move, _ = bot.get_best_move(board)
    if bot_move:
      bot_capture = board.is_capture(bot_move)
      board.push(bot_move)
      st.session_state.last_move = bot_move
      if board.is_game_over():
        st.session_state.sound_event = "end"
      elif board.is_check():
        st.session_state.sound_event = "check"
      elif bot_capture:
        st.session_state.sound_event = "capture"
      else:
        st.session_state.sound_event = "move"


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
      size=460,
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


# 1) GİRİŞ EKRANI: Beyaz şah / Siyah şah seçimi + Oyuna Başla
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

  col_w, col_b = st.columns(2)
  with col_w:
    white_picked = st.button(
        "♔  Beyaz",
        use_container_width=True,
    )
    if white_picked:
      st.session_state.player_color = "white"
      st.rerun()

  with col_b:
    black_picked = st.button(
        "♚  Siyah",
        use_container_width=True,
    )
    if black_picked:
      st.session_state.player_color = "black"
      st.rerun()

  aktif_simge = "♔ Beyaz" if st.session_state.player_color == "white" else "♚ Siyah"
  st.markdown(
      f'<div class="status-line" style="margin-top:0.8rem;">Seçili Taraf: <b>{aktif_simge}</b></div>',
      unsafe_allow_html=True,
  )

  if st.button("Oyuna Başla", use_container_width=True):
    st.session_state.board = chess.Board()
    st.session_state.selected_from = None
    st.session_state.last_move = None
    st.session_state.started = True
    st.session_state.sound_event = "move"

    if st.session_state.player_color == "black":
      bot = YitexChessEngine(skill_level=20, movetime=0.25)
      bot_move, _ = bot.get_best_move(st.session_state.board)
      if bot_move:
        st.session_state.board.push(bot_move)
        st.session_state.last_move = bot_move
    st.rerun()

# 2) OYUN EKRANI: Dokunarak taş seçme ve hedef kareye basma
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

  if board.is_game_over():
    status_msg = f"Oyun Bitti • Sonuç: {board.result()}"
  elif board.is_check():
    status_msg = "Şah! • Sıra sende" if user_turn else "Şah! • YITEX düşünüyor..."
  else:
    status_msg = "Sıra sende" if user_turn else "YITEX hamle yapıyor..."

  st.markdown(f'<div class="status-line">{status_msg}</div>', unsafe_allow_html=True)
  render_svg_board(
      board, orientation, st.session_state.last_move, st.session_state.selected_from
  )

  # Tahtaya dokunma matrisi: Önce taş karesine bas, sonra hedef kareye bas
  if user_turn and not board.is_game_over():
    movable_from = {m.from_square for m in board.legal_moves}
    target_moves_by_to = {}
    if st.session_state.selected_from is not None:
      for m in board.legal_moves:
        if m.from_square == st.session_state.selected_from:
          # Terfi varsa vezir hamlesini önceliklendir
          if m.to_square not in target_moves_by_to or m.promotion == chess.QUEEN:
            target_moves_by_to[m.to_square] = m

    ranks = (
        list(range(7, -1, -1)) if orientation == chess.WHITE else list(range(8))
    )
    files = list(range(8)) if orientation == chess.WHITE else list(range(7, -1, -1))

    for r in ranks:
      row_cols = st.columns(8, gap="small")
      for c_idx, f in enumerate(files):
        sq = chess.square(f, r)
        sq_name = chess.square_name(sq).upper()
        piece = board.piece_at(sq)

        # Buton etiketi: seçili taş, hedef kare veya kare adı
        if st.session_state.selected_from == sq:
          label = f"[{sq_name}]"
        elif sq in target_moves_by_to:
          label = f"• {sq_name}"
        elif piece and sq in movable_from:
          label = sq_name
        else:
          label = sq_name

        clicked = row_cols[c_idx].button(
            label,
            key=f"sq_{sq}",
            use_container_width=True,
        )

        if clicked:
          # 1) Seçili taşın geçerli hedef karesine dokunulduysa hamleyi yap
          if sq in target_moves_by_to:
            apply_move_and_bot(
                board, target_moves_by_to[sq], player_is_white=player_is_white
            )
            st.rerun()
          # 2) Kendi oynatılabilir taşına dokunulduysa seç
          elif sq in movable_from:
            st.session_state.selected_from = (
                None if st.session_state.selected_from == sq else sq
            )
            st.rerun()
          # 3) Başka bir kareye dokunulduysa seçimi temizle
          else:
            st.session_state.selected_from = None
            st.rerun()

  st.markdown("<br>", unsafe_allow_html=True)
  if st.button("Yeni Oyun", use_container_width=True):
    st.session_state.started = False
    st.session_state.board = chess.Board()
    st.session_state.selected_from = None
    st.session_state.last_move = None
    st.session_state.sound_event = "none"
    st.rerun()
