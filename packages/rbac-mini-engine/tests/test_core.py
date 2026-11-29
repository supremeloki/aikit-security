import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest

from rbac_mini import Grant, RbacError, UnknownRoleError


@pytest.fixture
def engine():
    from rbac_mini import RbacEngine

    app = RbacEngine()
    app.define_role("viewer", [Grant("reports/*", "read")])
    app.define_role("editor", [Grant("reports/*", "write")], inherits=("viewer",))
    app.define_role("admin", [Grant("*", "*")], inherits=("editor",))
    return app


def test_direct_grant_allows(engine):
    engine.assign("u1", "viewer")
    assert engine.check("u1", "reports/q3", "read")


def test_missing_action_denied(engine):
    engine.assign("u1", "viewer")
    assert not engine.check("u1", "reports/q3", "write")


def test_inheritance_grants_parent_permissions(engine):
    engine.assign("u2", "editor")
    assert engine.check("u2", "reports/q3", "write")
    assert engine.check("u2", "reports/q3", "read")


def test_wildcard_admin_covers_everything(engine):
    engine.assign("boss", "admin")
    assert engine.check("boss", "anything/at/all", "delete")


def test_unknown_role_on_assign_rejected(engine):
    with pytest.raises(UnknownRoleError):
        engine.assign("u3", "wizard")


def test_unknown_role_on_define_lookup_raises(engine):
    with pytest.raises(UnknownRoleError):
        engine.effective_grants("ghost")


def test_self_inheritance_rejected():
    from rbac_mini import RbacEngine

    app = RbacEngine()
    with pytest.raises(RbacError):
        app.define_role("selfish", [], inherits=("selfish",))


def test_circular_inheritance_detected_at_evaluation():
    from rbac_mini import RbacEngine

    app = RbacEngine()
    app.define_role("a", [], inherits=("b",))
    app.define_role("b", [], inherits=("a",))
    with pytest.raises(RbacError, match="circular"):
        app.effective_grants("a")


def test_authorize_raises_when_denied(engine):
    with pytest.raises(RbacError, match="denied"):
        engine.authorize("nobody", "reports/x", "read")


def test_assigning_same_role_twice_is_idempotent(engine):
    first = engine.assign("u4", "viewer")
    second = engine.assign("u4", "viewer")
    assert len(second.roles) == 1
    assert first.roles == second.roles


def test_list_roles_sorted(engine):
    engine.assign("u5", "admin", "viewer")
    assert engine.list_roles("u5") == ("admin", "viewer")


def test_pattern_is_case_sensitive():
    from rbac_mini import RbacEngine

    app = RbacEngine()
    app.define_role("strict", [Grant("Reports/*", "read")])
    app.assign("u6", "strict")
    assert app.check("u6", "Reports/q1", "read")
    assert not app.check("u6", "reports/q1", "read")
