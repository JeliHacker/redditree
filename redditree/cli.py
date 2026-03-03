"""Command-line interface for redditree."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import click

from . import __version__
from .fetcher import RedditFetchError, fetch_thread
from .parser import RedditParseError, parse_thread
from .renderer import render_thread

_CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


def _validate_non_negative(_: click.Context, param: click.Parameter, value: Optional[int]) -> Optional[int]:
    if value is None:
        return None
    if value < 0:
        raise click.BadParameter("must be greater than or equal to zero", param=param)
    return value


@click.command(context_settings=_CONTEXT_SETTINGS)
@click.version_option(__version__)
@click.option("--depth", default=5, callback=_validate_non_negative, show_default=True, help="Maximum reply depth to display.")
@click.option("--limit", default=50, callback=_validate_non_negative, show_default=True, help="Maximum number of comments to include.")
@click.option("--output", type=click.Path(path_type=Path, dir_okay=False, writable=True), help="Write the rendered tree to a file instead of stdout.")
@click.option("--full", is_flag=True, help="Show the full comment text without truncation.")
@click.argument("url")
def cli(url: str, depth: Optional[int], limit: Optional[int], output: Optional[Path], full: bool) -> None:
    """Render a Reddit thread as an ASCII tree."""

    try:
        payload = fetch_thread(url)
        thread = parse_thread(payload, depth_limit=depth, total_limit=limit)
        rendered = render_thread(thread, full=full)
    except (RedditFetchError, RedditParseError) as exc:
        raise click.ClickException(str(exc)) from exc

    if output:
        output.write_text(rendered + "\n", encoding="utf-8")
        click.echo(f"Saved thread to {output}")
    else:
        click.echo(rendered)


def main() -> None:
    try:
        cli(standalone_mode=True)
    except KeyboardInterrupt:  # pragma: no cover - interactive path
        click.echo("Aborted!", err=True)
        raise SystemExit(130)


if __name__ == "__main__":  # pragma: no cover
    main()
