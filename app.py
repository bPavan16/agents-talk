import html as _html
import sqlite3
import sys
from pathlib import Path

import streamlit as st

# ensure project root is on the path when launched via `streamlit run app.py`
sys.path.insert(0, str(Path(__file__).parent))

DB_PATH = Path("logs/conversations.db")

AGENT_COLORS = {
    "researcher": "#0ea5e9",
    "writer":     "#22c55e",
    "debater":    "#ef4444",
    "philosopher":"#a855f7",
    "explorer":   "#f59e0b",
    "moderator":  "#3b82f6",
}
AGENT_ICONS = {
    "researcher": "🔬",
    "writer":     "✍️",
    "debater":    "⚔️",
    "philosopher":"🧠",
    "explorer":   "🧭",
    "moderator":  "⚖️",
}

# ── page config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Agents Talk",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  .agent-card {
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 14px;
    border-left: 5px solid;
    background: rgba(255,255,255,0.04);
  }
  .agent-name {
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 5px;
  }
  .agent-meta {
    font-size: 11px;
    opacity: 0.45;
    margin-bottom: 10px;
  }
  .agent-content { font-size: 15px; line-height: 1.7; }
  .round-divider {
    text-align: center;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 3px;
    text-transform: uppercase;
    opacity: 0.35;
    margin: 28px 0 18px;
  }
</style>
""", unsafe_allow_html=True)

# ── session state defaults ────────────────────────────────────────────────────

for key, default in [
    ("mode", "welcome"),          # welcome | running | viewing
    ("selected_conv_id", None),
    ("pending_topic", ""),
    ("pending_rounds", 3),
]:
    if key not in st.session_state:
        st.session_state[key] = default

# ── db helpers ────────────────────────────────────────────────────────────────

def db_ok() -> bool:
    return DB_PATH.exists()


def get_conversations() -> list[dict]:
    if not db_ok():
        return []
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, topic, start_time, total_rounds "
        "FROM conversations ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_messages(conv_id: int) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT sender, content, provider, model, prompt_tokens, "
        "completion_tokens, total_tokens, latency, round_number, timestamp "
        "FROM messages WHERE conversation_id = ? ORDER BY id",
        (conv_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ── rendering helpers ─────────────────────────────────────────────────────────

def agent_card_html(msg: dict) -> str:
    color = AGENT_COLORS.get(msg["sender"], "#6b7280")
    icon  = AGENT_ICONS.get(msg["sender"], "🤖")
    name  = msg["sender"].capitalize()
    meta  = (f"model: {msg['model']} &nbsp;·&nbsp; "
             f"{msg['total_tokens']} tokens &nbsp;·&nbsp; {msg['latency']:.2f}s")
    body  = _html.escape(msg["content"]).replace("\n", "<br>")
    return (
        f'<div class="agent-card" style="border-color:{color};">'
        f'  <div class="agent-name" style="color:{color};">{icon} {name}</div>'
        f'  <div class="agent-meta">{meta}</div>'
        f'  <div class="agent-content">{body}</div>'
        f'</div>'
    )


def render_agent_card(container, msg: dict) -> None:
    container.markdown(agent_card_html(msg), unsafe_allow_html=True)

# ── sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🤖 Agents Talk")
    st.caption("Multi-agent AI discussion platform")
    st.divider()

    # ── New Discussion form ──────────────────────────────────────────────────
    st.markdown("### ▶ New Discussion")
    topic_input = st.text_area(
        "Topic",
        placeholder="e.g. Should AI systems be given legal rights?",
        height=90,
        label_visibility="collapsed",
    )
    rounds_input = st.slider("Rounds", min_value=1, max_value=5, value=3)

    start_clicked = st.button("🚀 Start Discussion", use_container_width=True,
                              disabled=st.session_state.mode == "running")

    if start_clicked:
        if not topic_input.strip():
            st.warning("Please enter a topic first.")
        else:
            st.session_state.mode = "running"
            st.session_state.pending_topic = topic_input.strip()
            st.session_state.pending_rounds = rounds_input
            st.rerun()

    st.divider()

    # ── Past Conversations ───────────────────────────────────────────────────
    st.markdown("### 📚 Past Conversations")
    conversations = get_conversations()
    if not conversations:
        st.caption("No conversations yet.")
    else:
        for conv in conversations:
            label = f"#{conv['id']} — {conv['topic'][:35]}{'…' if len(conv['topic']) > 35 else ''}"
            is_active = (
                st.session_state.mode == "viewing"
                and st.session_state.selected_conv_id == conv["id"]
            )
            if st.button(
                label,
                use_container_width=True,
                key=f"conv_{conv['id']}",
                type="primary" if is_active else "secondary",
                disabled=st.session_state.mode == "running",
            ):
                st.session_state.mode = "viewing"
                st.session_state.selected_conv_id = conv["id"]
                st.rerun()

# ── main area — welcome ───────────────────────────────────────────────────────

if st.session_state.mode == "welcome":
    st.markdown("# Welcome to Agents Talk")
    st.markdown(
        "Enter a topic in the sidebar and click **Start Discussion** to watch "
        "five AI agents debate, research, write, philosophize, and explore — "
        "then read the moderator's final synthesis.\n\n"
        "Past conversations appear in the sidebar once you've run a discussion."
    )
    st.info("💡 Make sure `GEMINI_API_KEY` and `OPENAI_API_KEY` are set in `.env` before starting.")

# ── main area — running ───────────────────────────────────────────────────────

elif st.session_state.mode == "running":
    topic  = st.session_state.pending_topic
    rounds = st.session_state.pending_rounds

    st.markdown(f"# {topic}")
    st.caption(f"Running {rounds} round(s) · 5 agents")
    st.divider()

    # Live output area — each agent card is appended here as it arrives
    live_container = st.container()
    status_box = st.status("Discussion in progress…", expanded=False)

    _current_round = {"value": 0}

    def on_round_start(round_num: int, total: int) -> None:
        _current_round["value"] = round_num
        live_container.markdown(
            f'<div class="round-divider">── Round {round_num} of {total} ──</div>',
            unsafe_allow_html=True,
        )
        status_box.write(f"Round {round_num}/{total} …")

    def on_message(message) -> None:
        if message.round_number == 0:
            return
        render_agent_card(live_container, {
            "sender":       message.sender,
            "content":      message.content,
            "model":        message.model,
            "total_tokens": message.total_tokens,
            "latency":      message.latency,
        })

    # Run the discussion (blocking — callbacks stream output above)
    try:
        from agents.config import load_config
        from conversation.manager import ConversationManager

        config = load_config("config/agents.yaml")
        config.discussion_rounds = rounds
        manager = ConversationManager(config)
        state = manager.run(topic, on_round_start=on_round_start, on_message=on_message)

        # Show the moderator report inline
        if state.final_report:
            live_container.markdown("---")
            live_container.markdown("## ⚖️ Moderator — Final Report")
            live_container.markdown(state.final_report)

        status_box.update(label="Discussion complete ✅", state="complete", expanded=False)

        # Switch to viewing the just-saved conversation
        conv_id = getattr(state, "_conv_id", None)
        if conv_id:
            st.session_state.selected_conv_id = conv_id

        st.session_state.mode = "viewing"
        st.rerun()

    except Exception as exc:
        status_box.update(label=f"Error: {exc}", state="error")
        st.error(f"Discussion failed: {exc}")
        st.session_state.mode = "welcome"

# ── main area — viewing ───────────────────────────────────────────────────────

elif st.session_state.mode == "viewing":
    conv_id = st.session_state.selected_conv_id
    if conv_id is None:
        st.session_state.mode = "welcome"
        st.rerun()

    # fetch from db
    conversations = get_conversations()
    conv = next((c for c in conversations if c["id"] == conv_id), None)
    if conv is None:
        st.error("Conversation not found.")
        st.stop()

    messages   = get_messages(conv_id)
    discussion = [m for m in messages if m["round_number"] > 0]
    mod_msg    = next((m for m in messages if m["sender"] == "moderator"), None)

    # Header metrics
    st.markdown(f"# {conv['topic']}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rounds", conv["total_rounds"])
    c2.metric("Agents", len({m["sender"] for m in discussion}))
    c3.metric("Total Tokens", sum(m["total_tokens"] for m in messages))
    c4.metric("Total Latency", f"{sum(m['latency'] for m in messages):.1f}s")
    st.divider()

    tab_disc, tab_report, tab_metrics = st.tabs(["💬 Discussion", "📋 Final Report", "📊 Metrics"])

    # ── Discussion tab ───────────────────────────────────────────────────────
    with tab_disc:
        if not discussion:
            st.info("No messages.")
        else:
            cur_round = 0
            for msg in discussion:
                if msg["round_number"] != cur_round:
                    cur_round = msg["round_number"]
                    st.markdown(
                        f'<div class="round-divider">── Round {cur_round} of {conv["total_rounds"]} ──</div>',
                        unsafe_allow_html=True,
                    )
                st.markdown(agent_card_html(msg), unsafe_allow_html=True)

    # ── Final Report tab ─────────────────────────────────────────────────────
    with tab_report:
        if mod_msg:
            color = AGENT_COLORS["moderator"]
            st.markdown(
                f'<span style="color:{color};font-size:12px;font-weight:700;">⚖️ MODERATOR &nbsp;·&nbsp; '
                f'model: {mod_msg["model"]} &nbsp;·&nbsp; {mod_msg["total_tokens"]} tokens &nbsp;·&nbsp; '
                f'{mod_msg["latency"]:.2f}s</span>',
                unsafe_allow_html=True,
            )
            st.markdown("---")
            st.markdown(mod_msg["content"])
        else:
            st.info("No moderator report available.")

    # ── Metrics tab ──────────────────────────────────────────────────────────
    with tab_metrics:
        import pandas as pd

        by_agent: dict[str, dict] = {}
        for m in discussion:
            s = m["sender"]
            if s not in by_agent:
                by_agent[s] = {
                    "turns": 0, "prompt_tokens": 0, "completion_tokens": 0,
                    "total_tokens": 0, "latency": 0.0,
                    "model": m["model"], "provider": m["provider"],
                }
            by_agent[s]["turns"]             += 1
            by_agent[s]["prompt_tokens"]     += m["prompt_tokens"]
            by_agent[s]["completion_tokens"] += m["completion_tokens"]
            by_agent[s]["total_tokens"]      += m["total_tokens"]
            by_agent[s]["latency"]           += m["latency"]

        st.markdown("### Per-Agent Breakdown")
        cols = st.columns(len(by_agent)) if by_agent else []
        for col, (agent, stats) in zip(cols, by_agent.items()):
            color = AGENT_COLORS.get(agent, "#6b7280")
            icon  = AGENT_ICONS.get(agent, "🤖")
            with col:
                st.markdown(
                    f"<span style='color:{color};font-weight:700;font-size:13px;'>"
                    f"{icon} {agent.capitalize()}</span>",
                    unsafe_allow_html=True,
                )
                st.metric("Tokens", stats["total_tokens"])
                st.metric("Latency", f"{stats['latency']:.2f}s")
                st.caption(f"Provider: {stats['provider']}")
                st.caption(f"Model: {stats['model']}")

        st.divider()
        st.markdown("### Token Usage per Round")
        round_data: dict[int, dict[str, int]] = {}
        for m in discussion:
            r = m["round_number"]
            if r not in round_data:
                round_data[r] = {}
            round_data[r][m["sender"]] = m["total_tokens"]

        if round_data:
            df = pd.DataFrame(
                [{"Round": r, **tokens} for r, tokens in sorted(round_data.items())]
            ).set_index("Round").fillna(0).astype(int)
            st.bar_chart(df, color=[AGENT_COLORS.get(a, "#6b7280") for a in df.columns])

        st.divider()
        st.markdown("### All Messages")
        rows = [{
            "Round":             m["round_number"] if m["round_number"] > 0 else "—",
            "Agent":             m["sender"],
            "Provider":          m["provider"],
            "Model":             m["model"],
            "Prompt Tokens":     m["prompt_tokens"],
            "Completion Tokens": m["completion_tokens"],
            "Total Tokens":      m["total_tokens"],
            "Latency (s)":       round(m["latency"], 3),
            "Timestamp":         m["timestamp"][:19].replace("T", " "),
        } for m in messages]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
