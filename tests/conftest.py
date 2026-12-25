"""Supabase 없이 라우터를 검증하기 위한 메모리 DB."""

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.database import get_supabase
from main import app


class FakeQuery:
    def __init__(self, db, table):
        self.db, self.table = db, table
        self.action, self.payload, self.filters = "select", None, {}

    def select(self, _columns):
        return self

    def order(self, _column):
        return self

    def eq(self, column, value):
        self.filters[column] = value
        return self

    def insert(self, row):
        self.action, self.payload = "insert", row
        return self

    def upsert(self, row):
        self.action, self.payload = "upsert", row
        return self

    def delete(self):
        self.action = "delete"
        return self

    def execute(self):
        rows = self.db.rows[self.table]
        if self.action == "upsert":
            if self.payload not in rows:
                rows.append(dict(self.payload))
            return SimpleNamespace(data=[self.payload])
        if self.action == "insert":
            if self.db.before_insert:
                self.db.before_insert(self.payload)
            if self.payload in rows:  # UNIQUE(user_id, shop_id)
                raise RuntimeError("duplicate key value violates unique constraint")
            rows.append(dict(self.payload))
            return SimpleNamespace(data=[self.payload])
        matched = [r for r in rows if all(r.get(k) == v for k, v in self.filters.items())]
        if self.action == "delete":
            self.db.rows[self.table] = [r for r in rows if r not in matched]
        return SimpleNamespace(data=matched)


class FakeSupabase:
    def __init__(self):
        self.rows = {"users": [], "stamps": []}
        self.before_insert = None

    def table(self, name):
        return FakeQuery(self, name)


@pytest.fixture
def db():
    return FakeSupabase()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_supabase] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()
