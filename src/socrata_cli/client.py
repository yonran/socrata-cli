from __future__ import annotations

import re
from urllib.parse import urlparse

import typer
from sodapy import Socrata

from .config import get_profile, load_config, resolve_profile_name
from .keychain import get_credentials


_FOUR_BY_FOUR = re.compile(r"^[a-z0-9]{4}-[a-z0-9]{4}$", re.IGNORECASE)
_PUBLIC_PROFILE = "public"


def parse_dataset_ref(ref: str) -> tuple[str | None, str]:
    """Return (domain_or_None, dataset_id).

    Accepts:
      "pitq-e56w"                                                        → (None, "pitq-e56w")
      "https://data.sfgov.org/resource/pitq-e56w"                        → ("data.sfgov.org", "pitq-e56w")
      "https://data.sfgov.org/Some-Category/Dataset-Name/pitq-e56w"      → ("data.sfgov.org", "pitq-e56w")
    """
    if ref.startswith("http://") or ref.startswith("https://"):
        parsed = urlparse(ref)
        domain = parsed.netloc
        segments = parsed.path.rstrip("/").split("/")
        for seg in reversed(segments):
            if _FOUR_BY_FOUR.match(seg):
                return domain, seg
        raise ValueError(f"No dataset ID (4x4) found in URL: {ref}")
    if _FOUR_BY_FOUR.match(ref):
        return None, ref
    raise ValueError(
        f"Invalid dataset reference: {ref!r}. "
        "Expected a 4x4 ID (e.g. pitq-e56w) or a full Socrata URL."
    )


def make_client(domain: str, key_id: str, key_secret: str, timeout: int = 10) -> Socrata:
    return Socrata(
        domain,
        app_token=None,
        username=key_id,
        password=key_secret,
        timeout=timeout,
    )


def make_public_client(domain: str, timeout: int = 10) -> Socrata:
    return Socrata(domain, app_token=None, timeout=timeout)


def make_client_for(
    *,
    url_domain: str | None,
    ctx_profile: str | None,
    ctx_domain: str | None,
    ctx_timeout: int,
) -> Socrata:
    """Resolve domain + credentials using override precedence and return a Socrata client.

    Precedence: URL domain > --domain flag > profile domain.
    Falls back to an unauthenticated public client when domain is known but no profile exists.
    """
    domain = url_domain or ctx_domain  # domain known without a profile?

    if ctx_profile == _PUBLIC_PROFILE:
        if not domain:
            raise typer.BadParameter(
                "--profile public requires a domain. Pass a full URL or use --domain.",
                param_hint="'--profile'",
            )
        return make_public_client(domain, ctx_timeout)

    cfg = load_config()

    if ctx_profile:
        # Explicit --profile requested — require it and its credentials.
        profile = get_profile(cfg, ctx_profile)
        key_id, key_secret = get_credentials(ctx_profile)
        if url_domain and url_domain != profile.domain:
            raise typer.BadParameter(
                f"Profile '{ctx_profile}' is configured for '{profile.domain}' "
                f"but the dataset URL points to '{url_domain}'.\n"
                f"To fix: use --profile public for unauthenticated access, "
                f"or add a profile for '{url_domain}' with: "
                f"socrata profile add <name>",
                param_hint="'--profile'",
            )
        return make_client(domain or profile.domain, key_id, key_secret, ctx_timeout)

    # Try to use the default/sole profile for authenticated access.
    try:
        profile_name = resolve_profile_name(cfg, None)
        profile = get_profile(cfg, profile_name)
        key_id, key_secret = get_credentials(profile_name)
        if url_domain and url_domain != profile.domain:
            raise typer.BadParameter(
                f"Your default profile '{profile_name}' is configured for '{profile.domain}' "
                f"but the dataset URL points to '{url_domain}'.\n"
                f"To fix: use --profile public for unauthenticated access, "
                f"add a profile for '{url_domain}' with: socrata profile add <name>, "
                f"or switch your default with: socrata profile use <name>",
                param_hint="'--profile'",
            )
        return make_client(domain or profile.domain, key_id, key_secret, ctx_timeout)
    except RuntimeError:
        # No profile configured — fall back to public (unauthenticated) if domain is known.
        if domain:
            return make_public_client(domain, ctx_timeout)
        raise  # No domain and no profile — can't proceed.


def get_client_from_ctx(ctx: "typer.Context", url_domain: str | None = None) -> Socrata:
    obj = ctx.obj or {}
    return make_client_for(
        url_domain=url_domain,
        ctx_profile=obj.get("profile"),
        ctx_domain=obj.get("domain"),
        ctx_timeout=obj.get("timeout", 10),
    )
