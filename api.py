"""Neople Dungeon & Fighter Open API: server list and character search."""
from __future__ import annotations

import os
from typing import Any

import requests

BASE_URL = "https://api.neople.co.kr/df"
TIMEOUT = 20


class NeopleAPIError(RuntimeError):
    """Raised when the Neople API returns an error."""


def get_api_key() -> str:
    """Read API key from Streamlit secrets, then environment variables."""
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
            "Neople API Key가 설정되지 않았습니다. "
            "Streamlit Secrets 또는 NEOPLE_API_KEY 환경변수에 등록해 주세요."
        )

    query = dict(params or {})
    query["apikey"] = api_key

    try:
        response = requests.get(f"{BASE_URL}{path}", params=query, timeout=TIMEOUT)
        payload = response.json()
    except requests.Timeout as exc:
        raise NeopleAPIError("네오플 API 응답 시간이 초과됐습니다. 잠시 후 다시 시도해 주세요.") from exc
    except requests.RequestException as exc:
        raise NeopleAPIError(f"네오플 API 연결에 실패했습니다: {exc}") from exc
    except ValueError as exc:
        raise NeopleAPIError("네오플 API 응답을 JSON으로 읽지 못했습니다.") from exc

    if not response.ok:
        message = payload.get("message", response.text) if isinstance(payload, dict) else response.text
        raise NeopleAPIError(f"네오플 API 오류 (HTTP {response.status_code}): {message}")

    return payload


# API 01. 서버 목록
def get_servers() -> dict[str, Any]:
    return request_api("/servers")


# API 02. 캐릭터 검색
def search_characters(
    server_id: str,
    character_name: str,
    *,
    word_type: str = "match",
    limit: int = 10,
) -> dict[str, Any]:
    if word_type not in {"match", "full", "front", "behind"}:
        raise ValueError("지원하지 않는 검색 방식입니다.")
    if not 1 <= limit <= 200:
        raise ValueError("검색 결과 수는 1~200 사이여야 합니다.")

    return request_api(
        f"/servers/{server_id}/characters",
        {
            "characterName": character_name.strip(),
            "wordType": word_type,
            "limit": limit,
        },
    )
