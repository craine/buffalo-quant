from src.ledger import pass_game_model as pg


def test_grade_matches_games_table():
    # any completed 2025 game: the grader and the model's own game table must agree
    g = pg.games(pg.dropbacks(seasons=(2025, 2025)))
    row = g.iloc[100]
    out, v, n = pg.grade(row.game_id, row.posteam)
    assert n == row.n and abs(v - row.epa) < 1e-12 and out == int(row.epa > 0)
