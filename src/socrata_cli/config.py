from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib
from pathlib import Path

import platformdirs
import tomli_w


@dataclass
class ProfileConfig:
    domain: str


@dataclass
class AppConfig:
    default_profile: str | None = None
    profiles: dict[str, ProfileConfig] = field(default_factory=dict)


def config_path() -> Path:
    d = Path(platformdirs.user_config_dir("socrata"))
    d.mkdir(parents=True, exist_ok=True)
    return d / "config.toml"


def load_config() -> AppConfig:
    p = config_path()
    if not p.exists():
        return AppConfig()
    with p.open("rb") as f:
        data = tomllib.load(f)
    profiles = {
        name: ProfileConfig(domain=v["domain"])
        for name, v in data.get("profiles", {}).items()
    }
    return AppConfig(
        default_profile=data.get("default_profile"),
        profiles=profiles,
    )


def save_config(cfg: AppConfig) -> None:
    data: dict = {}
    if cfg.default_profile is not None:
        data["default_profile"] = cfg.default_profile
    data["profiles"] = {
        name: {"domain": p.domain}
        for name, p in cfg.profiles.items()
    }
    p = config_path()
    tmp = p.with_suffix(".tmp")
    with tmp.open("wb") as f:
        tomli_w.dump(data, f)
    os.replace(tmp, p)


def get_profile(cfg: AppConfig, name: str) -> ProfileConfig:
    if name not in cfg.profiles:
        raise KeyError(f"Profile '{name}' not found. Run `socrata profile list` to see available profiles.")
    return cfg.profiles[name]


def resolve_profile_name(cfg: AppConfig, override: str | None) -> str:
    if override:
        return override
    if cfg.default_profile:
        return cfg.default_profile
    if len(cfg.profiles) == 1:
        return next(iter(cfg.profiles))
    if not cfg.profiles:
        raise RuntimeError(
            "No profiles configured. Run `socrata profile add <name>` to get started."
        )
    raise RuntimeError(
        "Multiple profiles exist but no default is set. "
        "Run `socrata profile use <name>` to set a default, "
        "or pass `--profile <name>` to select one."
    )
