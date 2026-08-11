"""Credential loading for the IBM Quantum Platform connection.

SECURITY CONTRACT for this directory:
  * The API key and the service-instance CRN are NEVER hardcoded, printed,
    logged, or written into any file under version control.
  * They are read at runtime from two plain files whose *paths* are supplied
    through environment variables.  Paths are not secrets; contents are.

Set before running anything that touches the network:

    IBM_QUANTUM_APIKEY_FILE   path to a file containing only the API key
    IBM_QUANTUM_CRN_FILE      path to a file containing only the instance CRN

If unset, the loader falls back to ``~/.ibm_quantum_apikey`` and
``~/.ibm_quantum_crn``.
"""

from __future__ import annotations

import os
from pathlib import Path

_APIKEY_ENV = "IBM_QUANTUM_APIKEY_FILE"
_CRN_ENV = "IBM_QUANTUM_CRN_FILE"


def _read_secret(env_var: str, default_name: str) -> str:
    raw = os.environ.get(env_var)
    path = Path(raw) if raw else Path.home() / default_name
    if not path.is_file():
        raise FileNotFoundError(
            f"credential file not found; set ${env_var} to a readable file "
            f"(looked at a path derived from ${env_var} / ~/{default_name})"
        )
    value = path.read_text(encoding="utf-8").strip()
    if not value:
        raise ValueError(f"credential file referenced by ${env_var} is empty")
    return value


def get_service():
    """Return an authenticated QiskitRuntimeService.

    Never returns or exposes the raw credentials to the caller.
    """
    from qiskit_ibm_runtime import QiskitRuntimeService

    token = _read_secret(_APIKEY_ENV, ".ibm_quantum_apikey")
    instance = _read_secret(_CRN_ENV, ".ibm_quantum_crn")
    return QiskitRuntimeService(channel="ibm_cloud", token=token, instance=instance)
