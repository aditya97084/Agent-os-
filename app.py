from __future__ import annotations
import os
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
from startup_copilot.engine import MODES, build_prompt, result_to_markdown, run_analysis

st.set_page_config(page_title="StartupPilot AI", page_icon="🚀", layout="wide")
st.markdown("""
<style>
.stApp { background:#0b1020; color:#eef2ff; }
[data-testid="stSidebar"] { background:#11182b; }
.hero { padding:1.4rem 1.6rem; border:1px solid #26324d; border-radius:18px;
background:linear-gradient(120deg,#151f38,#11182b); margin-bottom:1.2rem; }
.hero h1 { margin:0; font-size:2.2rem; color:#f8fafc; }
.hero p { color:#bdc9df; margin:.55rem 0 0 0; }
.muted { color:#9aa9c3; font-size:.9rem; }
div[data-testid="stMetric"] { background:#121c32; padding:1rem; border-radius:12px; border:1px solid #26324d; }
</style>
""", unsafe_allow_html=True)
st.markdown("""
<div class="hero">
<h1>🚀 StartupPilot AI</h1>
<p>Your practical co-pilot from rough idea to first customers. Validate the problem before spending months building the solution.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.subheader("Workspace")
    st.caption("Inputs stay in this local app session.")
    provider = st.selectbox("AI provider", ["OpenAI", "Anthropic (Claude)"])
    if provider == "Anthropic (Claude)":
        api_key = st.text_input("Anthropic API key (optional)", type="password", value="",
            help="Used for this session only. Or set ANTHROPIC_API_KEY in your local .env file.")
        model = st.text_input("Claude model", value=os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest"))
        provider_name = "Anthropic"
    else:
        api_key = st.text_input("OpenAI API key (optional)", type="password", value="",
            help="Used for this session only. Or set OPENAI_API_KEY in your local .env file.")
        model = st.text_input("OpenAI model", value=os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
        provider_name = "OpenAI"
    st.divider()
    st.markdown("**How it works**")
    st.markdown("1. Describe the idea or blocker.\n2. Pick a workflow.\n3. Generate a structured brief.\n4. Test it with real customers.")
    st.caption("No API key? Generate a tailored prompt for your preferred AI assistant.")

left, right = st.columns([1.05, 1.4], gap="large")
with left:
    st.subheader("1 · Founder context")
    with st.form("startup_context"):
        idea = st.text_area("What are you building or trying to solve?", height=130,
            placeholder="Example: Small manufacturers lose leads because quotation follow-ups happen manually...")
        target_customer = st.text_input("Who has this problem?", placeholder="Example: Small manufacturing business owners")
        country = st.text_input("Primary market / country", value="India")
        industry = st.text_input("Industry", placeholder="Example: B2B SaaS, education, healthcare")
        stage = st.selectbox("Current stage", ["Just an idea", "Researching", "Prototype / MVP", "First users", "Revenue"])
        budget = st.selectbox("Available validation / build budget",
            ["₹0–₹5,000", "₹5,000–₹25,000", "₹25,000–₹1 lakh", "₹1–₹5 lakh", "More than ₹5 lakh", "Not sure"])
        team = st.selectbox("Team", ["Solo founder", "2 people", "3–5 people", "6+ people"])
        time_available = st.selectbox("Time available per week", ["Under 5 hours", "5–10 hours", "10–20 hours", "20–40 hours", "Full-time"])
        challenge = st.text_area("Current blocker (optional)", height=80,
            placeholder="Example: I don't know whether customers will pay or which feature to build first.")
        mode = st.selectbox("2 · What do you need help with?", list(MODES.keys()))
        submitted = st.form_submit_button("Generate startup brief", type="primary", use_container_width=True)

with right:
    st.subheader("2 · Your founder brief")
    if submitted:
        if len(idea.strip()) < 12:
            st.error("Add more detail about the idea or problem (at least 12 characters).")
        else:
            context = {
                "idea_or_problem": idea.strip(),
                "target_customer": target_customer.strip() or "Not defined yet",
                "country_or_market": country.strip() or "Not specified",
                "industry": industry.strip() or "Not specified",
                "stage": stage, "budget": budget, "team": team,
                "time_available_per_week": time_available,
                "current_blocker": challenge.strip() or "Not specified",
                "created_at": datetime.now().strftime("%Y-%m-%d"),
            }
            prompt = build_prompt(mode, context)
            st.session_state["startup_prompt"] = prompt
            st.session_state["startup_mode"] = mode
            key = api_key.strip() or (os.getenv("ANTHROPIC_API_KEY") if provider_name == "Anthropic" else os.getenv("OPENAI_API_KEY"))
            if key:
                with st.spinner("Building your founder brief..."):
                    try:
                        st.session_state["startup_result"] = run_analysis(prompt, key, model.strip() or None, provider_name)
                        st.session_state.pop("startup_error", None)
                    except Exception as exc:
                        st.session_state["startup_error"] = str(exc)
                        st.session_state.pop("startup_result", None)
            else:
                st.session_state.pop("startup_result", None)
                st.info("No API key detected. Your tailored prompt is ready below. No fake AI analysis has been generated.")

    result = st.session_state.get("startup_result")
    error = st.session_state.get("startup_error")
    if error:
        st.error(f"Could not generate the brief: {error}")
    if result:
        st.success(f"Brief generated · {st.session_state.get('startup_mode', 'Startup workflow')}")
        if result.get("executive_summary"):
            st.markdown("### Executive summary")
            st.write(result["executive_summary"])
        actions = result.get("next_3_actions", [])
        if actions:
            st.markdown("### Your next 3 actions")
            for i, action in enumerate(actions[:3], 1):
                st.markdown(f"**{i}.** {action}")
        with st.expander("Full founder brief", expanded=True):
            sections = [
                ("problem_and_customer", "Problem and customer"),
                ("evidence_vs_assumptions", "Evidence vs assumptions"),
                ("opportunity_score", "Opportunity score"),
                ("customer_discovery", "Customer discovery"),
                ("business_model", "Business model"),
                ("mvp", "MVP scope"),
                ("experiments", "Validation experiments"),
                ("30_day_plan", "30-day plan"),
                ("risks", "Risks and mitigations"),
                ("open_questions", "Open questions"),
            ]
            for key, heading in sections:
                if result.get(key):
                    st.markdown(f"#### {heading}")
                    st.json(result[key])
            if result.get("disclaimer"):
                st.caption(result["disclaimer"])
        st.download_button("Download founder brief (.md)", data=result_to_markdown(result),
            file_name="startuppilot-founder-brief.md", mime="text/markdown", use_container_width=True)
    elif st.session_state.get("startup_prompt"):
        st.markdown("### Copy-ready AI prompt")
        st.caption("Use this tailored prompt in your preferred AI assistant.")
        prompt = st.session_state["startup_prompt"]
        st.code(prompt, language="text")
        st.download_button("Download prompt (.txt)", data=prompt, file_name="startuppilot-prompt.txt",
            mime="text/plain", use_container_width=True)
    else:
        st.info("Fill in your idea on the left and choose a workflow. Your output will appear here.")
        st.markdown("### Available workflows")
        for name, description in MODES.items():
            with st.expander(name):
                st.write(description)

st.divider()
st.markdown('<p class="muted">StartupPilot is a planning and research assistant, not a market-validation authority. Validate demand through customer conversations and measurable experiments. Legal, tax, and regulatory decisions need qualified local review.</p>', unsafe_allow_html=True)
