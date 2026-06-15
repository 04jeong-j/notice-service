# 대학 공지사항 키워드 푸시 알림 서비스

삼육대학교(`syu.ac.kr`) 공지 게시판을 주기적으로 크롤링하고, 사용자가 등록한 관심 키워드와 **정규식**으로 매칭하여 Discord/Telegram으로 알림을 보내는 웹 서비스입니다.

## 목차

- [주요 기능](#주요-기능)
- [크롤링 대상 게시판](#크롤링-대상-게시판)
- [시스템 아키텍처](#시스템-아키텍처)
- [프로젝트 구조](#프로젝트-구조)
- [기술 스택](#기술-스택)
- [설치 및 실행](#설치-및-실행)
- [환경 변수](#환경-변수)
- [REST API](#rest-api)
- [데이터베이스](#데이터베이스)
- [디자인 패턴](#디자인-패턴)
- [테스트](#테스트)
- [개발자](#개발자)

## 주요 기능

### 백엔드

- **정기 크롤링**: APScheduler로 `CRAWLER_INTERVAL`(기본 30분)마다 8개 게시판 수집, **서버 시작 시 1회 즉시 실행**
- **삼육대 HTML 파싱**: 게시판 목록 `a.itembx` 구조 파싱 + 상세 페이지 `.entry-content` 본문 추출
- **어댑터 + 팩토리**: 게시판별 Adapter, `NoticeAdapterFactory`로 관리
- **키워드 매칭**: Python `re` 정규식 (AI/유사도 검색 아님)
- **알림 발송**: Strategy 패턴 — Discord 웹훅 / Telegram
- **중복 방지**: `board_code + native_id` DB 유니크 + 알림 이력(`already_notified`)
- **재시도(FR-10)**: 실패 알림 최대 3회 재시도 + 배치 재시도 job
- **시뮬레이션 모드**: `SIMULATION_MODE=true` 시 `mock_data/` HTML 사용 (IP 차단 대비)
- **테스트 공지 API**: `POST /api/v1/dev/test-notices` — 시연용 공지 주입 및 즉시 매칭/알림

### 프론트엔드

- **반응형 SPA**: 탭 UI (React Router 미사용)
- **알림 수신처 등록**: Discord 웹훅 URL / Telegram 채널 ID
- **키워드 CRUD**: 등록 · 수정 · 삭제
- **알림 이력**: 발송 결과 조회
- **테스트 공지 탭**: UI에서 테스트 공지 발행 (시연용)
- **세션**: `localStorage`에 `userId` 저장

## 크롤링 대상 게시판

각 Adapter가 아래 URL을 직접 크롤링합니다. (`UNIV_BASE_URL` 환경 변수는 **현재 코드에서 사용하지 않음**)

| board_code | 게시판 | URL |
|------------|--------|-----|
| `ACADEMIC` | 학사 공지 | https://www.syu.ac.kr/academic/academic-notice/ |
| `SCHOLARSHIP` | 장학 공지 | https://www.syu.ac.kr/academic/scholarship-information/scholarship-notice/ |
| `EVENT` | 행사 공지 | https://www.syu.ac.kr/university-square/notice/event/ |
| `CAMPUS` | 생활 공지 | https://www.syu.ac.kr/university-square/notice/campus-notice/ |
| `EMPLOYMENT` | 취·창업 공지 | https://www.syu.ac.kr/university-square/notice/employment-founding-announcement/ |
| `EXTERNAL` | 외부 공지 | https://www.syu.ac.kr/university-square/notice/external-notice/ |
| `JOBOFFER` | 추천 채용 | https://www.syu.ac.kr/university-square/notice/job-offer/ |
| `RECRUITMENT` | 채용 공고 | https://www.syu.ac.kr/university-square/notice/recruitment/ |

게시판당 최신 **10개** 공지를 수집하며, `(board_code, native_id)`가 DB에 없을 때만 저장·매칭합니다.

## 시스템 아키텍처

```
┌──────────────────────────────────────────────────────────┐
│  React Frontend                                           │
│  (수신처 설정 / 키워드 / 알림 이력 / 테스트 공지)          │
└────────────────────────┬─────────────────────────────────┘
                         │ REST API (/api/v1)
                         ▼
┌──────────────────────────────────────────────────────────┐
│  Flask Backend (python run.py)                            │
│  ├─ APScheduler                                           │
│  │    ├─ CrawlerService.crawl_and_notify()               │
│  │    └─ NotificationService.retry_failed_notifications() │
│  ├─ NoticeAdapterFactory → 8× NoticeAdapter              │
│  ├─ KeywordMatchingEngine (regex)                         │
│  └─ NotificationService → Discord / Telegram Strategy     │
└────────────┬─────────────────────────────┬───────────────┘
             ▼                             ▼
        MariaDB                      Discord / Telegram API
     (notice_service)
```

## 프로젝트 구조

```
my-notice-service/
├── backend/
│   ├── run.py                 # 유일한 실행 진입점
│   ├── app/
│   │   ├── adapters/          # 게시판별 Adapter + base_adapter
│   │   ├── routes/            # REST API (+ dev, health)
│   │   ├── services/          # crawler, matching, notification
│   │   ├── models/            # SQLAlchemy 모델
│   │   └── schedulers/        # APScheduler
│   ├── mock_data/             # SIMULATION_MODE용 HTML
│   └── tests/
└── frontend/
    └── src/
        ├── components/
        └── services/api.js
```

## 기술 스택

| 구분 | 기술 |
|------|------|
| 백엔드 | Python 3.8+, Flask 2.3, Flask-SQLAlchemy, APScheduler, BeautifulSoup4, PyMySQL |
| 프론트 | React 18, Axios, Create React App |
| DB | MariaDB / MySQL (`notice_service`) |

## 설치 및 실행

### 사전 요구

- Python 3.8+, Node.js 16+ (프론트)
- MariaDB 또는 MySQL 실행 중
- `DATABASE_URL`의 DB(`notice_service`) — 없으면 `db_init.py`가 자동 생성 시도

### 1. 백엔드

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# .env에서 DATABASE_URL 등 수정
python run.py
```

- API: http://127.0.0.1:5000/api/v1/health
- `host=0.0.0.0` 이므로 같은 LAN IP(예: 172.x.x.x:5000)로도 접근 가능

### 2. 프론트엔드

```powershell
cd frontend
npm install
copy .env.example .env
npm start
```

- UI: http://localhost:3000

### 3. 시연 흐름

1. Discord 웹훅 URL 등록
2. 키워드 등록 (예: `장학금`)
3. **테스트 공지** 탭에서 키워드 포함 공지 발행 → 즉시 알림 확인  
   또는 크롤링 대기 (시작 시 1회 + 30분마다)
4. **알림 이력** 탭에서 `SUCCESS` 확인

## 환경 변수

### Backend (`backend/.env`)

| 변수 | 설명 | 기본 |
|------|------|------|
| `DATABASE_URL` | SQLAlchemy 연결 문자열 | `mysql+pymysql://...@localhost:3306/notice_service` |
| `CRAWLER_INTERVAL` | 크롤링·재시도 주기(초) | `1800` |
| `CRAWLER_TIMEOUT` | HTTP 타임아웃(초) | `10` |
| `SIMULATION_MODE` | `true`면 mock HTML 사용 | `false` |
| `FLASK_ENV` | Flask 환경 | `development` |
| `TELEGRAM_BOT_TOKEN` | Telegram 사용 시 (선택) | — |

### Frontend (`frontend/.env`)

| 변수 | 설명 |
|------|------|
| `REACT_APP_API_URL` | 백엔드 API 베이스 (예: `http://localhost:5000/api/v1`) |

## REST API

베이스 URL: `/api/v1`

| Method | Path | 설명 |
|--------|------|------|
| GET | `/health` | 헬스 체크 |
| POST | `/users` | 알림 수신처 등록 → `{ userId, token, createdAt }` |
| GET | `/users/{userId}/keywords` | 키워드 목록 (배열) |
| POST | `/users/{userId}/keywords` | 키워드 등록 (201 / 409 중복) |
| PUT | `/users/{userId}/keywords/{keywordId}` | 키워드 수정 |
| DELETE | `/keywords/{keywordId}` | 키워드 삭제 (204) |
| GET | `/users/{userId}/histories` | 알림 이력 (배열, 최대 100건) |
| POST | `/dev/test-notices` | 테스트 공지 주입 (시연용) |

### 알림 이력 응답 예시

```json
[
  {
    "historyId": 1,
    "noticeTitle": "학적 2026-2학기 국가장학금 신청 안내",
    "noticeUrl": "https://www.syu.ac.kr/blog/...",
    "matchedKeyword": "장학금",
    "status": "SUCCESS",
    "sentAt": "2026-06-03T23:00:00"
  }
]
```

### 테스트 공지 요청 예시

```json
POST /api/v1/dev/test-notices
{
  "title": "[테스트] 장학금 신청 안내",
  "content": "2026학년도 장학금 신청 기간 안내",
  "boardCode": "TEST"
}
```

## 데이터베이스

DB 이름: **`notice_service`**

| 테이블 | 용도 |
|--------|------|
| `users` | Discord/Telegram 수신 토큰 |
| `keywords` | 사용자별 관심 키워드 |
| `raw_notices` | 크롤링·테스트 공지 (`uk_board_native`) |
| `notification_histories` | 알림 발송 이력 |

테이블은 `create_app()` 시 `db.create_all()`로 생성됩니다.

## 디자인 패턴

### Adapter + Factory

- `NoticeAdapter` — `fetch_latest_notices()` → `List[RawNoticeDto]`
- 게시판별 구현: `AcademicAdapter`, `ScholarshipAdapter`, `syu_adapters.py` 등
- `NoticeAdapterFactory.get_adapter('ACADEMIC')` / `get_all_adapters()`

새 게시판 추가:

```python
# 1. adapters/new_board_adapter.py 작성
# 2. adapter_factory.py에 register
NoticeAdapterFactory.register_adapter('NEW', NewBoardAdapter)
```

### Strategy (알림)

- `DiscordNotificationStrategy` — token이 `http`로 시작
- `TelegramNotificationStrategy` — 그 외
- `NotificationService._select_strategy()`에서 선택

### Scheduler

- `CrawlerService.crawl_and_notify()` — 크롤 → DB 저장 → 매칭 → 알림
- Flask `app.app_context()` 내에서 실행 (백그라운드 스레드)

## 테스트

```powershell
cd backend
.\.venv\Scripts\activate
python -m unittest discover -s tests -v
```

포함 테스트: 어댑터 Factory, 매칭 엔진, 알림 Strategy/Service, E2E, 시뮬레이션 HTML, dev API.

크롤링 수집 건수 확인 (수동):

```powershell
python -c "from app import create_app; from app.adapters import NoticeAdapterFactory; app=create_app();
with app.app_context():
    for a in NoticeAdapterFactory.get_all_adapters():
        print(a.board_code, len(a.fetch_latest_notices()))"
```

## 개발자

2023101345 김현욱

---

MIT License · 마지막 업데이트: 2026년 6월
