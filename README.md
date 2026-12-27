# DNF Guide

나만의 던전앤파이터 정보·캐릭터 관리 사이트입니다. Neople Open API를 사용합니다.

## 현재 버전
**v.1** — 2026-12-27

## 주요 기능
- 던파 서버 목록 조회
- 서버별 캐릭터 검색
- 캐릭터 기본 정보, 타임라인, 능력치 조회
- 장착 장비·아바타·크리쳐·서약·안개 융화 조회
- 스킬 스타일 및 버프 강화 장비·아바타·크리쳐 조회
- 캐릭터 명성 검색

## 기술 스택
- Python
- Streamlit
- Requests
- Neople Dungeon & Fighter Open API

## 실행 방법
1. Python 3.10 이상을 설치합니다.
2. 의존성을 설치합니다.
   ```bash
   pip install -r requirements.txt
   ```
3. Neople API Key를 환경변수 `NEOPLE_API_KEY`로 등록합니다.

   Windows PowerShell:
   ```powershell
   $env:NEOPLE_API_KEY="발급받은_API_KEY"
   ```

   또는 프로젝트 루트에 `.streamlit/secrets.toml` 파일을 만들고 다음을 입력합니다.
   ```toml
   NEOPLE_API_KEY = "발급받은_API_KEY"
   ```

4. 실행합니다.
   ```bash
   streamlit run app.py
   ```

## 구현 API (공식 문서 01~15)
| 번호 | API | 경로 |
|---:|---|---|
| 01 | 서버 정보 | `/df/servers` |
| 02 | 캐릭터 검색 | `/df/servers/{serverId}/characters` |
| 03 | 캐릭터 기본 정보 | `/df/servers/{serverId}/characters/{characterId}` |
| 04 | 캐릭터 타임라인 | `/df/servers/{serverId}/characters/{characterId}/timeline` |
| 05 | 캐릭터 능력치 | `/df/servers/{serverId}/characters/{characterId}/status` |
| 06 | 장착 장비 | `/df/servers/{serverId}/characters/{characterId}/equip/equipment` |
| 07 | 장착 아바타 | `/df/servers/{serverId}/characters/{characterId}/equip/avatar` |
| 08 | 장착 크리쳐 | `/df/servers/{serverId}/characters/{characterId}/equip/creature` |
| 09 | 장착 서약 | `/df/servers/{serverId}/characters/{characterId}/equip/oath` |
| 10 | 안개 융화 | `/df/servers/{serverId}/characters/{characterId}/equip/mist-assimilation` |
| 11 | 스킬 스타일 | `/df/servers/{serverId}/characters/{characterId}/skill/style` |
| 12 | 버프 강화 장착 장비 | `/df/servers/{serverId}/characters/{characterId}/skill/buff/equip/equipment` |
| 13 | 버프 강화 장착 아바타 | `/df/servers/{serverId}/characters/{characterId}/skill/buff/equip/avatar` |
| 14 | 버프 강화 장착 크리쳐 | `/df/servers/{serverId}/characters/{characterId}/skill/buff/equip/creature` |
| 15 | 캐릭터 명성 검색 | `/df/servers/{serverId}/characters-fame` |

## 버전 및 업데이트 기록

### v.1 — 2026-12-27
- 프로젝트 최초 생성
- README 및 실행 방법 작성
- 공식 API 문서 01~15번 호출 모듈 구현
- Streamlit 기반 캐릭터 검색·상세 조회 화면 추가
- API Key를 코드에 직접 저장하지 않고 환경변수/Streamlit Secrets로 관리

## 참고 링크
- [Neople Dungeon & Fighter API Docs](https://developers.neople.co.kr/contents/apiDocs/df)
- [DNF Guide GitHub](https://github.com/gunwoong1996/DNF-Guide)

## 보안
- API Key를 소스 코드, README, GitHub 커밋에 올리지 마세요.
- `.streamlit/secrets.toml`은 Git에서 제외됩니다.
