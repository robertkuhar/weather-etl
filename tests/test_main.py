from typer.testing import CliRunner

from weather_etl.cli import app

runner = CliRunner()


def test_help_lists_ingest():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "ingest" in result.output
