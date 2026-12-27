# ⚔️ DNF Guide
나만의 던전앤파이터 캐릭터 검색 도우미

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/deploy?repository=gunwoong1996/DNF-Guide)

> 서버를 고르고 캐릭터명을 입력하면 네오플 공식 API에서 검색 결과를 보여주는 웹 앱입니다.

---

## 🚀 바로 실행하기

### 웹으로 실행
위 **Open in Streamlit** 버튼을 누르고 GitHub 저장소를 선택해 배포하세요.

배포 설정에서 **Advanced settings → Secrets**에 아래 내용을 입력해야 합니다.

```toml
NEOPLE_API_KEY = "발급받은_네오플_API_KEY"
```

저장하면 웹 앱이 실행됩니다. API Key는 README나 코드에 입력하지 마세요.

### 내 PC에서 실행
```bash
pip install -r requirements.txt
streamlit run app.py
```

API Key는 환경변수 `NEOPLE_API_KEY` 또는 `.streamlit/secrets.toml`에 등록합니다.

---

## 🧭 현재 구현 기능

<details open>
<summary><b>🔎 v.2 — 서버 목록 및 캐릭터 검색</b></summary>

- 네오플 API에서 서버 목록 불러오기
- 서버 선택
- 캐릭터명 검색
- 검색 방식 선택: 이름 포함 / 완전 일치 / 앞부분 일치 / 뒷부분 일치
- 검색 결과에서 캐릭터명, 직업, 전직, 레벨, 명성, 길드 표시
- 검색 결과가 없거나 API 오류가 발생하면 화면에 안내

</details>

<details>
<summary><b>⏳ 다음 업데이트 예정</b></summary>

- 캐릭터 상세 정보
- 능력치 및 장착 장비
- 아바타·크리쳐·스킬 스타일
- 버프 강화 정보
- 타임라인 및 명성 검색

</details>

---

## 🧩 사용 기술
- Python
- Streamlit
- Requests
- Neople Dungeon & Fighter Open API

## 🔐 API Key 발급 및 보안
1. [네오플 개발자센터](https://developers.neople.co.kr/contents/apiDocs/df)에서 API Key를 발급합니다.
2. Streamlit Secrets 또는 환경변수에 등록합니다.
3. API Key가 포함된 `.streamlit/secrets.toml`, `.env` 파일은 GitHub에 올리지 않습니다.

## 📚 공식 API 문서
[던전앤파이터 API Docs](https://developers.neople.co.kr/contents/apiDocs/df)

---

## 📅 날짜별 업데이트 기록

<details open>
<summary><b>📅 2026.12.27</b> — v.1 → v.2</summary>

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
