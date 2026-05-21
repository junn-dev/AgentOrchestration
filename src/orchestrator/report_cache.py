"""Authorization-aware reporting result cache."""

import json
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Tuple


class ReportAccessRevoked(PermissionError):
    pass


@dataclass(frozen=True)
class AuthorizationContext:
    user_id: str
    workspace_id: str
    role: str
    access_version: str


@dataclass(frozen=True)
class CachedReport:
    result: Dict[str, Any]
    auth_context: AuthorizationContext


class ReportingCache:
    def __init__(
        self,
        access_validator: Callable[[AuthorizationContext], bool],
    ):
        self.access_validator = access_validator
        self._cache: Dict[Tuple[str, str, str, str, str], CachedReport] = {}

    def get_or_set(
        self,
        query: Dict[str, Any],
        auth_context: AuthorizationContext,
        loader: Callable[[], Dict[str, Any]],
    ) -> Dict[str, Any]:
        self._ensure_authorized(auth_context)
        key = self._cache_key(query, auth_context)

        cached_report = self._cache.get(key)
        if cached_report:
            self._ensure_authorized(cached_report.auth_context)
            return cached_report.result

        result = loader()
        self._cache[key] = CachedReport(
            result=result,
            auth_context=auth_context,
        )
        return result

    def _ensure_authorized(self, auth_context: AuthorizationContext) -> None:
        if not self.access_validator(auth_context):
            raise ReportAccessRevoked(
                "current authorization context cannot access cached report"
            )

    def _cache_key(
        self,
        query: Dict[str, Any],
        auth_context: AuthorizationContext,
    ) -> Tuple[str, str, str, str, str]:
        normalized_query = json.dumps(query, sort_keys=True, separators=(",", ":"))
        return (
            normalized_query,
            auth_context.user_id,
            auth_context.workspace_id,
            auth_context.role,
            auth_context.access_version,
        )

    def count(self) -> int:
        return len(self._cache)
