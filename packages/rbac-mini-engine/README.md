# rbac-mini

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A minimal role-based access control engine: wildcard resource grants, role inheritance with cycle detection, and frozen subjects — ~150 lines, zero dependencies.

## 🚀 Overview

Most RBAC libraries bring a database, a DSL, and a learning curve. `rbac-mini` brings four concepts: **Grant** (resource pattern + action), **Role** (a set of grants, optionally inheriting others), **Subject** (an identity with roles), and an **Engine** that answers one question — *may this subject perform this action on this resource?* Wildcards use `fnmatch` patterns (`reports/*`, `*`), inheritance is resolved recursively at evaluation time, and circular hierarchies fail loudly instead of looping.

## ✨ Features

- **Wildcard grants:** `Grant("orders/*", "read")` · `Grant("*", "*")` for superusers
- **Role inheritance:** `editor` inherits `viewer`; effective grants resolve transitively
- **Cycle detection:** self-inheritance rejected at definition; mutual loops raise at resolution
- **Case-sensitive matching:** deliberate strictness via `fnmatchcase`
- **Idempotent assignment:** assigning the same role twice doesn't duplicate
- **Frozen dataclasses:** grants, roles, and subjects are immutable values
- **Two-tier API:** `check()` returns bool · `authorize()` raises with a clear denial message
- **Zero dependencies**

## 🚧 Structure

```
rbac-mini-engine/
├── src/rbac_mini/
│   ├── __init__.py
│   └── core.py
├── tests/
│   └── test_core.py
├── README.md
└── pyproject.toml
```

## 📦 Installation

```bash
git clone https://github.com/supremeloki/rbac-mini-engine.git
cd rbac-mini-engine
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## 📋 Requirements

- Python 3.11+
- No runtime dependencies

## 🏃 Quick Start

```python
from rbac_mini import Grant, RbacEngine

app = RbacEngine()
app.define_role("viewer", [Grant("reports/*", "read")])
app.define_role("editor", [Grant("reports/*", "write")], inherits=("viewer",))
app.define_role("admin", [Grant("*", "*")], inherits=("editor",))

app.assign("sara", "editor")

assert app.check("sara", "reports/q3", "write")
assert app.check("sara", "reports/q3", "read")
assert not app.check("sara", "admin/users", "delete")

app.authorize("boss", "anything", "delete") if app.assign("boss", "admin") else None
```

## 🔧 Error Handling

```text
RbacError
└── UnknownRoleError    # assigning or resolving a never-defined role
```

Denials via `authorize()` raise `RbacError` including subject, action, and resource.

## 🧪 Testing

```bash
pytest tests/ -v
```

## 📝 Code Quality

- Full type hints (`X | None` style), frozen dataclasses throughout
- Zero comments — names carry the meaning
- `ruff` clean

## 📄 License

MIT — see [LICENSE](LICENSE).

## 👤 Author

**Kooroush Masoumi**

---

⭐ Star this repo if you find it useful!
