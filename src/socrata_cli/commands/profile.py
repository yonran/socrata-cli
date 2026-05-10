from __future__ import annotations

import typer
from rich.table import Table

from ..config import ProfileConfig, get_profile, load_config, save_config
from ..keychain import delete_credentials, set_credentials
from ..output import console

app = typer.Typer(help="Manage Socrata profiles.")


@app.command("add")
def profile_add(
    name: str = typer.Argument(..., help="Profile name"),
) -> None:
    """Add or update a profile with domain and API credentials."""
    cfg = load_config()
    if name in cfg.profiles:
        overwrite = typer.confirm(f"Profile '{name}' already exists. Overwrite?", default=False)
        if not overwrite:
            raise typer.Abort()

    domain = typer.prompt("Domain (e.g. data.cityofchicago.org)")
    domain = domain.removeprefix("https://").removeprefix("http://").rstrip("/")

    key_id = typer.prompt("API Key ID")
    key_secret = typer.prompt("API Key Secret", hide_input=True)

    cfg.profiles[name] = ProfileConfig(domain=domain)
    if cfg.default_profile is None:
        cfg.default_profile = name

    save_config(cfg)
    set_credentials(name, key_id, key_secret)

    console.print(f"[green]Profile '{name}' saved.[/green]")
    if cfg.default_profile == name and len(cfg.profiles) == 1:
        console.print(f"[dim]Set as default profile.[/dim]")


@app.command("list")
def profile_list() -> None:
    """List all configured profiles."""
    cfg = load_config()
    if not cfg.profiles:
        console.print("[yellow]No profiles configured. Run `socrata profile add <name>`.[/yellow]")
        return

    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Profile")
    table.add_column("Domain")
    table.add_column("Default")

    for name, profile in cfg.profiles.items():
        default_marker = "[bold green]*[/bold green]" if name == cfg.default_profile else ""
        table.add_row(name, profile.domain, default_marker)

    public_marker = "[bold green]*[/bold green]" if cfg.default_profile == "public" else ""
    table.add_row("public", "[dim]any[/dim]", public_marker)

    console.print(table)


@app.command("remove")
def profile_remove(
    name: str = typer.Argument(..., help="Profile name to remove"),
) -> None:
    """Remove a profile and its stored credentials."""
    if name == "public":
        raise typer.BadParameter("'public' is a built-in profile and cannot be removed.")
    cfg = load_config()
    get_profile(cfg, name)  # raises if not found

    typer.confirm(f"Remove profile '{name}'?", abort=True)

    del cfg.profiles[name]
    if cfg.default_profile == name:
        cfg.default_profile = None

    save_config(cfg)
    delete_credentials(name)
    console.print(f"[green]Profile '{name}' removed.[/green]")


@app.command("use")
def profile_use(
    name: str = typer.Argument(..., help="Profile name to set as default"),
) -> None:
    """Set a profile as the default."""
    cfg = load_config()
    if name != "public":
        get_profile(cfg, name)  # raises if not found
    cfg.default_profile = name
    save_config(cfg)
    console.print(f"[green]Default profile set to '{name}'.[/green]")
