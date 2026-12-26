import base64
import chess
import chess.svg
from engine import YitexChessEngine
import streamlit as st

st.set_page_config(
    page_title="yenilmez-bot-yitex",
    page_icon="♟️",
    layout="wide",
)

# Fütüristik CSS Tasarımı
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top right, #0f172a, #020617 70%);
        color: #e2e8f0;
    }
    .yitex-title {
        font-family: 'Courier New', monospace;
        font-size: 2.6rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 3px;
        background: linear-gradient(90deg, #00f5ff, #7c3aed, #00f5ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 25px rgba(0, 245, 255, 0.35);
        margin-bottom: 0.2rem;
    }
    .yitex-sub {
        color: #94a3b8;
        font-family: monospace;
        font-size: 0.95rem;
        letter-spacing: 1px;
        margin-bottom: 1.5rem;
    }
    .glass-card {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(0, 245, 255, 0.35);
        border-radius: 16px;
        padding: 1.2rem;
        box-shadow: 0 0 25px rgba(0, 245, 255, 0.12);
        backdrop-filter: blur(10px);
        margin-bottom: 1rem;
    }
    div.stButton > button {
        background: linear-gradient(90deg, #06b6d4, #7c3aed);
        color: #ffffff;
        border: none;
        border-radius: 10px;
        font-weight: bold;
        letter-spacing: 1px;
        padding: 0.55rem 1.2rem;
        box-shadow: 0 0 15px rgba(6, 182, 212, 0.4);
        transition: all 0.2s ease-in-out;
    }
    div.stButton > button:hover {
        box-shadow: 0 0 25px rgba(124, 58, 237, 0.75);
        transform: translateY(-1px);
    }
    .board-wrapper svg {
        border-radius: 14px;
        border: 2px solid rgba(0, 245, 255, 0.6);
        box-shadow: 0 0 30px rgba(0, 245, 255, 0.25);
        max-width: 100%;
        height: auto;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_svg(svg_str: str):
  b64 = base64.b64encode(svg_str.encode("utf-8")).decode("utf-8")
  st.markdown(
      f'<div class="board-wrapper" style="text-align:center;">'
      f'<img src="data:image/svg+xml;base64,{b64}" width="480"/>'
      f"</div>",
      unsafe_allow_html=True,
  )


# Oturum Durumu
if "board" not in st.session_state:
  st.session_state.board = chess.Board()
if "history" not in st.session_state:
  st.session_state.history = []
if "eval_score" not in st.session_state:
  st.session_state.eval_score = "0.00"
if "last_move" not in st.session_state:
  st.session_state.last_move = None

board: chess.Board = st.session_state.board

# Başlık
st.markdown(
    '<div class="yitex-title">YENİLMEZ-BOT-YITEX</div>', unsafe_allow_html=True
)
st.markdown(
    '<div class="yitex-sub">// NEURAL-STYLE UCI ENGINE • CLOUD DEPLOYED •'
    " STATUS: ONLINE</div>",
    unsafe_allow_html=True,
)

# Yan Panel (Kontroller)
with st.sidebar:
  st.markdown("### ⚙️ Motor Ayarları")
  skill_level = st.slider("Zeka Seviyesi (Skill Level)", 0, 20, 20)
  movetime = st.slider("Düşünme Süresi (sn)", 0.05, 1.0, 0.25, step=0.05)

  st.markdown("---")
  st.markdown(f"**Sıra:** {'Beyaz (Sen)' if board.turn else 'Siyah (YITEX)'}")
  st.markdown(f"**Analiz Skoru:** `{st.session_state.eval_score}`")

  if st.button("🔄 Yeni Oyun Başlat", use_container_width=True):
    st.session_state.board = chess.Board()
    st.session_state.history = []
    st.session_state.eval_score = "0.00"
    st.session_state.last_move = None
    st.rerun()

# Ana Düzen
col_board, col_panel = st.columns([1.2, 1])

with col_board:
  board_svg = chess.svg.board(
      board=board,
      lastmove=st.session_state.last_move,
      colors={
          "square light": "#1e293b",
          "square dark": "#0f172a",
          "square light lastmove": "#0e7490",
          "square dark lastmove": "#155e75",
          "margin": "#020617",
          "coord": "#38bdf8",
      },
      size=480,
  )
  render_svg(board_svg)

with col_panel:
  st.markdown('<div class="glass-card">', unsafe_allow_html=True)
  st.markdown("#### 🎮 Hamle Konsolu")

  if board.is_game_over():
    st.success(f"Oyun Sona Erdi! Sonuç: **{board.result()}**")
  else:
    with st.form("move_form", clear_on_submit=True):
      move_input = st.text_input(
          "Hamleni Gir (SAN: e4, Nf3 | UCI: e2e4)",
          placeholder="Örn: e4",
      )
      submitted = st.form_submit_button(
          "HAMLEYİ GÖNDER ⚡", use_container_width=True
      )

      if submitted and move_input.strip():
        raw = move_input.strip()
        try:
          try:
            move = board.parse_san(raw)
          except ValueError:
            move = chess.Move.from_uci(raw.lower())

          if move not in board.legal_moves:
            st.error("Geçersiz hamle! Kurallara uygun bir hamle gir.")
          else:
            san_move = board.san(move)
            board.push(move)
            st.session_state.history.append(f"Sen: {san_move}")
            st.session_state.last_move = move

            if not board.is_game_over():
              engine = YitexChessEngine(
                  skill_level=skill_level, movetime=movetime
              )
              bot_move, eval_text = engine.get_best_move(board)
              if bot_move:
                bot_san = board.san(bot_move)
                board.push(bot_move)
                st.session_state.history.append(f"YITEX: {bot_san}")
                st.session_state.last_move = bot_move
                st.session_state.eval_score = eval_text
            st.rerun()
        except Exception:
          st.error("Hamle anlaşılamadı. Örnek: `e4`, `Nf3`, `d2d4`.")

  st.markdown("</div>", unsafe_allow_html=True)

  # Hamle Geçmişi
  st.markdown('<div class="glass-card">', unsafe_allow_html=True)
  st.markdown("#### 🧾 Sistem Kayıtları (Hamle Geçmişi)")
  if st.session_state.history:
    recent = st.session_state.history[-12:]
    st.code("\n".join(recent), language="text")
  else:
    st.caption("Henüz hamle yapılmadı. İlk hamleyi sen başlat.")
  st.markdown("</div>", unsafe_allow_html=True)
