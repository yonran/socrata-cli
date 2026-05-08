from __future__ import annotations

from typing import Optional

import typer

from .commands import dataset, profile

app = typer.Typer(
    name="socrata",
    help="CLI for the Socrata Open Data API.",
    context_settings={"obj": {}},
)

app.add_typer(profile.app, name="profile")
app.add_typer(dataset.app, name="dataset")


@app.callback()
def main(
    ctx: typer.Context,
    profile_name: Optional[str] = typer.Option(
        None, "--profile", "-p", help="Profile to use (overrides default)"
    ),
    domain: Optional[str] = typer.Option(
        None, "--domain", help="Override domain for this invocation"
    ),
    timeout: int = typer.Option(10, "--timeout", help="Request timeout in seconds"),
) -> None:
    ctx.ensure_object(dict)
    ctx.obj["profile"] = profile_name
    ctx.obj["domain"] = domain
    ctx.obj["timeout"] = timeout
