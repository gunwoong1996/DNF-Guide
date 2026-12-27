"""Neople Dungeon & Fighter Open API client (official API docs 01-15)."""
from __future__ import annotations

import os
from typing import Any

import requests

BASE_URL = "https://api.neople.co.kr/df"
TIMEOUT = 20


class NeopleAPIError(RuntimeError):
    """Raised when the Neople API returns an error."""


def get_api_key() -> str:
    """Read API key from Streamlit secrets first, then environment."""
    try:
        import streamlit as st

        key = st.secrets.get("NEOPLE_API_KEY", "")
        if key:
            return str(key).strip()
    except Exception:
        pass
    return os.getenv("NEOPLE_API_KEY", "").strip()


def request_api(path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    api_key = get_api_key()
    if not api_key:
        raise NeopleAPIError(
            "Neople API Key가 없습니다. 환경변수 NEOPLE_API_KEY 또는 "
            ".streamlit/secrets.toml에 등록해 주세요."
        )

    query = dict(params or {})
    query["apikey"] = api_key
    url = f"{BASE_URL}{path}"

    try:
        response = requests.get(url, params=query, timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise NeopleAPIError(f"네오플 API 연결 실패: {exc}") from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise NeopleAPIError(f"API 응답을 JSON으로 해석하지 못했습니다. HTTP {response.status_code}") from exc

    if not response.ok:
        message = payload.get("message", response.text) if isinstance(payload, dict) else response.text
        raise NeopleAPIError(f"Neople API 오류 (HTTP {response.status_code}): {message}")

    return payload


# 01. 서버 정보
def get_servers() -> dict[str, Any]:
    return request_api("/servers")


# 02. 캐릭터 검색
def search_characters(
    server_id: str,
    character_name: str,
    *,
    job_id: str | None = None,
    job_grow_id: str | None = None,
    is_all_job_grow: bool = False,
    word_type: str = "match",
    limit: int = 10,
) -> dict[str, Any]:
    params: dict[str, Any] = {
        "characterName": character_name,
        "wordType": word_type,
        "limit": limit,
    }
    if job_id:
        params["jobId"] = job_id
    if job_grow_id:
        params["jobGrowId"] = job_grow_id
    if is_all_job_grow:
        params["isAllJobGrow"] = "true"
    return request_api(f"/servers/{server_id}/characters", params)


def _character_path(server_id: str, character_id: str) -> str:
    return f"/servers/{server_id}/characters/{character_id}"


# 03. 캐릭터 기본 정보
def get_character_info(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(_character_path(server_id, character_id))


# 04. 캐릭터 타임라인
def get_timeline(
    server_id: str,
    character_id: str,
    *,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 10,
    code: str | None = None,
    next_token: str | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {"limit": limit}
    if start_date:
        params["startDate"] = start_date
    if end_date:
        params["endDate"] = end_date
    if code:
        params["code"] = code
    if next_token:
        params["next"] = next_token
    return request_api(f"{_character_path(server_id, character_id)}/timeline", params)


# 05. 캐릭터 능력치
def get_status(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/status")


# 06. 장착 장비
def get_equipment(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/equip/equipment")


# 07. 장착 아바타
def get_avatar(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/equip/avatar")


# 08. 장착 크리쳐
def get_creature(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/equip/creature")


# 09. 장착 서약
def get_oath(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/equip/oath")


# 10. 안개 융화
def get_mist_assimilation(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/equip/mist-assimilation")


# 11. 스킬 스타일
def get_skill_style(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/skill/style")


# 12. 버프 강화 장착 장비
def get_buff_equipment(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/skill/buff/equip/equipment")


# 13. 버프 강화 장착 아바타
def get_buff_avatar(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/skill/buff/equip/avatar")


# 14. 버프 강화 장착 크리쳐
def get_buff_creature(server_id: str, character_id: str) -> dict[str, Any]:
    return request_api(f"{_character_path(server_id, character_id)}/skill/buff/equip/creature")


# 15. 캐릭터 명성 검색
def search_characters_by_fame(
    server_id: str,
    *,
    min_fame: int | None = None,
    max_fame: int | None = None,
    job_id: str | None = None,
    job_grow_id: str | None = None,
    is_all_job_grow: bool = False,
    is_buff: bool | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    params: dict[str, Any] = {"limit": limit}
    if min_fame is not None:
        params["minFame"] = min_fame
    if max_fame is not None:
        params["maxFame"] = max_fame
    if job_id:
        params["jobId"] = job_id
    if job_grow_id:
        params["jobGrowId"] = job_grow_id
    if is_all_job_grow:
        params["isAllJobGrow"] = "true"
    if is_buff is not None:
        params["isBuff"] = str(is_buff).lower()
    return request_api(f"/servers/{server_id}/characters-fame", params)


# All character detail APIs (03-14), called only after a user selects a character.
def get_all_character_details(server_id: str, character_id: str) -> dict[str, dict[str, Any]]:
    calls = {
        "기본 정보": lambda: get_character_info(server_id, character_id),
        "타임라인": lambda: get_timeline(server_id, character_id),
        "능력치": lambda: get_status(server_id, character_id),
        "장착 장비": lambda: get_equipment(server_id, character_id),
        "장착 아바타": lambda: get_avatar(server_id, character_id),
        "장착 크리쳐": lambda: get_creature(server_id, character_id),
        "장착 서약": lambda: get_oath(server_id, character_id),
        "안개 융화": lambda: get_mist_assimilation(server_id, character_id),
        "스킬 스타일": lambda: get_skill_style(server_id, character_id),
        "버프 강화 장비": lambda: get_buff_equipment(server_id, character_id),
        "버프 강화 아바타": lambda: get_buff_avatar(server_id, character_id),
        "버프 강화 크리쳐": lambda: get_buff_creature(server_id, character_id),
    }
    results: dict[str, dict[str, Any]] = {}
    for label, call in calls.items():
        try:
            results[label] = call()
        except NeopleAPIError as exc:
            results[label] = {"_error": str(exc)}
    return results
