from __future__ import annotations

from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from typing import Iterable


class RbacError(Exception):
    pass


class UnknownRoleError(RbacError):
    def __init__(self, role: str) -> None:
        super().__init__(f"unknown role: {role!r}")


@dataclass(frozen=True)
class Grant:
    resource_pattern: str
    action: str

    def covers(self, resource: str, action: str) -> bool:
        return fnmatchcase(resource, self.resource_pattern) and (
            self.action == "*" or self.action == action
        )


@dataclass(frozen=True)
class RoleDefinition:
    name: str
    grants: frozenset[Grant]
    inherits: frozenset[str] = field(default_factory=frozenset)


@dataclass(frozen=True)
class Subject:
    subject_id: str
    roles: frozenset[str]

    def with_role(self, role: str) -> "Subject":
        return Subject(subject_id=self.subject_id, roles=self.roles | {role})


ANONYMOUS = Subject(subject_id="anonymous", roles=frozenset())


def _collect_effective_grants(
    role_name: str,
    definitions: dict[str, RoleDefinition],
    seen: frozenset[str],
) -> set[Grant]:
    if role_name in seen:
        raise RbacError(f"circular inheritance involving {role_name!r}")
    definition = definitions.get(role_name)
    if definition is None:
        raise UnknownRoleError(role_name)
    effective = set(definition.grants)
    for parent in sorted(definition.inherits):
        effective |= _collect_effective_grants(parent, definitions, seen | {role_name})
    return effective


class RbacEngine:
    def __init__(self) -> None:
        self._roles: dict[str, RoleDefinition] = {}
        self._subjects: dict[str, Subject] = {}

    def define_role(self, name: str, grants: Iterable[Grant], inherits: Iterable[str] = ()) -> "RbacEngine":
        parents = frozenset(inherits)
        for parent in parents:
            if parent == name:
                raise RbacError(f"role {name!r} cannot inherit itself")
        self._roles[name] = RoleDefinition(
            name=name, grants=frozenset(grants), inherits=parents,
        )
        return self

    def assign(self, subject_id: str, *roles: str) -> Subject:
        for role in roles:
            if role not in self._roles:
                raise UnknownRoleError(role)
        subject = self._subjects.get(subject_id) or Subject(subject_id=subject_id, roles=frozenset())
        updated = subject
        for role in roles:
            updated = updated.with_role(role)
        self._subjects[subject_id] = updated
        return updated

    def subject(self, subject_id: str) -> Subject:
        return self._subjects.get(subject_id, ANONYMOUS)

    def effective_grants(self, role_name: str) -> frozenset[Grant]:
        return frozenset(_collect_effective_grants(role_name, self._roles, frozenset()))

    def check(self, subject_id: str, resource: str, action: str) -> bool:
        subject = self.subject(subject_id)
        for role in subject.roles:
            for grant in self.effective_grants(role):
                if grant.covers(resource, action):
                    return True
        return False

    def authorize(self, subject_id: str, resource: str, action: str) -> None:
        if not self.check(subject_id, resource, action):
            raise RbacError(f"{subject_id!r} denied {action} on {resource!r}")

    def list_roles(self, subject_id: str) -> tuple[str, ...]:
        return tuple(sorted(self.subject(subject_id).roles))
