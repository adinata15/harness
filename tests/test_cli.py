from pathlib import Path

import pytest

from harness.cli import main


ROOT = Path(__file__).resolve().parents[1]


def test_cli_eval_smoke_with_baseline():
    with pytest.raises(SystemExit) as exc:
        main(
            [
                "eval",
                str(ROOT / "datasets" / "smoke"),
                "--agent",
                "stub",
                "--baseline",
                str(ROOT / "baselines" / "smoke.json"),
            ]
        )
    assert exc.value.code == 0


def test_cli_eval_json_mode(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["eval", str(ROOT / "datasets" / "smoke"), "--agent", "stub", "--json"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert '"pass_rate"' in out
    assert '"agent": "stub"' in out
