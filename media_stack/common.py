"""Shared helpers for the media-stack clients."""

import os


class MissingKeyError(RuntimeError):
    """Raised when a service needs an API key that is not set."""


def require_key(env_var, service, signup_url):
    """Return the API key from the environment, or raise a clear error.

    Never crashes obscurely: the message says which variable is missing,
    where to get a free key, and the exact export command.
    """
    key = os.environ.get(env_var)
    if not key:
        raise MissingKeyError(
            f"{env_var} is not set — {service} needs an API key.\n"
            f"Sign up free at {signup_url}, then run:\n"
            f"  export {env_var}=<your key>"
        )
    return key
