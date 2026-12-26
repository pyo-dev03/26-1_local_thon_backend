# 공방거리 스탬프 투어 서버

수원 행궁동 공방거리의 NFC 토템에 폰을 대면 가게 캐릭터 스탬프가 모이는 웹 서비스의 API 서버입니다. 2026 로커톤에서 25개 팀 중 1위(대상)를 받았습니다.

**[체험 모드 열기](https://craftstreet.vercel.app/demo)** · [프론트엔드 저장소](https://github.com/pyo-dev03/26-1_local_thon_frontend)

서비스 소개와 화면, 팀 역할은 프론트엔드 README에 있습니다. 이 저장소의 서버와 DB는 제가 개발했습니다.

## 구조

```
브라우저  →  Next.js (Vercel)  →  FastAPI (이 저장소)  →  Supabase PostgreSQL
              /api 요청을 넘김       스탬프 규칙 처리          users, stamps
```

| 메서드 | 경로 | 하는 일 |
|---|---|---|
| POST | `/api/users/register` | 사용자 등록. 여러 번 불러도 결과가 같음 |
| POST | `/api/stamps/collect` | 토템 ID를 가게로 바꿔 스탬프 저장 |
| GET | `/api/stamps/{user_id}` | 모은 스탬프 조회 |
| DELETE | `/api/stamps/{user_id}` | 체험용 사용자의 스탬프 초기화 |

서버를 띄운 뒤 `http://localhost:8000/docs`에서 요청 형식을 보고 직접 호출할 수 있습니다.

## 주요 결정

### 같은 토템을 여러 번 찍어도 스탬프는 하나

저장 전에 이미 모았는지 확인하지만, 두 요청이 동시에 오면 둘 다 확인을 통과할 수 있습니다. 그래서 마지막 판단은 DB의 `UNIQUE(user_id, shop_id)`에 맡깁니다. 제약에 걸린 요청은 오류 대신 "이미 모음"으로 응답합니다.

### 체험 기록과 실제 기록 분리

체험용 사용자 ID는 `demo-`로 시작합니다. 초기화 API는 이 ID만 받고, 나머지는 403으로 거절합니다.

### 요청 스레드마다 DB 클라이언트 하나

FastAPI는 동기 API를 여러 스레드에서 실행합니다. Supabase 클라이언트 하나를 함께 쓰면 동시 요청이 같은 연결을 읽다가 실패할 수 있어, 스레드마다 따로 만들었습니다.

## 실행

Python 3.12와 Supabase 프로젝트가 필요합니다.

1. Supabase SQL Editor에서 `supabase_schema.sql`을 실행합니다.
2. 의존성을 설치하고 환경 변수를 채웁니다.

   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements-dev.txt
   cp .env.example .env
   ```

   | 이름 | 값 |
   |---|---|
   | `SUPABASE_URL` | Supabase 프로젝트 주소 |
   | `SUPABASE_KEY` | Supabase API 키 |
   | `FRONTEND_ORIGIN` | 허용할 프론트엔드 주소 |

3. 서버를 띄웁니다.

   ```bash
   uvicorn main:app --reload
   ```

## 테스트

```bash
pytest
```

DB 없이 실행됩니다. 테스트 7개가 중복 태깅, 동시 요청, 잘못된 토템, 실제 사용자 기록 보호, 스레드별 DB 연결을 확인합니다. push와 PR마다 GitHub Actions에서도 실행합니다.

## 한계

- **로그인이 없습니다.** 브라우저에서 만든 ID로 사용자를 구분하므로, 다른 사람의 ID를 알면 그 기록을 볼 수 있습니다.
- **Supabase RLS가 꺼져 있습니다.** 행사용으로 범위를 줄인 결과이며, 실제 운영에는 인증과 RLS가 필요합니다.
- **토템 위조를 막지 않습니다.** 토템 ID를 직접 보내도 스탬프가 저장됩니다.
