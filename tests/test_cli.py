from unittest.mock import patch

import pytest

from src.cli import parse_arguments


# Helper function to simulate command-line arguments
def run_parser_with_args(args_list):
    with patch("sys.argv", ["cli.py"] + args_list):
        return parse_arguments()


def test_parse_arguments_defaults():
    # Test with only required arguments, check defaults
    args = run_parser_with_args(["--capital", "10000", "--risk-per-trade", "1.0"])
    assert args.symbol == "QQQ"
    assert args.capital == 10000.0
    assert args.risk_per_trade == 1.0


def test_parse_arguments_custom_values():
    # Test with all custom arguments
    args = run_parser_with_args(
        ["--symbol", "SPY", "--capital", "50000", "--risk-per-trade", "2.5"]
    )
    assert args.symbol == "SPY"
    assert args.capital == 50000.0
    assert args.risk_per_trade == 2.5


def test_parse_arguments_invalid_capital_zero():
    # Test invalid capital (zero)
    with pytest.raises(SystemExit):
        run_parser_with_args(["--capital", "0", "--risk-per-trade", "1.0"])


def test_parse_arguments_invalid_capital_negative():
    # Test invalid capital (negative)
    with pytest.raises(SystemExit):
        run_parser_with_args(["--capital", "-1000", "--risk-per-trade", "1.0"])


def test_parse_arguments_invalid_risk_zero():
    # Test invalid risk-per-trade (zero)
    with pytest.raises(SystemExit):
        run_parser_with_args(["--capital", "10000", "--risk-per-trade", "0"])


def test_parse_arguments_invalid_risk_negative():
    # Test invalid risk-per-trade (negative)
    with pytest.raises(SystemExit):
        run_parser_with_args(["--capital", "10000", "--risk-per-trade", "-1.0"])


def test_parse_arguments_invalid_risk_too_high():
    # Test invalid risk-per-trade (above 100)
    with pytest.raises(SystemExit):
        run_parser_with_args(["--capital", "10000", "--risk-per-trade", "101.0"])
