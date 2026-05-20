import pytest

from src.cli.main import cli


def test_cli_command_data_uses_stdout(capsys):
    cli(["status"])

    captured = capsys.readouterr()
    assert captured.out == "Checking agent status...\n"
    assert captured.err == ""


def test_cli_missing_command_uses_stderr(capsys):
    with pytest.raises(SystemExit) as exc_info:
        cli([])

    captured = capsys.readouterr()
    assert exc_info.value.code == 1
    assert captured.out == ""
    assert "error: no command specified" in captured.err
    assert "usage:" in captured.err


def test_cli_argument_validation_errors_use_stderr(capsys):
    with pytest.raises(SystemExit) as exc_info:
        cli(["deploy"])

    captured = capsys.readouterr()
    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "usage:" in captured.err
    assert "the following arguments are required: manifest" in captured.err
