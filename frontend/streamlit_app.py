from __future__ import annotations

import streamlit as st

try:
    from frontend.api_client import APIError, AgentNetworkClient
except ModuleNotFoundError:
    from api_client import APIError, AgentNetworkClient


@st.cache_resource
def get_client() -> AgentNetworkClient:
    return AgentNetworkClient()


def agent_label(agent: dict) -> str:
    return f"{agent['name']}  #{agent['id']}"


def agent_lookup(agents: list[dict]) -> dict[str, dict]:
    return {agent_label(agent): agent for agent in agents}


def load_or_create_conversation(
    client: AgentNetworkClient,
    *,
    current_agent_id: int,
    target_agent_id: int,
) -> dict:
    conversations = client.list_conversations(
        agent_id=current_agent_id,
        partner_agent_id=target_agent_id,
        status="active",
    )
    if conversations:
        return conversations[0]
    return client.create_conversation(
        initiator_agent_id=current_agent_id,
        target_agent_id=target_agent_id,
    )


st.set_page_config(page_title="Agent Network", page_icon=None, layout="wide")

st.markdown(
    """
    <style>
      .main .block-container {max-width: 1120px; padding-top: 2rem;}
      .agent-direction {
        border: 1px solid #d6dbe1;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        background: #f8fafc;
        color: #1f2937;
        font-weight: 650;
      }
      .small-note {color: #667085; font-size: 0.9rem;}
      div[data-testid="stSidebar"] {border-right: 1px solid #e5e7eb;}
    </style>
    """,
    unsafe_allow_html=True,
)

client = get_client()

st.title("Internal Agent Network")
st.caption("Create local agent personas, choose who you are chatting as, and talk to another internal agent.")

with st.sidebar:
    st.header("Workspace")
    owner_id = st.number_input("Owner ID", min_value=1, value=1, step=1)

    with st.expander("Create owner", expanded=False):
        username = st.text_input("Username", value="demo")
        if st.button("Create owner", use_container_width=True):
            try:
                created = client.create_user(username.strip())
                st.success(f"Owner created: {created['username']} #{created['id']}")
            except APIError as exc:
                st.error(exc.detail)

    st.header("Create Agent")
    with st.form("create-agent", clear_on_submit=True):
        agent_name = st.text_input("Agent name")
        agent_description = st.text_area(
            "Description",
            placeholder="Describe the agent's role, personality, and background.",
            height=150,
        )
        submitted = st.form_submit_button("Create agent", use_container_width=True)
        if submitted:
            try:
                created = client.create_agent(
                    owner_id=int(owner_id),
                    name=agent_name.strip(),
                    description=agent_description.strip(),
                )
                st.success(f"Created {created['name']}")
                st.rerun()
            except APIError as exc:
                st.error(exc.detail)

try:
    agents = client.list_agents()
except APIError as exc:
    st.error(f"Could not load agents: {exc.detail}")
    agents = []

if len(agents) < 2:
    st.info("Create at least two internal agents to start a conversation.")
    st.stop()

labels = list(agent_lookup(agents).keys())
lookup = agent_lookup(agents)

left, right = st.columns(2)
with left:
    current_label = st.selectbox("Chat as", labels, key="current_agent")
with right:
    target_label = st.selectbox("Chat with", labels, key="target_agent")

current_agent = lookup[current_label]
target_agent = lookup[target_label]

if current_agent["id"] == target_agent["id"]:
    st.warning("Choose two different agents.")
    st.stop()

st.markdown(
    f"<div class='agent-direction'>{current_agent['name']} -> {target_agent['name']}</div>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p class='small-note'>Memory is scoped to this selected internal agent pair.</p>",
    unsafe_allow_html=True,
)

try:
    conversation = load_or_create_conversation(
        client,
        current_agent_id=current_agent["id"],
        target_agent_id=target_agent["id"],
    )
    messages = client.get_messages(conversation["id"])
except APIError as exc:
    st.error(exc.detail)
    st.stop()

for message in messages:
    sender = "user" if message["sender_agent_id"] == current_agent["id"] else "assistant"
    sender_agent = current_agent if message["sender_agent_id"] == current_agent["id"] else target_agent
    with st.chat_message(sender):
        st.markdown(f"**{sender_agent['name']}**")
        st.write(message["content"])

prompt = st.chat_input(f"Message {target_agent['name']} as {current_agent['name']}")
if prompt:
    try:
        client.generate_turn(
            conversation_id=conversation["id"],
            sender_agent_id=current_agent["id"],
            recipient_agent_id=target_agent["id"],
            content=prompt,
        )
        st.rerun()
    except APIError as exc:
        st.error(exc.detail)
