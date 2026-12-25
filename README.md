# 공방거리 스탬프 투어 서버

수원 행궁동 공방거리의 NFC 토템에 폰을 대면 가게 캐릭터 스탬프가 모이는 웹 서비스의 API 서버입니다. 2026 로커톤 출품작이며, 화면은 [프론트엔드 저장소](https://github.com/pyo-dev03/26-1_local_thon_frontend)에 있습니다.

## 구조

```
Next.js  →  FastAPI (이 저장소)  →  Supabase PostgreSQL
```

| 메서드 | 경로 | 하는 일 |
|---|---|---|
| POST | `/api/users/register` | 사용자 등록. 여러 번 불러도 결과가 같음 |
| POST | `/api/stamps/collect` | 토템 ID를 가게로 바꿔 스탬프 저장 |
| GET | `/api/stamps/{user_id}` | 모은 스탬프 조회 |
| DELETE | `/api/stamps/{user_id}` | 체험용 사용자의 스탬프 초기화 |

## 주요 결정

- **같은 토템을 여러 번 찍어도 스탬프는 하나입니다.** 동시에 들어온 요청은 DB의 `UNIQUE(user_id, shop_id)`로 막고, 이미 모은 것으로 응답합니다.
- **체험 기록과 실제 기록을 나눕니다.** 체험용 ID는 `demo-`로 시작하고, 서버는 이 ID만 초기화를 허용합니다.
- **로그인이 없습니다.** 브라우저에서 만든 ID로 사용자를 구분합니다. 행사용으로 줄인 범위이며, 실제 운영에는 인증과 Supabase RLS가 필요합니다.

## 실행

Supabase SQL Editor에서 `supabase_schema.sql`을 실행한 뒤 진행합니다.

```bash
cp .env.example .env   # Supabase 주소와 키 입력
pip install -r requirements-dev.txt
uvicorn main:app --reload
```

## 테스트

```bash
pytest
```

DB 없이 돌아갑니다. 중복 태깅, 동시 요청, 잘못된 토템, 실제 사용자 기록 보호를 확인합니다.
