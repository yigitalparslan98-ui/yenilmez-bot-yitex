import shutil
import chess
import chess.engine


class YitexChessEngine:

  def __init__(self, skill_level: int = 20, movetime: float = 0.25):
    self.skill_level = skill_level
    self.movetime = movetime
    self.stockfish_path = shutil.which("stockfish") or "/usr/games/stockfish"

  def get_best_move(self, board: chess.Board) -> tuple[chess.Move | None, str]:
    if board.is_game_over():
      return None, "0.00"

    with chess.engine.SimpleEngine.popen_uci(self.stockfish_path) as engine:
      engine.configure({"Skill Level": self.skill_level})
      info = engine.analyse(board, chess.engine.Limit(time=self.movetime))
      best_move = info["pv"][0] if "pv" in info else None

      score = info.get("score")
      if score is not None:
        white_score = score.white()
        if white_score.is_mate():
          eval_text = f"Mat ({white_score.mate()})"
        else:
          eval_text = f"{white_score.score() / 100:.2f}"
      else:
        eval_text = "0.00"

      return best_move, eval_text
