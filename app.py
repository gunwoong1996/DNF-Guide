from __future__ import annotations

import streamlit as st

from api import (
    NeopleAPIError,
    get_all_character_details,
    get_servers,
    search_characters,
    search_characters_by_fame,
)

st.set_page_config(page_title="DNF Guide", page_icon="⚔️", layout="wide")
st.title("⚔️ DNF Guide")
st.caption("Neople Open API 기반 던전앤파이터 개인 가이드")

@st.cache_data(ttl=3600, show_spinner=False)
def cached_servers():
    return get_servers()

try:
    server_payload = cached_servers()
    servers = server_payload.get("rows", [])
except NeopleAPIError as exc:
    st.error(str(exc))
    st.info("Neople API Key를 먼저 등록해 주세요. 설정 방법은 README.md를 참고하세요.")
    st.stop()

server_options = {s.get("serverName", s.get("serverId", "")): s.get("serverId") for s in servers}
if not server_options:
    st.warning("서버 목록을 불러오지 못했습니다.")
    st.stop()

tab_character, tab_fame = st.tabs(["캐릭터 검색", "명성 검색"])

with tab_character:
    left, right = st.columns([3, 1])
    with left:
        character_name = st.text_input("캐릭터명", placeholder="검색할 캐릭터명을 입력하세요")
    with right:
        selected_server_name = st.selectbox("서버", list(server_options.keys()))
    if st.button("캐릭터 검색", type="primary", use_container_width=True):
        if not character_name.strip():
            st.warning("캐릭터명을 입력해 주세요.")
        else:
            try:
                with st.spinner("캐릭터 검색 중..."):
                    result = search_characters(server_options[selected_server_name], character_name.strip())
                rows = result.get("rows", [])
                if not rows:
                    st.info("검색 결과가 없습니다.")
                else:
                    st.session_state["character_results"] = rows
                    st.session_state["search_server_id"] = server_options[selected_server_name]
            except NeopleAPIError as exc:
                st.error(str(exc))

    rows = st.session_state.get("character_results", [])
    if rows:
        labels = [
            f'{row.get("characterName", "이름 없음")} | {row.get("level", "?")}레벨 | {row.get("jobGrowName", row.get("jobName", ""))}'
            for row in rows
        ]
        selected_index = st.selectbox("조회할 캐릭터 선택", range(len(rows)), format_func=lambda i: labels[i])
        if st.button("캐릭터 상세 정보 조회", use_container_width=True):
            selected = rows[selected_index]
            with st.spinner("공식 API 03~14번 정보를 조회하고 있습니다..."):
                details = get_all_character_details(
                    st.session_state["search_server_id"], selected["characterId"]
                )
            st.session_state["character_details"] = details
            st.session_state["selected_character"] = selected

    details = st.session_state.get("character_details")
    selected = st.session_state.get("selected_character")
    if details and selected:
        st.subheader(selected.get("characterName", "캐릭터 상세"))
        st.write(
            f'{selected.get("serverName", "")} · {selected.get("jobGrowName", selected.get("jobName", ""))} · '
            f'{selected.get("level", "")}레벨'
        )
        for label, payload in details.items():
            with st.expander(label):
                if "_error" in payload:
                    st.warning(payload["_error"])
                else:
                    st.json(payload)

with tab_fame:
    st.write("공식 API 15번: 최근 90일 이내 접속한 110레벨 이상 캐릭터 대상")
    fame_server_name = st.selectbox("명성 검색 서버", list(server_options.keys()), key="fame_server")
    c1, c2, c3 = st.columns(3)
    with c1:
        min_fame = st.number_input("최소 명성", min_value=0, value=50000, step=500)
    with c2:
        max_fame = st.number_input("최대 명성", min_value=0, value=52000, step=500)
    with c3:
        fame_limit = st.number_input("결과 수", min_value=1, max_value=200, value=20)
    buff_filter = st.selectbox("직업 구분", ["전체", "버퍼만", "딜러만"])
    if st.button("명성 검색", type="primary"):
        if max_fame < min_fame:
            st.error("최대 명성은 최소 명성보다 커야 합니다.")
        elif max_fame - min_fame > 2000:
            st.error("네오플 API 명성 검색은 최대 명성 구간을 2,000 이내로 설정해야 합니다.")
        else:
            try:
                is_buff = True if buff_filter == "버퍼만" else False if buff_filter == "딜러만" else None
                with st.spinner("명성 검색 중..."):
                    fame_result = search_characters_by_fame(
                        server_options[fame_server_name],
                        min_fame=int(min_fame),
                        max_fame=int(max_fame),
                        is_buff=is_buff,
                        limit=int(fame_limit),
                    )
                st.session_state["fame_result"] = fame_result
            except NeopleAPIError as exc:
                st.error(str(exc))
    if "fame_result" in st.session_state:
        fame_rows = st.session_state["fame_result"].get("rows", [])
        if fame_rows:
            st.dataframe(fame_rows, use_container_width=True)
        else:
            st.info("검색 결과가 없습니다.")
        with st.expander("원본 JSON"):
            st.json(st.session_state["fame_result"])

st.divider()
st.caption("DNF Guide v.1 · API 문서 01~15")
