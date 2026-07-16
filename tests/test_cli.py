from contextcrate import __version__
from contextcrate.cli import build_parser


def test_parser_supports_context_mode_and_privacy() -> None:
    args = build_parser().parse_args(
        ["https://example.com/chat", "--mode", "context", "--hide-source-link", "--debug-safe"]
    )
    assert args.mode == "context"
    assert args.hide_source_link is True
    assert args.debug_safe is True


def test_version_is_020() -> None:
    assert __version__ == "0.2.0"
