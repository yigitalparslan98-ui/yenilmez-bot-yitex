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
        padding-top: 0.8rem;
        padding-bottom: 1.5rem;
    }
    div[data-testid="stToolbar"] {
        visibility: hidden;
    }
    iframe {
        border: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

GAME_HTML = r"""
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  * { box-sizing: border-box; user-select: none; -webkit-tap-highlight-color: transparent; }
  html, body {
    margin: 0;
    padding: 0;
    background: #0b0d11;
    color: #e2e8f0;
    font-family: system-ui, -apple-system, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    min-height: 100vh;
  }

  /* GİRİŞ EKRANI */
  .screen {
    width: min(94vw, 448px);
    display: none;
    flex-direction: column;
    align-items: center;
  }
  .screen.active { display: flex; }

  .hero {
    text-align: center;
    margin-top: 42px;
    margin-bottom: 28px;
  }
  .hero-title {
    font-size: 1.9rem;
    font-weight: 700;
    letter-spacing: 2px;
    color: #f8fafc;
    margin-bottom: 6px;
  }
  .hero-sub {
    font-size: 0.85rem;
    color: #8b95a5;
    letter-spacing: 1px;
  }
  .color-row {
    display: flex;
    gap: 12px;
    width: 100%;
    margin-bottom: 16px;
  }
  .btn {
    flex: 1;
    background: #141821;
    color: #e2e8f0;
    border: 1px solid #283042;
    border-radius: 10px;
    padding: 12px 14px;
    font-size: 0.98rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .btn:hover { background: #1c2230; border-color: #64748b; }
  .btn.selected {
    background: #1e293b;
    border-color: #7dd3fc;
    color: #ffffff;
  }
  .btn-primary {
    width: 100%;
    background: #1e293b;
    border-color: #475569;
    margin-top: 6px;
  }
  .btn-primary:hover { background: #334155; }

  /* OYUN EKRANI ÜST BAR & MENÜ */
  .top-bar {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
    position: relative;
  }
  .status-text {
    font-size: 0.95rem;
    color: #cbd5e1;
    font-weight: 500;
  }
  .menu-btn {
    width: 40px;
    height: 40px;
    background: #141821;
    color: #e2e8f0;
    border: 1px solid #283042;
    border-radius: 10px;
    font-size: 1.2rem;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .menu-btn:hover { background: #1c2230; border-color: #64748b; }
  .menu-dropdown {
    position: absolute;
    top: 46px;
    right: 0;
    background: #141821;
    border: 1px solid #283042;
    border-radius: 10px;
    padding: 6px;
    display: none;
    flex-direction: column;
    gap: 6px;
    min-width: 160px;
    z-index: 50;
    box-shadow: 0 12px 28px rgba(0,0,0,0.65);
  }
  .menu-dropdown.open { display: flex; }
  .menu-item {
    background: transparent;
    color: #e2e8f0;
    border: none;
    border-radius: 7px;
    padding: 9px 12px;
    text-align: left;
    font-size: 0.9rem;
    font-weight: 500;
    cursor: pointer;
  }
  .menu-item:hover { background: #1e2534; }

  /* SİMETRİK 1:1 TAHTA */
  .board-wrap {
    width: min(94vw, 448px);
    height: min(94vw, 448px);
    aspect-ratio: 1 / 1;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid #283042;
    box-shadow: 0 14px 32px rgba(0, 0, 0, 0.75);
    position: relative;
  }
  .board {
    width: 100%;
    height: 100%;
    display: grid;
    grid-template-columns: repeat(8, minmax(0, 1fr));
    grid-template-rows: repeat(8, minmax(0, 1fr));
  }
  .sq {
    width: 100%;
    height: 100%;
    aspect-ratio: 1 / 1;
    overflow: hidden;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
  }
  .light { background-color: #d6dbe2; }
  .dark  { background-color: #4f5b6b; }
  .sq.last-from { background-color: rgba(125, 211, 252, 0.35); }
  .sq.last-to   { background-color: rgba(56, 189, 248, 0.48); }
  .sq.selected  { background-color: rgba(125, 211, 252, 0.72) !important; }
  .sq.check     { background-color: rgba(248, 113, 113, 0.65) !important; }

  .sq.dot::after {
    content: "";
    position: absolute;
    width: 28%;
    height: 28%;
    border-radius: 50%;
    background: rgba(15, 23, 42, 0.45);
    z-index: 3;
    pointer-events: none;
  }
  .sq.dot.has-enemy::after {
    width: 82%;
    height: 82%;
    background: transparent;
    border: 4px solid rgba(15, 23, 42, 0.45);
    border-radius: 50%;
  }

  .piece-svg {
    width: 88%;
    height: 88%;
    z-index: 2;
    pointer-events: none;
    filter: drop-shadow(0 2.5px 2px rgba(0, 0, 0, 0.38));
  }

  /* TERFİ & OYUN SONU */
  .promo-bar {
    margin-top: 12px;
    display: none;
    gap: 8px;
    width: 100%;
  }
  .promo-bar.show { display: flex; }

  .end-box {
    margin-top: 12px;
    width: 100%;
    background: #12161f;
    border: 1px solid #283042;
    border-radius: 12px;
    padding: 14px;
    text-align: center;
    display: none;
  }
  .end-box.show { display: block; }
  .end-title { font-size: 1.35rem; font-weight: 700; color: #f8fafc; margin-bottom: 4px; }
  .end-sub { font-size: 0.88rem; color: #94a3b8; margin-bottom: 10px; }
</style>
</head>
<body>

  <!-- GİRİŞ EKRANI -->
  <div id="startScreen" class="screen active">
    <div class="hero">
      <div class="hero-title">yenilmez-bot-yitex</div>
      <div class="hero-sub">TARAFINI SEÇ VE BAŞLA</div>
    </div>
    <div class="color-row">
      <button id="pickWhite" class="btn selected" onclick="selectColor('w')">♔ Beyaz</button>
      <button id="pickBlack" class="btn" onclick="selectColor('b')">♚ Siyah</button>
    </div>
    <button class="btn btn-primary" onclick="startGame()">Oyuna Başla</button>
  </div>

  <!-- OYUN EKRANI -->
  <div id="gameScreen" class="screen">
    <div class="top-bar">
      <div id="statusText" class="status-text">Sıra sende</div>
      <button class="menu-btn" onclick="toggleMenu()" aria-label="Menü">☰</button>
      <div id="menuDropdown" class="menu-dropdown">
        <button class="menu-item" onclick="restartGame()">Yeni Oyun</button>
        <button class="menu-item" onclick="swapSide()">Taraf Değiştir</button>
        <button class="menu-item" id="soundToggle" onclick="toggleSound()">Ses: Açık</button>
      </div>
    </div>

    <div class="board-wrap">
      <div id="board" class="board"></div>
    </div>

    <div id="promoBar" class="promo-bar">
      <button class="btn" onclick="choosePromo('q')">♛ Vezir</button>
      <button class="btn" onclick="choosePromo('r')">♜ Kale</button>
      <button class="btn" onclick="choosePromo('b')">♝ Fil</button>
      <button class="btn" onclick="choosePromo('n')">♞ At</button>
    </div>

    <div id="endBox" class="end-box">
      <div id="endTitle" class="end-title"></div>
      <div id="endSub" class="end-sub"></div>
      <button class="btn btn-primary" onclick="restartGame()">Tekrar Oyna</button>
    </div>
  </div>

<script>
  // --- KLASİK SATRANÇ TAŞI SVG ÇİZİMLERİ ---
  function pieceSvg(p) {
    const isWhite = p === p.toUpperCase();
    const fill = isWhite ? "#f8fafc" : "#1e293b";
    const shade = isWhite ? "#dde5ef" : "#0f172a";
    const stroke = isWhite ? "#273244" : "#090d16";
    const inner = isWhite ? "#64748b" : "#94a3b8";
    const t = p.toLowerCase();

    if (t === "p") {
      return `<svg class="piece-svg" viewBox="0 0 45 45">
        <circle cx="22.5" cy="12.5" r="5.6" fill="${fill}" stroke="${stroke}" stroke-width="2.1"/>
        <path d="M17.5 19.5 H27.5" stroke="${stroke}" stroke-width="2" stroke-linecap="round"/>
        <path d="M13.5 34.5 C14.5 27.5, 17.5 22.5, 22.5 22.5 C27.5 22.5, 30.5 27.5, 31.5 34.5 Z" fill="${fill}" stroke="${stroke}" stroke-width="2.1" stroke-linejoin="round"/>
        <path d="M15.5 34.5 C16.5 29.5, 18.5 25.5, 22.5 25.5" fill="none" stroke="${shade}" stroke-width="1.6" stroke-linecap="round"/>
        <rect x="9.5" y="34.5" width="26" height="4.5" rx="2.2" fill="${shade}" stroke="${stroke}" stroke-width="1.9"/>
      </svg>`;
    }
    if (t === "r") {
      return `<svg class="piece-svg" viewBox="0 0 45 45">
        <path d="M11 10.5 H15.5 V14.5 H20.2 V10.5 H24.8 V14.5 H29.5 V10.5 H34 V18.5 L30 21.5 V34.5 H15 V21.5 L11 18.5 Z" fill="${fill}" stroke="${stroke}" stroke-width="2.1" stroke-linejoin="round"/>
        <line x1="15" y1="21.5" x2="30" y2="21.5" stroke="${inner}" stroke-width="1.5"/>
        <line x1="15.5" y1="31" x2="29.5" y2="31" stroke="${inner}" stroke-width="1.5"/>
        <rect x="9.5" y="34.5" width="26" height="4.5" rx="2.2" fill="${shade}" stroke="${stroke}" stroke-width="1.9"/>
      </svg>`;
    }
    if (t === "n") {
      return `<svg class="piece-svg" viewBox="0 0 45 45">
        <path d="M22 8.5 L24.5 5.5 L26.5 8.8 C32.5 9.8, 35.5 15.8, 33.5 22.5 C32 27.2, 28.5 29.8, 28.5 34.5 H13.5 C13.5 25.5, 16.5 19.5, 21.5 15.5 L16 17.5 C14.2 18.2, 12.2 16.8, 12.8 14.8 C13.5 12.5, 17.5 10.2, 22 8.5 Z" fill="${fill}" stroke="${stroke}" stroke-width="2.1" stroke-linejoin="round"/>
        <circle cx="25.2" cy="13.2" r="1.5" fill="${stroke}"/>
        <path d="M27.5 11.5 C30.5 14.5, 31 20.5, 27.5 27.5" fill="none" stroke="${inner}" stroke-width="1.5" stroke-linecap="round"/>
        <rect x="10" y="34.5" width="25" height="4.5" rx="2.2" fill="${shade}" stroke="${stroke}" stroke-width="1.9"/>
      </svg>`;
    }
    if (t === "b") {
      return `<svg class="piece-svg" viewBox="0 0 45 45">
        <circle cx="22.5" cy="7.2" r="2.2" fill="${fill}" stroke="${stroke}" stroke-width="1.9"/>
        <path d="M22.5 9.8 C17 15, 14 20.5, 15.5 27.5 C16.3 31, 17.5 32.8, 16.5 34.5 H28.5 C27.5 32.8, 28.7 31, 29.5 27.5 C31 20.5, 28 15, 22.5 9.8 Z" fill="${fill}" stroke="${stroke}" stroke-width="2.1" stroke-linejoin="round"/>
        <path d="M19 18.5 L26 23.5 M26 18.5 L19 23.5" stroke="${inner}" stroke-width="1.6" stroke-linecap="round"/>
        <line x1="16" y1="30.5" x2="29" y2="30.5" stroke="${inner}" stroke-width="1.5"/>
        <rect x="10" y="34.5" width="25" height="4.5" rx="2.2" fill="${shade}" stroke="${stroke}" stroke-width="1.9"/>
      </svg>`;
    }
    if (t === "q") {
      return `<svg class="piece-svg" viewBox="0 0 45 45">
        <path d="M10.5 15 L15.5 25.5 L18.8 13.5 L22.5 25 L26.2 13.5 L29.5 25.5 L34.5 15 L31 34.5 H14 Z" fill="${fill}" stroke="${stroke}" stroke-width="2.1" stroke-linejoin="round"/>
        <circle cx="10.2" cy="13" r="2" fill="${fill}" stroke="${stroke}" stroke-width="1.7"/>
        <circle cx="18.8" cy="11.2" r="2" fill="${fill}" stroke="${stroke}" stroke-width="1.7"/>
        <circle cx="22.5" cy="9.2" r="2.2" fill="${fill}" stroke="${stroke}" stroke-width="1.7"/>
        <circle cx="26.2" cy="11.2" r="2" fill="${fill}" stroke="${stroke}" stroke-width="1.7"/>
        <circle cx="34.8" cy="13" r="2" fill="${fill}" stroke="${stroke}" stroke-width="1.7"/>
        <line x1="14.5" y1="31" x2="30.5" y2="31" stroke="${inner}" stroke-width="1.5"/>
        <rect x="10" y="34.5" width="25" height="4.5" rx="2.2" fill="${shade}" stroke="${stroke}" stroke-width="1.9"/>
      </svg>`;
    }
    return `<svg class="piece-svg" viewBox="0 0 45 45">
      <line x1="22.5" y1="5.2" x2="22.5" y2="14.5" stroke="${stroke}" stroke-width="2.4" stroke-linecap="round"/>
      <line x1="18.2" y1="9.2" x2="26.8" y2="9.2" stroke="${stroke}" stroke-width="2.4" stroke-linecap="round"/>
      <path d="M13.5 34.5 C11.5 27, 12.5 17.5, 22.5 15.5 C32.5 17.5, 33.5 27, 31.5 34.5 Z" fill="${fill}" stroke="${stroke}" stroke-width="2.1" stroke-linejoin="round"/>
      <path d="M22.5 15.5 V34.5" stroke="${inner}" stroke-width="1.5"/>
      <line x1="14" y1="31" x2="31" y2="31" stroke="${inner}" stroke-width="1.5"/>
      <rect x="10" y="34.5" width="25" height="4.5" rx="2.2" fill="${shade}" stroke="${stroke}" stroke-width="1.9"/>
    </svg>`;
  }

  // --- SES EFEKTLERİ ---
  let audioCtx = null;
  let soundOn = true;
  function playSound(ev) {
    if (!soundOn || !ev) return;
    try {
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.connect(gain); gain.connect(audioCtx.destination);
      const now = audioCtx.currentTime;
      if (ev === "capture") {
        osc.type = "triangle"; osc.frequency.setValueAtTime(240, now); osc.frequency.exponentialRampToValueAtTime(110, now + 0.09);
        gain.gain.setValueAtTime(0.06, now); gain.gain.exponentialRampToValueAtTime(0.001, now + 0.09);
        osc.start(now); osc.stop(now + 0.095);
      } else if (ev === "check") {
        osc.type = "sine"; osc.frequency.setValueAtTime(520, now); osc.frequency.setValueAtTime(660, now + 0.06);
        gain.gain.setValueAtTime(0.05, now); gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
        osc.start(now); osc.stop(now + 0.145);
      } else if (ev === "end") {
        osc.type = "sine"; osc.frequency.setValueAtTime(420, now); osc.frequency.setValueAtTime(300, now + 0.14);
        gain.gain.setValueAtTime(0.05, now); gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
        osc.start(now); osc.stop(now + 0.26);
      } else {
        osc.type = "sine"; osc.frequency.setValueAtTime(360, now);
        gain.gain.setValueAtTime(0.04, now); gain.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
        osc.start(now); osc.stop(now + 0.06);
      }
    } catch (e) {}
  }

  // --- OYUN DURUMU VE SATRANÇ MOTORU ---
  let playerColor = 'w';
  let board = [];
  let turn = 'w';
  let lastMove = null;
  let selected = null;
  let legalTargets = [];
  let pendingPromo = null;
  let gameOver = false;
  let aiThinking = false;
  let castling = { wK: true, wQ: true, bK: true, bQ: true };

  function initBoard() {
    board = [
      ['r','n','b','q','k','b','n','r'],
      ['p','p','p','p','p','p','p','p'],
      ['','','','','','','',''],
      ['','','','','','','',''],
      ['','','','','','','',''],
      ['','','','','','','',''],
      ['P','P','P','P','P','P','P','P'],
      ['R','N','B','Q','K','B','N','R'],
    ];
    turn = 'w';
    lastMove = null;
    selected = null;
    legalTargets = [];
    pendingPromo = null;
    gameOver = false;
    aiThinking = false;
    castling = { wK: true, wQ: true, bK: true, bQ: true };
  }

  function isWhitePiece(p) { return p && p === p.toUpperCase(); }
  function pieceColor(p) { return p ? (isWhitePiece(p) ? 'w' : 'b') : null; }
  function cloneBoard(b) { return b.map(r => r.slice()); }

  function findKing(b, color) {
    const k = color === 'w' ? 'K' : 'k';
    for (let r = 0; r < 8; r++) {
      for (let c = 0; c < 8; c++) {
        if (b[r][c] === k) return { r, c };
      }
    }
    return null;
  }

  function isSquareAttacked(b, tr, tc, byColor) {
    const pawnDir = byColor === 'w' ? 1 : -1;
    const pawn = byColor === 'w' ? 'P' : 'p';
    for (const dc of [-1, 1]) {
      const pr = tr + pawnDir, pc = tc + dc;
      if (pr >= 0 && pr < 8 && pc >= 0 && pc < 8 && b[pr][pc] === pawn) return true;
    }
    const knight = byColor === 'w' ? 'N' : 'n';
    for (const [dr, dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) {
      const nr = tr + dr, nc = tc + dc;
      if (nr >= 0 && nr < 8 && nc >= 0 && nc < 8 && b[nr][nc] === knight) return true;
    }
    const king = byColor === 'w' ? 'K' : 'k';
    for (let dr = -1; dr <= 1; dr++) {
      for (let dc = -1; dc <= 1; dc++) {
        if (!dr && !dc) continue;
        const kr = tr + dr, kc = tc + dc;
        if (kr >= 0 && kr < 8 && kc >= 0 && kc < 8 && b[kr][kc] === king) return true;
      }
    }
    const rook = byColor === 'w' ? 'R' : 'r';
    const bishop = byColor === 'w' ? 'B' : 'b';
    const queen = byColor === 'w' ? 'Q' : 'q';
    for (const [dr, dc] of [[-1,0],[1,0],[0,-1],[0,1]]) {
      let nr = tr + dr, nc = tc + dc;
      while (nr >= 0 && nr < 8 && nc >= 0 && nc < 8) {
        const p = b[nr][nc];
        if (p) { if (p === rook || p === queen) return true; break; }
        nr += dr; nc += dc;
      }
    }
    for (const [dr, dc] of [[-1,-1],[-1,1],[1,-1],[1,1]]) {
      let nr = tr + dr, nc = tc + dc;
      while (nr >= 0 && nr < 8 && nc >= 0 && nc < 8) {
        const p = b[nr][nc];
        if (p) { if (p === bishop || p === queen) return true; break; }
        nr += dr; nc += dc;
      }
    }
    return false;
  }

  function inCheck(b, color) {
    const k = findKing(b, color);
    if (!k) return false;
    return isSquareAttacked(b, k.r, k.c, color === 'w' ? 'b' : 'w');
  }

  function generatePseudoMoves(b, color, cr) {
    const moves = [];
    const enemy = color === 'w' ? 'b' : 'w';
    for (let r = 0; r < 8; r++) {
      for (let c = 0; c < 8; c++) {
        const p = b[r][c];
        if (!p || pieceColor(p) !== color) continue;
        const t = p.toLowerCase();

        if (t === 'p') {
          const dir = color === 'w' ? -1 : 1;
          const startR = color === 'w' ? 6 : 1;
          const promoR = color === 'w' ? 0 : 7;
          const nr = r + dir;
          if (nr >= 0 && nr < 8 && !b[nr][c]) {
            moves.push({ fr: r, fc: c, tr: nr, tc: c, promo: nr === promoR });
            if (r === startR && !b[r + 2 * dir][c]) {
              moves.push({ fr: r, fc: c, tr: r + 2 * dir, tc: c });
            }
          }
          for (const dc of [-1, 1]) {
            const nc = c + dc;
            if (nr >= 0 && nr < 8 && nc >= 0 && nc < 8 && b[nr][nc] && pieceColor(b[nr][nc]) === enemy) {
              moves.push({ fr: r, fc: c, tr: nr, tc: nc, promo: nr === promoR });
            }
          }
        } else if (t === 'n') {
          for (const [dr, dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) {
            const nr = r + dr, nc = c + dc;
            if (nr >= 0 && nr < 8 && nc >= 0 && nc < 8 && pieceColor(b[nr][nc]) !== color) {
              moves.push({ fr: r, fc: c, tr: nr, tc: nc });
            }
          }
        } else if (t === 'k') {
          for (let dr = -1; dr <= 1; dr++) {
            for (let dc = -1; dc <= 1; dc++) {
              if (!dr && !dc) continue;
              const nr = r + dr, nc = c + dc;
              if (nr >= 0 && nr < 8 && nc >= 0 && nc < 8 && pieceColor(b[nr][nc]) !== color) {
                moves.push({ fr: r, fc: c, tr: nr, tc: nc });
              }
            }
          }
          if (cr && !inCheck(b, color)) {
            const row = color === 'w' ? 7 : 0;
            if (r === row && c === 4) {
              if ((color === 'w' ? cr.wK : cr.bK) && !b[row][5] && !b[row][6] && !isSquareAttacked(b, row, 5, enemy) && !isSquareAttacked(b, row, 6, enemy)) {
                moves.push({ fr: row, fc: 4, tr: row, tc: 6, castle: 'K' });
              }
              if ((color === 'w' ? cr.wQ : cr.bQ) && !b[row][3] && !b[row][2] && !b[row][1] && !isSquareAttacked(b, row, 3, enemy) && !isSquareAttacked(b, row, 2, enemy)) {
                moves.push({ fr: row, fc: 4, tr: row, tc: 2, castle: 'Q' });
              }
            }
          }
        } else {
          const dirs = [];
          if (t === 'r' || t === 'q') dirs.push([-1,0],[1,0],[0,-1],[0,1]);
          if (t === 'b' || t === 'q') dirs.push([-1,-1],[-1,1],[1,-1],[1,1]);
          for (const [dr, dc] of dirs) {
            let nr = r + dr, nc = c + dc;
            while (nr >= 0 && nr < 8 && nc >= 0 && nc < 8) {
              const target = b[nr][nc];
              if (!target) { moves.push({ fr: r, fc: c, tr: nr, tc: nc }); }
              else {
                if (pieceColor(target) === enemy) moves.push({ fr: r, fc: c, tr: nr, tc: nc });
                break;
              }
              nr += dr; nc += dc;
            }
          }
        }
      }
    }
    return moves;
  }

  function applyMoveRaw(b, m, promoPiece = 'q') {
    const nb = cloneBoard(b);
    let p = nb[m.fr][m.fc];
    nb[m.fr][m.fc] = '';
    if (m.promo) p = isWhitePiece(p) ? promoPiece.toUpperCase() : promoPiece.toLowerCase();
    nb[m.tr][m.tc] = p;
    if (m.castle === 'K') { nb[m.tr][5] = nb[m.tr][7]; nb[m.tr][7] = ''; }
    if (m.castle === 'Q') { nb[m.tr][3] = nb[m.tr][0]; nb[m.tr][0] = ''; }
    return nb;
  }

  function getLegalMoves(b, color, cr) {
    return generatePseudoMoves(b, color, cr).filter(m => !inCheck(applyMoveRaw(b, m, 'q'), color));
  }

  const PVAL = { p: 100, n: 320, b: 330, r: 500, q: 900, k: 20000 };
  function evaluateBoard(b) {
    let score = 0;
    for (let r = 0; r < 8; r++) {
      for (let c = 0; c < 8; c++) {
        const p = b[r][c];
        if (!p) continue;
        const centerBonus = (3.5 - Math.abs(3.5 - r)) * 4 + (3.5 - Math.abs(3.5 - c)) * 4;
        const val = PVAL[p.toLowerCase()] + (p.toLowerCase() === 'p' || p.toLowerCase() === 'n' ? centerBonus : 0);
        score += isWhitePiece(p) ? val : -val;
      }
    }
    return score;
  }

  function minimax(b, depth, alpha, beta, maximizing) {
    const color = maximizing ? 'w' : 'b';
    const moves = getLegalMoves(b, color, null);
    if (depth === 0 || moves.length === 0) {
      if (moves.length === 0) {
        if (inCheck(b, color)) return maximizing ? -99999 - depth : 99999 + depth;
        return 0;
      }
      return evaluateBoard(b);
    }
    if (maximizing) {
      let best = -Infinity;
      for (const m of moves) {
        const val = minimax(applyMoveRaw(b, m, 'q'), depth - 1, alpha, beta, false);
        if (val > best) best = val;
        if (val > alpha) alpha = val;
        if (beta <= alpha) break;
      }
      return best;
    } else {
      let best = Infinity;
      for (const m of moves) {
        const val = minimax(applyMoveRaw(b, m, 'q'), depth - 1, alpha, beta, true);
        if (val < best) best = val;
        if (val < beta) beta = val;
        if (beta <= alpha) break;
      }
      return best;
    }
  }

  function doBotMove() {
    if (gameOver) return;
    aiThinking = true;
    render();
    setTimeout(() => {
      const botColor = playerColor === 'w' ? 'b' : 'w';
      const moves = getLegalMoves(board, botColor, castling);
      if (moves.length === 0) { aiThinking = false; checkGameEnd(); render(); return; }

      const maximizing = botColor === 'w';
      let bestScore = maximizing ? -Infinity : Infinity;
      let bestMove = moves[0];

      moves.sort(() => Math.random() - 0.5);
      for (const m of moves) {
        const val = minimax(applyMoveRaw(board, m, 'q'), 2, -Infinity, Infinity, !maximizing);
        if ((maximizing && val > bestScore) || (!maximizing && val < bestScore)) {
          bestScore = val;
          bestMove = m;
        }
      }
      executeMove(bestMove, 'q');
      aiThinking = false;
      render();
    }, 180);
  }

  function updateCastlingFlags(m, movedPiece) {
    if (movedPiece === 'K') { castling.wK = false; castling.wQ = false; }
    if (movedPiece === 'k') { castling.bK = false; castling.bQ = false; }
    if (m.fr === 7 && m.fc === 7) castling.wK = false;
    if (m.fr === 7 && m.fc === 0) castling.wQ = false;
    if (m.fr === 0 && m.fc === 7) castling.bK = false;
    if (m.fr === 0 && m.fc === 0) castling.bQ = false;
  }

  function executeMove(m, promoPiece = 'q') {
    const movedPiece = board[m.fr][m.fc];
    const isCapture = Boolean(board[m.tr][m.tc]);
    board = applyMoveRaw(board, m, promoPiece);
    updateCastlingFlags(m, movedPiece);
    lastMove = m;
    turn = turn === 'w' ? 'b' : 'w';
    selected = null;
    legalTargets = [];

    const ended = checkGameEnd();
    if (ended) playSound("end");
    else if (inCheck(board, turn)) playSound("check");
    else if (isCapture) playSound("capture");
    else playSound("move");
  }

  function checkGameEnd() {
    const moves = getLegalMoves(board, turn, castling);
    if (moves.length === 0) {
      gameOver = true;
      const endBox = document.getElementById("endBox");
      const endTitle = document.getElementById("endTitle");
      const endSub = document.getElementById("endSub");
      if (inCheck(board, turn)) {
        const winner = turn === 'w' ? 'b' : 'w';
        if (winner === playerColor) {
          endTitle.textContent = "Kazandın!";
          endSub.textContent = "Şah Mat — Tebrikler!";
        } else {
          endTitle.textContent = "Yenildin";
          endSub.textContent = "YITEX şah mat yaptı.";
        }
      } else {
        endTitle.textContent = "Berabere";
        endSub.textContent = "Pat (hamle kalmadı).";
      }
      endBox.classList.add("show");
      return true;
    }
    return false;
  }

  function selectColor(c) {
    playerColor = c;
    document.getElementById("pickWhite").classList.toggle("selected", c === 'w');
    document.getElementById("pickBlack").classList.toggle("selected", c === 'b');
  }

  function startGame() {
    document.getElementById("startScreen").classList.remove("active");
    document.getElementById("gameScreen").classList.add("active");
    document.getElementById("endBox").classList.remove("show");
    document.getElementById("promoBar").classList.remove("show");
    document.getElementById("menuDropdown").classList.remove("open");
    initBoard();
    playSound("move");
    render();
    if (playerColor === 'b') doBotMove();
  }

  function restartGame() {
    document.getElementById("menuDropdown").classList.remove("open");
    document.getElementById("endBox").classList.remove("show");
    document.getElementById("promoBar").classList.remove("show");
    initBoard();
    render();
    if (playerColor === 'b') doBotMove();
  }

  function swapSide() {
    playerColor = playerColor === 'w' ? 'b' : 'w';
    restartGame();
  }

  function toggleMenu() {
    document.getElementById("menuDropdown").classList.toggle("open");
  }

  function toggleSound() {
    soundOn = !soundOn;
    document.getElementById("soundToggle").textContent = soundOn ? "Ses: Açık" : "Ses: Kapalı";
  }

  function choosePromo(pieceCode) {
    if (!pendingPromo) return;
    const m = pendingPromo;
    pendingPromo = null;
    document.getElementById("promoBar").classList.remove("show");
    executeMove(m, pieceCode);
    render();
    if (!gameOver) doBotMove();
  }

  function onSquareTap(r, c) {
    if (gameOver || aiThinking || pendingPromo || turn !== playerColor) return;
    document.getElementById("menuDropdown").classList.remove("open");

    const hitMove = legalTargets.find(m => m.tr === r && m.tc === c);
    if (hitMove) {
      if (hitMove.promo) {
        pendingPromo = hitMove;
        document.getElementById("promoBar").classList.add("show");
        document.getElementById("statusText").textContent = "Piyon terfisi — hangi taşa dönüşsün?";
        return;
      }
      executeMove(hitMove, 'q');
      render();
      if (!gameOver) doBotMove();
      return;
    }

    const p = board[r][c];
    if (p && pieceColor(p) === playerColor) {
      selected = { r, c };
      legalTargets = getLegalMoves(board, playerColor, castling).filter(m => m.fr === r && m.fc === c);
      playSound("move");
    } else {
      selected = null;
      legalTargets = [];
    }
    render();
  }

  function render() {
    const boardEl = document.getElementById("board");
    boardEl.innerHTML = "";
    const rows = playerColor === 'w' ? [0,1,2,3,4,5,6,7] : [7,6,5,4,3,2,1,0];
    const cols = playerColor === 'w' ? [0,1,2,3,4,5,6,7] : [7,6,5,4,3,2,1,0];
    const kingInCheck = inCheck(board, turn) ? findKing(board, turn) : null;

    for (const r of rows) {
      for (const c of cols) {
        const div = document.createElement("div");
        const isLight = (r + c) % 2 === 0;
        div.className = "sq " + (isLight ? "light" : "dark");

        if (lastMove && lastMove.fr === r && lastMove.fc === c) div.classList.add("last-from");
        if (lastMove && lastMove.tr === r && lastMove.tc === c) div.classList.add("last-to");
        if (selected && selected.r === r && selected.c === c) div.classList.add("selected");
        if (kingInCheck && kingInCheck.r === r && kingInCheck.c === c) div.classList.add("check");

        const p = board[r][c];
        if (legalTargets.some(m => m.tr === r && m.tc === c)) {
          div.classList.add("dot");
          if (p) div.classList.add("has-enemy");
        }
        if (p) div.innerHTML = pieceSvg(p);

        div.addEventListener("click", () => onSquareTap(r, c));
        boardEl.appendChild(div);
      }
    }

    const stEl = document.getElementById("statusText");
    if (gameOver) stEl.textContent = "Oyun Bitti";
    else if (aiThinking) stEl.textContent = "YITEX düşünüyor...";
    else if (kingInCheck) stEl.textContent = "Şah! • Sıra sende";
    else stEl.textContent = "Sıra sende";
  }
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=620, scrolling=False)

