from __future__ import annotations

import os


def resolve_token(specific_token: str | None, generic_token: str | None) -> str | None:
    if specific_token:
        return specific_token
    if generic_token:
        return generic_token
    env_token = os.getenv("GITHUB_TOKEN")
    if env_token:
        return env_token
    return None
