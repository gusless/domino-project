import json
from tools.final_benchmark import run


def test_small_benchmark_exports_consistent_results(tmp_path):
    result=run(1,tmp_path)
    assert result["total_games"]==56
    assert len(result["rows"])==24
    assert all(row["participations"]>0 for row in result["rows"])
    saved=json.loads((tmp_path/"benchmark_summary.json").read_text(encoding="utf-8"))
    assert saved["config"]["tiles_per_player"]==5
    assert (tmp_path/"games.csv").exists()
    assert (tmp_path/"decisions.csv").exists()
