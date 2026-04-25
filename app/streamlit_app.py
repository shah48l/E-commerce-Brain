import streamlit as st
import requests
import time
from datetime import date

API_URL = "http://localhost:8000/api/v1"

# ── Page Config ───────────────────────────────────────
st.set_page_config(
    page_title="E-commerce Operations Brain",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #0f1117;
        color: #ffffff;
    }
    
    /* Cards */
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #252840);
        border: 1px solid #2e3250;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin: 5px;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #4f8ef7;
    }
    
    .metric-label {
        font-size: 0.85rem;
        color: #8892b0;
        margin-top: 4px;
    }

    /* Agent status cards */
    .agent-card {
        background: #1e2130;
        border-left: 4px solid #2e3250;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 6px 0;
        transition: all 0.3s ease;
    }

    .agent-card.active {
        border-left-color: #f7c948;
        background: #252218;
    }

    .agent-card.complete {
        border-left-color: #48f7a0;
        background: #182518;
    }

    /* Action cards */
    .action-card {
        background: #1e2130;
        border: 1px solid #2e3250;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }

    .action-high {
        border-left: 4px solid #f74848;
    }

    .action-medium {
        border-left: 4px solid #f7c948;
    }

    /* Root cause box */
    .root-cause-box {
        background: linear-gradient(135deg, #1a1f3a, #1e2540);
        border: 1px solid #3a4080;
        border-radius: 12px;
        padding: 24px;
        margin: 16px 0;
    }

    /* Severity badge */
    .badge-high {
        background: #f74848;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
    }

    .badge-medium {
        background: #f7c948;
        color: black;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
    }

    /* Incident card */
    .incident-card {
        background: #1e2130;
        border: 1px solid #2e3250;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }

    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Button styling */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    /* Divider */
    hr {
        border-color: #2e3250;
    }
</style>
""", unsafe_allow_html=True)


# ── Helper Functions ──────────────────────────────────
def render_metric(value, label, color="#4f8ef7"):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:{color}">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def render_agent_status(agents_status):
    agent_icons = {
        "sales": "📉",
        "inventory": "📦",
        "marketing": "📣",
        "support": "💬",
        "synthesis": "🧠",
        "memory": "💾",
        "actions": "🛠️"
    }
    for agent, status in agents_status.items():
        icon = agent_icons.get(agent, "🤖")
        css_class = "complete" if status == "✅" else "active" if status == "🔄" else "agent-card"
        st.markdown(f"""
        <div class="agent-card {css_class}">
            {icon} <strong>{agent.title()} Agent</strong>
            <span style="float:right">{status}</span>
        </div>
        """, unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧠 Operations Brain")
    st.markdown("*AI-powered e-commerce intelligence*")
    st.divider()

    st.markdown("### ⚙️ Settings")
    target_date = st.date_input(
        "Investigation Date",
        value=date(2025, 4, 5),
        help="Select the date to investigate"
    )

    st.divider()
    st.markdown("### 📋 Past Incidents")

    if st.button("🔄 Load History", use_container_width=True):
        with st.spinner("Loading..."):
            try:
                resp = requests.get(f"{API_URL}/incidents", timeout=10)
                if resp.status_code == 200:
                    st.session_state["incidents"] = resp.json()["incidents"]
                    st.success(f"Loaded {len(st.session_state['incidents'])} incidents")
            except Exception as e:
                st.error(f"Failed: {e}")

    if "incidents" in st.session_state:
        for inc in st.session_state["incidents"]:
            impact = inc['revenue_impact']
            color = "🔴" if impact < -10000 else "🟡"
            with st.expander(f"{color} {inc['date'][:10]}"):
                st.markdown(f"**{inc['title']}**")
                st.markdown(f"*{inc['root_cause'][:100]}...*")
                st.markdown(f"💸 **Impact:** ${abs(impact):,.0f}")
                st.markdown(f"✅ **Resolved:** {inc['was_resolved']}")

    st.divider()
    st.markdown("### 🔗 Quick Links")
    st.markdown("[📖 API Docs](http://localhost:8000/docs)")
    st.markdown("[❤️ Health Check](http://localhost:8000/health)")


# ── Main Header ───────────────────────────────────────
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("# 🧠 E-commerce Operations Brain")
    st.markdown(f"*Investigating: **{target_date.strftime('%B %d, %Y')}***")
with col2:
    try:
        health = requests.get(
            "http://localhost:8000/health", timeout=2
        ).json()
        st.markdown("""
        <div style='text-align:right;padding-top:20px'>
            <span style='color:#48f7a0;font-weight:700'>● SYSTEM ONLINE</span>
        </div>
        """, unsafe_allow_html=True)
    except:
        st.markdown("""
        <div style='text-align:right;padding-top:20px'>
            <span style='color:#f74848;font-weight:700'>● SYSTEM OFFLINE</span>
        </div>
        """, unsafe_allow_html=True)

st.divider()

# ── Query Section ─────────────────────────────────────
st.markdown("### 💬 Ask A Business Question")

# Quick question buttons
col1, col2, col3, col4 = st.columns(4)
with col1:
    q1 = st.button("📉 Sales Drop?", use_container_width=True)
with col2:
    q2 = st.button("📦 Stock Issues?", use_container_width=True)
with col3:
    q3 = st.button("📣 Campaigns?", use_container_width=True)
with col4:
    q4 = st.button("💬 Support Spike?", use_container_width=True)

# Set query from button or text input
if q1:
    st.session_state["query"] = "Why did sales drop on this date?"
elif q2:
    st.session_state["query"] = "Were any products out of stock?"
elif q3:
    st.session_state["query"] = "How did our campaigns perform?"
elif q4:
    st.session_state["query"] = "Did customer support tickets spike?"

query = st.text_input(
    "Or type your question:",
    value=st.session_state.get("query", ""),
    placeholder="Why did sales drop on April 5th?",
    key="query_input"
)

# ── Investigate Button ────────────────────────────────
investigate_btn = st.button(
    "🔍 Launch Investigation",
    type="primary",
    use_container_width=True
)

if investigate_btn and query:
    # Clear previous results
    st.session_state.pop("last_result", None)

    # Agent progress display
    st.markdown("### 🤖 Agent Activity")
    progress_placeholder = st.empty()
    status_placeholder = st.empty()

    agents_status = {
        "sales": "⏳",
        "inventory": "⏳",
        "marketing": "⏳",
        "support": "⏳",
        "synthesis": "⏳",
        "memory": "⏳",
        "actions": "⏳"
    }

    def update_progress(agent, status, message=""):
        agents_status[agent] = status
        with progress_placeholder.container():
            cols = st.columns(4)
            agent_list = list(agents_status.items())
            for i, (ag, st_val) in enumerate(agent_list):
                icons = {
                    "sales": "📉", "inventory": "📦",
                    "marketing": "📣", "support": "💬",
                    "synthesis": "🧠", "memory": "💾",
                    "actions": "🛠️"
                }
                color = (
                    "#48f7a0" if st_val == "✅"
                    else "#f7c948" if st_val == "🔄"
                    else "#8892b0"
                )
                cols[i % 4].markdown(
                    f"<div style='background:#1e2130;border-radius:8px;"
                    f"padding:10px;margin:4px;border-left:3px solid {color}'>"
                    f"{icons.get(ag,'🤖')} {ag.title()}<br>"
                    f"<span style='color:{color};font-size:1.2rem'>{st_val}</span>"
                    f"</div>",
                    unsafe_allow_html=True
                )
        if message:
            status_placeholder.info(f"⚡ {message}")

    # Animate agents
    update_progress("sales", "🔄", "Sales Agent investigating revenue...")
    time.sleep(0.5)
    update_progress("sales", "🔄")
    update_progress("inventory", "🔄", "Inventory Agent checking stock levels...")
    time.sleep(0.5)
    update_progress("inventory", "🔄")
    update_progress("marketing", "🔄", "Marketing Agent analyzing campaigns...")
    time.sleep(0.5)
    update_progress("marketing", "🔄")
    update_progress("support", "🔄", "Support Agent reviewing tickets...")
    time.sleep(0.5)
    update_progress("support", "🔄")
    update_progress("synthesis", "🔄", "Synthesis Agent finding root cause...")

    try:
        resp = requests.post(
            f"{API_URL}/investigate",
            json={
                "query": query,
                "target_date": str(target_date)
            },
            timeout=180
        )

        if resp.status_code == 200:
            data = resp.json()
            st.session_state["last_result"] = data
            st.session_state["session_id"] = data["session_id"]

            # Mark all complete
            for agent in agents_status:
                agents_status[agent] = "✅"
            update_progress("actions", "✅", "Investigation complete!")
            status_placeholder.success(
                "✅ Investigation complete! Scroll down for results."
            )
        else:
            st.error(f"Investigation failed: {resp.text}")

    except requests.Timeout:
        st.error("⏰ Request timed out. Try again.")
    except Exception as e:
        st.error(f"❌ Error: {e}")

# ── Results ───────────────────────────────────────────
if "last_result" in st.session_state:
    data = st.session_state["last_result"]

    st.divider()
    st.markdown("## 📊 Investigation Results")

    # KPI Metrics
    actions = data.get("proposed_actions", [])
    similar = data.get("similar_incidents", [])
    high_actions = len([a for a in actions if a["impact"] == "high"])

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric("HIGH", "Severity", "#f74848")
    with col2:
        render_metric(len(actions), "Actions Proposed", "#f7c948")
    with col3:
        render_metric(len(similar), "Similar Incidents", "#4f8ef7")
    with col4:
        render_metric(
            "Required" if data.get("requires_approval") else "None",
            "Approval Status",
            "#48f7a0"
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Two column layout
    left_col, right_col = st.columns([3, 2])

    with left_col:
        # Root cause
        if data.get("root_cause"):
            st.markdown("### 🎯 Root Cause Analysis")
            st.markdown(f"""
            <div class="root-cause-box">
                {data['root_cause'].replace(chr(10), '<br>')}
            </div>
            """, unsafe_allow_html=True)

        # Actions
        if actions:
            st.markdown("### 🛠️ Proposed Actions")
            st.warning(
                "⚠️ All actions require human approval before execution"
            )

            approved_ids = []
            rejected_ids = []

            for i, action in enumerate(actions):
                impact_class = (
                    "action-high"
                    if action["impact"] == "high"
                    else "action-medium"
                )
                badge = (
                    f'<span class="badge-high">HIGH</span>'
                    if action["impact"] == "high"
                    else f'<span class="badge-medium">MEDIUM</span>'
                )

                col_desc, col_approve, col_reject = st.columns([4, 1, 1])

                with col_desc:
                    st.markdown(f"""
                    <div class="action-card {impact_class}">
                        <strong>{action['type'].replace('_', ' ').upper()}</strong>
                        {badge}<br>
                        <span style='color:#ccd6f6'>{action['description']}</span>
                    </div>
                    """, unsafe_allow_html=True)

                with col_approve:
                    if st.button(
                        "✅",
                        key=f"app_{action['action_id']}",
                        help="Approve this action",
                        use_container_width=True
                    ):
                        approved_ids.append(action["action_id"])

                with col_reject:
                    if st.button(
                        "❌",
                        key=f"rej_{action['action_id']}",
                        help="Reject this action",
                        use_container_width=True
                    ):
                        rejected_ids.append(action["action_id"])

            # Bulk actions
            st.markdown("<br>", unsafe_allow_html=True)
            bulk_col1, bulk_col2 = st.columns(2)

            with bulk_col1:
                if st.button(
                    "✅ Approve All Actions",
                    use_container_width=True,
                    type="primary"
                ):
                    approved_ids = [a["action_id"] for a in actions]

            with bulk_col2:
                if st.button(
                    "❌ Reject All Actions",
                    use_container_width=True
                ):
                    rejected_ids = [a["action_id"] for a in actions]

            # Submit approvals
            if approved_ids:
                try:
                    approve_resp = requests.post(
                        f"{API_URL}/actions/approve",
                        json={
                            "session_id": st.session_state["session_id"],
                            "approved_action_ids": approved_ids,
                            "rejected_action_ids": rejected_ids
                        },
                        timeout=10
                    )
                    if approve_resp.status_code == 200:
                        result = approve_resp.json()
                        st.success(
                            f"✅ {len(approved_ids)} actions approved "
                            f"and executed successfully!"
                        )
                        st.balloons()
                except Exception as e:
                    st.error(f"Approval failed: {e}")

    with right_col:
        # Similar incidents
        if similar:
            st.markdown("### 🧠 Similar Past Incidents")
            for inc in similar:
                meta = inc.get("metadata", {})
                score = inc.get("similarity_score", 0)
                score_color = (
                    "#48f7a0" if score > 0.5
                    else "#f7c948" if score > 0.3
                    else "#8892b0"
                )
                st.markdown(f"""
                <div class="incident-card">
                    <div style='color:{score_color};font-weight:700;
                    font-size:1.1rem'>
                        {score:.0%} Match
                    </div>
                    <div style='font-weight:600;margin:8px 0;color:#ccd6f6'>
                        {meta.get('title', 'Unknown')}
                    </div>
                    <div style='color:#8892b0;font-size:0.85rem'>
                        📅 {meta.get('incident_date', '')}
                    </div>
                    <div style='color:#8892b0;font-size:0.85rem'>
                        🏷️ {meta.get('affected_areas', '').replace(',', ' • ')}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                with st.expander("View Details"):
                    st.write(inc.get("document", ""))

        # Full report
        if data.get("final_response"):
            st.markdown("### 📄 Full Report")
            with st.expander("View Complete Investigation Report"):
                st.markdown(f"""
                <div style='background:#1e2130;border-radius:8px;
                padding:16px;font-family:monospace;
                font-size:0.85rem;color:#ccd6f6'>
                    {data['final_response'].replace(chr(10), '<br>')}
                </div>
                """, unsafe_allow_html=True)

# ── Empty State ───────────────────────────────────────
if "last_result" not in st.session_state and not investigate_btn:
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align:center;color:#8892b0;padding:60px'>
        <div style='font-size:4rem'>🧠</div>
        <div style='font-size:1.5rem;font-weight:600;
        color:#ccd6f6;margin:16px 0'>
            Ready to Investigate
        </div>
        <div style='font-size:1rem'>
            Select a date, choose a question, and launch an investigation
        </div>
        <div style='margin-top:24px;font-size:0.9rem'>
            The AI will deploy 4 specialized agents to analyze:<br>
            📉 Sales &nbsp;|&nbsp; 📦 Inventory &nbsp;|&nbsp; 
            📣 Marketing &nbsp;|&nbsp; 💬 Support
        </div>
    </div>
    """, unsafe_allow_html=True)