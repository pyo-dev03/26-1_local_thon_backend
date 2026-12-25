import threading

from supabase import Client, create_client

from app.config import SUPABASE_KEY, SUPABASE_URL

_local = threading.local()


def get_supabase() -> Client:
    """스레드마다 하나씩 쓰는 Supabase 클라이언트. 첫 요청 때 만든다.

    FastAPI 는 동기 라우터를 여러 스레드에서 돌린다. 클라이언트 하나를 함께 쓰면
    동시 요청이 같은 HTTP/2 연결을 읽다가 httpx.ReadError 로 실패한다.
    """
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError(
            "SUPABASE_URL / SUPABASE_KEY 환경변수가 설정되지 않았습니다. .env 를 확인하세요."
        )
    if not hasattr(_local, "client"):
        _local.client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _local.client
