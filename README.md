# ⚔️ DNF Guide

나와 초대한 사람들을 위한 던전앤파이터 캐릭터 검색 사이트.

**현재 버전: v.3** · 2026.12.27

---

## 🌐 실행하기

### 내 PC (Windows)

1. Node.js 22 이상 설치
2. 저장소를 내려받거나 ZIP을 풀고 `start.bat` 더블클릭
3. 처음 실행 시 열린 `.env` 파일에 발급받은 네오플 API 키와 12자 이상의 공통 비밀번호를 입력하고 저장
4. 브라우저에서 **http://127.0.0.1:3000/** 접속

다른 운영체제에서는 `.env.example`을 `.env`로 복사하여 설정한 다음 `npm start`를 실행합니다. 별도의 패키지 설치는 필요 없습니다.

### 외부 PC

항상 켜져 있는 HTTPS 호스팅에 백엔드까지 배포하면 같은 주소로 접속할 수 있습니다.
정적 GitHub Pages만으로는 서버 키·비밀번호를 안전하게 보호할 수 없으므로 사용하지 않습니다.
서버 환경변수에 `NEOPLE_API_KEY`와 `SITE_PASSWORD`를 등록한 후 이용하세요.
ChatGPT Site로 배포한 경우 초기 소유자 전용 상태를 유지하며, 공통 비밀번호 설정 및 공유 권한 변경 후 초대받은 사용자가 이용할 수 있습니다.

- API Key 발급: [네오플 개발자센터](https://developers.neople.co.kr/contents/apiDocs/df)
- 비밀번호는 12~256자, 예측하기 어려운 값을 권장합니다.
- 비밀값이 포함된 `.env`는 절대 GitHub에 올리지 마세요.
- 로그인 시도 및 API 요청 제한은 실행 인스턴스 기준이며, 대규모 공개 서비스용으로 설계되지 않았습니다.

---

## 🧭 API 구현 현황

| 번호 | 기능 | 상태 |
| --- | --- | --- |
| 01 | 서버 목록 | ✅ 구현 |
| 02 | 캐릭터 검색 | ✅ 구현 |
| 03 | 캐릭터 기본 정보 | ⏳ 다음 작업 |
| 04–15 | 캐릭터 타임라인·능력치·장비 등 | ⏳ 순차 구현 |

공식 문서: [던전앤파이터 API Docs](https://developers.neople.co.kr/contents/apiDocs/df)

## 🗂️ 프로젝트 구조

```text
DNF-Guide/
├── frontend/index.html    # 화면 (HTML/CSS/JS)
├── backend/api.mjs       # 인증 및 네오플 API 프록시
├── server.mjs            # 로컬 웹 서버
├── scripts/build.mjs     # Worker 배포 빌드
├── tests/api.test.mjs    # API 테스트
├── .env.example         # 설정 예시
├── start.bat            # Windows 실행
└── README.md
```

`npm test`로 자동 테스트, `npm run build`로 Worker 배포 파일을 생성합니다.

---

## 📅 날짜별 업데이트 기록

<details open>
<summary><b>📅 2026.12.27</b> — v.1 → v.3</summary>

<details open>
<summary><b>✨ v.3 — 일반 HTML 웹사이트 전환</b></summary>

#### ✨ 신규
- HTML/CSS/JavaScript 단일 화면과 Node.js/Worker 백엔드
- 공통 비밀번호 로그인 및 로그아웃 (8시간 서명 세션)
- API 01 서버 목록, API 02 캐릭터 검색 (전체 서버 / 완전 일치 / 이름 포함)
- 검색 결과에 캐릭터명, 서버, 직업, 전직, 레벨, 명성 표시
- Windows 실행 바로가기 `start.bat`

#### 🔧 개선
- Streamlit 및 Python 실행 파일 제거 (이전 버전은 Git 기록에 보존)
- 서버 목록 1시간, 동일 검색 1분 캐시 및 요청 제한
- API 키·비밀번호를 환경변수에만 보관; 미설정 상태에서는 검색 차단
- 공식 API 형식에 맞춰 검색 옵션 정리
- 로그인, 캐싱, 한글 검색 인코딩, 오류 처리 자동 테스트 추가

#### 🧪 검증
- 모의 네오플 응답 기반 자동 테스트 통과. 실제 API 응답은 발급 키를 등록한 후 확인 필요.

</details>

<details>
<summary><b>✨ v.2 — 서버 목록 · 캐릭터 검색 웹 화면</b></summary>

#### ✨ 신규
- **🌐 웹 앱 화면 구성**: Streamlit으로 브라우저에서 사용하는 단일 화면을 구성했습니다.
- **🗺️ 서버 목록**: 공식 API 01번으로 서버 목록을 불러옵니다.
- **🔍 캐릭터 검색**: 공식 API 02번으로 선택한 서버의 캐릭터를 검색합니다.
- **🎛️ 검색 방식 선택**: 포함·완전 일치·앞부분·뒷부분 검색을 지원합니다.
- **📋 결과 표시**: 캐릭터명, 직업, 전직, 레벨, 명성, 길드 정보를 표시합니다.
- **🚀 배포 안내**: Streamlit 배포 버튼과 Secrets 설정 방법을 추가했습니다.

#### 🔧 개선
- API Key를 코드에서 분리해 Streamlit Secrets 또는 환경변수로 관리합니다.
- 서버 목록은 1시간 캐시해 불필요한 반복 호출을 줄입니다.
- 검색 버튼을 눌렀을 때만 캐릭터 검색 API를 호출합니다.

</details>

<details>
<summary><b>📦 v.1 — 프로젝트 기본 구성</b></summary>

- GitHub 저장소 및 기본 프로젝트 파일 생성
- Python·Streamlit 실행 환경 구성
- Neople API 요청 공통 모듈 작성

</details>
</details>

---

<p align="center">DNF Guide · 개인용 던전앤파이터 도우미</p>

