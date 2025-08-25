
# FC 온라인 MATCH 결과 BI TOOL

1. 특정 유저를 대상으로 해당 유저와 다른 유저의 경기를 종합적으로 표시하여 BI로 보여줌 

## 🚀 새로운 기능: AWS RDS 연동

### 데이터 흐름
1. **API 호출**: FC온라인 API에서 데이터 수집
2. **AWS RDS 저장**: 수집된 데이터를 PostgreSQL 데이터베이스에 저장
3. **웹 UI 조회**: API 재호출 없이 데이터베이스에서 데이터 조회

### 주요 장점
- ⚡ **빠른 응답**: API 호출 대신 로컬 데이터베이스 조회
- 💾 **데이터 보존**: 과거 매치 데이터 영구 저장
- 🔄 **자동 업데이트**: 주기적인 데이터 수집 및 업데이트
- 📊 **실시간 통계**: 데이터베이스 상태 및 통계 모니터링

## 선택 이유
1. 웹 프레임 워크   
- python 언어를 가지고 간단한 웹서버를 열고 싶음. 
- Django, Flask, FastAPI를 고민하다가 아래와 같은 Flask의 장점중에서 단순하고 쉽게 배울 수 있는 Flask를 선택함  

1) 가벼운 디자인: Flask의 간결한 접근 방식은 Django 대비 유연한 대안을 제공하므로 Django의 광범위한 기능이 과도하게 느껴질 수 있는 소규모 애플리케이션이나 프로젝트에 이상적입니다. 하지만 Flask는 소규모 프로젝트에만 국한되지 않고 필요에 따라 확장할 수 있습니다.
2) 유연성: Flask를 사용하면 데이터 처리 및 사용자 인증과 같은 핵심 기능을 위한 라이브러리와 프레임워크를 선택할 수 있습니다. 이를 통해 프로젝트에 가장 적합한 도구를 선택하고 예상 밖의 다양한 방향으로 확장할 수 있습니다. 
3) 확장성: Flask는 모듈식 설계로 수평적 확장이 용이합니다. NoSQL 데이터베이스 레이어를 사용하면 확장성을 더 높일 수 있습니다. 
4) 얕은 학습 곡선: Flask는 설계가 단순하기에 쉽게 배울 수 있습니다. 단, 더 복잡한 앱을 만들려면 확장 기능을 탐색해야 할 수도 있습니다.
5) 커뮤니티 및 문서: Flask에는 광범위한(다소 기술적인) 문서와 명확한 코드베이스가 있습니다. 커뮤니티는 Django보다 작지만 Flask 역시 활발하게 활동 중이며 꾸준히 성장하고 있습니다. 

2. BI 도구 
- 웹 프레임워크에서 사용했을 때, 충돌이 없고 매끄럽게 잘 보였으면 좋겠음
- Dash (by plotly), Streamlit, Apache Superset , Metabase, Redash 에서 고민하다가, Flask와 통합 용이성이 제일 좋은 Dash 선택

3. DB
- OpenAPI 로 가져온 데이터를 저장하기 위한 용도 
- **AWS RDS (PostgreSQL)** 선택: 안정적이고 확장 가능한 클라우드 데이터베이스

# 구조
```
project_root/
│
├── app/ # Flask + Dash 웹 애플리케이션 관련 코드
│ ├── __init__.py # Flask 앱 초기화 및 Dash 연동 설정
│ ├── routes.py # Flask API 엔드포인트 정의 (예: 데이터 요청용)
│ ├── dash_app.py # Dash 대시보드 UI 및 콜백 정의
│ ├── data_service.py # 데이터 저장 및 조회 서비스
│ ├── static/ # CSS, JS, 이미지 등 정적 파일
│ └── templates/ # HTML 템플릿 파일 (Flask용)
│
├── config/ # 설정 파일(환경 변수, API 키, S3 버킷 이름 등)
│ ├── config.py # 파이썬 설정 스크립트
│ ├── database.py # AWS RDS 연결 및 데이터베이스 모델
│ └── env_example.txt # 환경 변수 설정 예시
│
├── scripts/ # 데이터 수집, 전처리, S3 업로드 스크립트
│ ├── fetch_data.py # Open API 호출해서 데이터 수집 모듈
│ ├── process_data.py # 수집 후 전처리 및 저장 관련 코드
│ ├── data_collector.py # 주기적 데이터 수집 및 저장
│ └── upload_s3.py # Amazon S3 업로드/다운로드 함수 및 스크립트
│
├── data/ # 데이터 관련 (임시 저장, raw/processed 구분 가능)
│ ├── raw/ # API로부터 수신한 원본 데이터 저장(필요시)
│ ├── processed/ # 분석/대시보드용으로 가공한 데이터 저장(가능하면 S3 연결)
│ └── downloads/ # API 요청 등 임시 파일 다운로드 저장용
│
├── tests/ # 단위 테스트 및 통합 테스트 코드
│
├── requirements.txt # 프로젝트 의존성 패키지 목록
├── run.py # 서버 실행 스크립트 (Flask 앱 실행)
└── README.md # 프로젝트 설명 및 사용법 문서
```

## 🗄️ 데이터베이스 스키마

### UserInfo 테이블
- `id`: 기본 키
- `ouid`: FC온라인 사용자 ID (고유)
- `nickname`: 사용자 닉네임
- `level`: 사용자 레벨
- `rank_tier`: 랭크 티어
- `rank_grade`: 랭크 등급
- `rank_point`: 랭크 포인트
- `created_at`: 생성 시간
- `updated_at`: 업데이트 시간

### MatchInfo 테이블
- `id`: 기본 키
- `match_id`: 매치 ID (고유)
- `ouid`: 사용자 ID
- `match_date`: 매치 날짜
- `match_type`: 매치 타입
- `match_result`: 매치 결과 (승/패/무)
- `match_data`: 전체 매치 데이터 (JSON)
- `created_at`: 생성 시간

### MatchDetail 테이블
- `id`: 기본 키
- `match_id`: 매치 ID
- `ouid`: 사용자 ID
- `player_stats`: 플레이어 통계 (JSON)
- `team_stats`: 팀 통계 (JSON)
- `created_at`: 생성 시간

## 🚀 새로운 API 엔드포인트

### 데이터베이스 조회 API
- `GET /api/db/user/<nickname>`: 사용자 정보 조회 (DB 우선, 없으면 API 호출)
- `GET /api/db/matches/<ouid>`: 사용자 매치 기록 조회
- `POST /api/db/matches/<ouid>/refresh`: 최신 매치 데이터 업데이트
- `GET /api/db/match/<match_id>/detail`: 매치 상세 정보 조회
- `GET /api/db/stats`: 데이터베이스 통계 정보

### 웹 대시보드
- `/database-dashboard`: 데이터베이스 상태 및 통계 대시보드

## ⚙️ 설정 방법

### 1. 환경 변수 설정
`config/env_example.txt` 파일을 참고하여 `.env` 파일 생성:

```bash
# AWS RDS 설정
DB_HOST=your-rds-endpoint.region.rds.amazonaws.com
DB_PORT=5432
DB_NAME=fconline_db
DB_USER=your_username
DB_PASSWORD=your_password

# FC온라인 API 설정
FCONLINE_API_KEY=your_api_key
```

### 2. 데이터베이스 초기화
```bash
python -c "from config.database import init_database; init_database()"
```

### 3. 데이터 수집기 실행
```bash
python scripts/data_collector.py
```

## 📊 데이터 수집 스케줄

- **전체 데이터 수집**: 매일 새벽 2시
- **데이터 업데이트**: 6시간마다
- **일일 보고서**: 매일 23:59

## 🔧 할일
1. 8/8 : 웹에서 닉네임을 입력하면 해당 닉네임을 해당으로 ouid 값을 얻어서 ouid 값을 가지고 user_info api를 한번 더 호출하여 정보를 가져옴
1) 웹에서 닉네임을 입력하는 web 생성
2) 닉네임 입력받은 값을 open api 로 하여 ouid 값 얻기
3) ouid 값 얻은 json을 파싱해서 user_info open api 실행
4) 얻은 값 웹에 뿌리기

2. 8/11 
1) 매치 목록 조회 - 사용자의 경기 기록 가져오기
2) 매치 상세 분석 - 개별 경기 결과 분석
3) 웹 배치 재구조
4) 매치 값 JSON으로 저장  
5) git 생성 

3. 8/19 
1) 데이터베이스 연동 - AWS RDS 연결 ✅
2) Dash 대시보드 - 시각화 차트 추가 ✅

4. 8/20 
1) 대시보드 사용자 추가 부분 수정 
2) 자동 데이터 수집 및 저장 
3) 데이터베이스 대시보드 구현 
4) WEB에서 AWS-RDS 데이터 가져오도록 변경 

5. 8/25
1) active_users.json에 있는 유저 이름을 기반으로 user_info, match 데이터 가져오기 완료
2) 1) 에서 가져온 데이터들 AWS RDS에 INSERT 완료



## 🎯 다음 단계
1) WEB에서 띄우는 데이터들 RDS에서 가져오도록 변경
2) 폴더 구조 변경 (현재 뒤죽박죽)
3) 심플하게 구조 변경 필요 (현재 뭐가 많아서 복잡함)
4) 필요없는 함수들 삭제 필요

추상적  
1. **성능 최적화**: 데이터베이스 인덱싱 및 쿼리 최적화
2. **캐싱 시스템**: Redis를 활용한 데이터 캐싱
3. **모니터링**: 데이터 수집 상태 및 오류 모니터링
4. **백업 시스템**: 자동 데이터베이스 백업 및 복구
5. **API 제한 관리**: FC온라인 API 호출 제한 준수 및 최적화
