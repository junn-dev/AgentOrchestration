import pytest

from src.orchestrator.report_cache import (
    AuthorizationContext,
    ReportAccessRevoked,
    ReportingCache,
)


def test_report_cache_key_includes_workspace_role_and_access_version():
    cache = ReportingCache(access_validator=lambda _ctx: True)
    calls = {"count": 0}

    def loader():
        calls["count"] += 1
        return {"rows": [calls["count"]]}

    query = {"report": "usage"}
    admin_context = AuthorizationContext(
        user_id="user-1",
        workspace_id="workspace-1",
        role="admin",
        access_version="v1",
    )
    viewer_context = AuthorizationContext(
        user_id="user-1",
        workspace_id="workspace-1",
        role="viewer",
        access_version="v1",
    )

    assert cache.get_or_set(query, admin_context, loader) == {"rows": [1]}
    assert cache.get_or_set(query, viewer_context, loader) == {"rows": [2]}
    assert cache.count() == 2


def test_role_downgrade_does_not_reuse_broader_cached_report():
    cache = ReportingCache(access_validator=lambda _ctx: True)
    query = {"report": "secrets"}

    admin_context = AuthorizationContext(
        user_id="user-1",
        workspace_id="workspace-1",
        role="admin",
        access_version="v1",
    )
    downgraded_context = AuthorizationContext(
        user_id="user-1",
        workspace_id="workspace-1",
        role="viewer",
        access_version="v2",
    )

    assert cache.get_or_set(query, admin_context, lambda: {"rows": ["admin"]})
    assert cache.get_or_set(query, downgraded_context, lambda: {"rows": []}) == {
        "rows": []
    }


def test_workspace_removal_blocks_cached_report_reads():
    allowed_workspaces = {"workspace-1"}
    cache = ReportingCache(
        access_validator=lambda ctx: ctx.workspace_id in allowed_workspaces
    )
    context = AuthorizationContext(
        user_id="user-1",
        workspace_id="workspace-1",
        role="admin",
        access_version="v1",
    )

    cache.get_or_set({"report": "usage"}, context, lambda: {"rows": [1]})
    allowed_workspaces.clear()

    with pytest.raises(ReportAccessRevoked):
        cache.get_or_set({"report": "usage"}, context, lambda: {"rows": [2]})
