from internet_why.cli import build_parser


def test_parser_accepts_doctor_command() -> None:
    parser = build_parser()
    args = parser.parse_args(["doctor"])
    assert args.command == "doctor"


def test_parser_defaults() -> None:
    parser = build_parser()
    args = parser.parse_args([])
    assert args.as_json is False
    assert args.no_history is False
    assert args.max_runtime == 30.0
