from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from app import database


def test_threads_do_not_share_a_client(monkeypatch):
    monkeypatch.setattr(database, "SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setattr(database, "SUPABASE_KEY", "test")
    monkeypatch.setattr(database, "create_client", lambda _url, _key: object())
    barrier = Barrier(2)

    def use_client(_):
        barrier.wait(timeout=5)
        first = database.get_supabase()
        assert database.get_supabase() is first  # 같은 스레드에서는 다시 쓴다
        return first

    with ThreadPoolExecutor(2) as pool:
        a, b = pool.map(use_client, range(2))
    assert a is not b
