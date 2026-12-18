"""Tests for the contract command-line interface."""

import pytest

from contract_intelligence import __version__
from contract_intelligence.cli import main


def test_no_args_runs_cleanly(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["contract"])
    main()


def test_version_output(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.argv", ["contract", "--version"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 0
    out = capsys.readouterr().out
    assert f"contract-intelligence {__version__}" in out
