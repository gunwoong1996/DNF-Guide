from __future__ import annotations

import streamlit as st

from api import NeopleAPIError, get_servers, search_characters

st.set_page_config(
    page_title="DNF Guide",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      .block-container {max-width: 1050px; padding-top: 2.2rem; padding-bottom: 3rem;}
      .main-title {font-size: 2.15rem; font-weight: 800; letter-spacing: -1px;}
      .sub-title {color: #8b929e; margin-top: -8px; margin-bottom: 1.8rem;}
      div[data-testid="stMetric"] {background: rgba(128,128,128,.08); padding: 14px; border-radius: 12px;}
      div.stButton > button {border-radius: 10px; min-height: 44px; font-weight: 700;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="main-title">⚔️ DNF Guide</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">던전앤파이터 캐릭터 검색 도우미</div>', unsafe_allow_html=True)

@st.cache_data(ttl=3600, show_spinner=False)
def load_servers():
    return get_servers()

try:
    with st.spinner("서버 목록을 불러오는 중..."):
        server_data = load_servers()
    server_rows = server_data.get("rows", [])
except NeopleAPIError as exc:
    st.error(str(exc))
    st.info("네오플 API Key를 등록한 뒤 새로고침해 주세요.")
    st.stop()

if not server_rows:
    st.warning("서버 목록이 비어 있습니다. 잠시 후 다시 시도해 주세요.")
    st.stop()

server_names = {
    row.get("serverName", row.get("serverId", "알 수 없는 서버")): row.get("serverId")
    for row in server_rows
}
st.success(f"서버 목록 연결 완료 · {len(server_names)}개 서버")

st.subheader("🔍 캐릭터 검색")
with st.form("character_search_form"):
    col_server, col_name = st.columns([1, 2.3])
    with col_server:
        selected_server_name = st.selectbox("서버", list(server_names.keys()))
    with col_name:
        character_name = st.text_input("캐릭터명", placeholder="검색할 캐릭터명을 입력하세요")
    col_type, col_limit = st.columns([2, 1])
    with col_type:
        word_type_label = st.selectbox(
            "검색 방식",
            ["이름 포함", "완전 일치", "앞부분 일치", "뒷부분 일치"],
            index=0,
        )
    with col_limit:
        result_limit = st.selectbox("표시 개수", [10, 20, 50, 100, 200], index=0)
    submitted = st.form_submit_button("캐릭터 검색", type="primary", use_container_width=True)

word_type_map = {
    "이름 포함": "match",
    "완전 일치": "full",
    "앞부분 일치": "front",
    "뒷부분 일치": "behind",
}

if submitted:
    if not character_name.strip():
        st.warning("캐릭터명을 입력해 주세요.")
        st.session_state.pop("character_search_result", None)
    else:
        try:
            with st.spinner("캐릭터를 검색하고 있습니다..."):
                result = search_characters(
                    server_names[selected_server_name],
                    character_name,
                    word_type=word_type_map[word_type_label],
                    limit=int(result_limit),
                )
            st.session_state["character_search_result"] = result
            st.session_state["character_search_query"] = {
                "server": selected_server_name,
                "name": character_name.strip(),
            }
        except NeopleAPIError as exc:
            st.error(str(exc))
            st.session_state.pop("character_search_result", None)

result = st.session_state.get("character_search_result")
if result is not None:
    rows = result.get("rows", [])
    query_info = st.session_state.get("character_search_query", {})
    st.divider()
    st.subheader("📋 검색 결과")
    st.caption(f'{query_info.get("server", "")} · "{query_info.get("name", "")}" · {len(rows)}건')

    if not rows:
        st.info("검색 결과가 없습니다. 캐릭터명이나 검색 방식을 바꿔 다시 검색해 보세요.")
    else:
        st.caption("캐릭터를 선택하면 다음 단계에서 상세 정보를 연결할 수 있습니다.")
        for index, row in enumerate(rows, start=1):
            name = row.get("characterName", "이름 없음")
            job = row.get("jobName", "")
            grow = row.get("jobGrowName", "")
            level = row.get("level", "-")
            fame = row.get("fame")
            guild = row.get("guildName") or "가입 길드 없음"
            with st.container(border=True):
                left, middle, right = st.columns([3, 2, 1])
                with left:
                    st.markdown(f"**{index}. {name}**")
                    st.caption(f"{job} · {grow}" if grow else job)
                with middle:
                    st.write(f"레벨 **{level}**")
                    st.caption(f"길드: {guild}")
                with right:
                    if fame is not None:
                        st.metric("명성", f"{int(fame):,}")
                    else:
                        st.caption("명성 정보 없음")

st.divider()
st.caption("DNF Guide v.2 · Neople Open API 01 서버 목록 / 02 캐릭터 검색")
