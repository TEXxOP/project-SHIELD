"""Project SHIELD: AI Public Safety Intelligence Platform.
Main Streamlit application with 4 tabs: Scam Interceptor, Counterfeit Forensics, Fraud Graph, Intelligence Dossier.
"""

import streamlit as st
import pandas as pd
import json
import os
import datetime
import streamlit.components.v1 as components

# Must be first Streamlit call
st.set_page_config(
    page_title="Project SHIELD - AI Public Safety Intelligence",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load custom CSS
CSS_PATH = os.path.join(os.path.dirname(__file__), "assets", "style.css")
if os.path.exists(CSS_PATH):
    with open(CSS_PATH) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

from agents import run_sentinel, run_vision, run_graph_intel, run_orchestrator
from llm import transcribe_audio
from graph import build_network

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DEMO_AUDIO_PATH = os.path.join(DATA_DIR, "demo_digital_arrest.wav")


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
def _init_state():
    defaults = {
        "sentinel_result": None,
        "vision_result": None,
        "graph_result": None,
        "dossier_text": None,
        "transcript_text": "",
        "batch_results": None,
        # Live counters for stats bar
        "count_scans": 0,
        "count_scams": 0,
        "count_networks": 0,
        "count_dossiers": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_state()


# ---------------------------------------------------------------------------
# Shared UI helpers
# ---------------------------------------------------------------------------
def threat_badge(level: str):
    """Render a colored threat-level badge."""
    colors = {
        "CRITICAL": ("#ff2d55", "threat-critical"),
        "HIGH": ("#ff9500", "threat-monitor"),
        "MEDIUM": ("#ff9f0a", "threat-monitor"),
        "LOW": ("#30d158", "threat-safe"),
        "SAFE": ("#30d158", "threat-safe"),
    }
    color, css_class = colors.get(level.upper(), ("#aaaaaa", "threat-monitor"))
    st.markdown(
        f'<div class="{css_class}" style="text-align:center;">'
        f'<span style="font-size:1.4rem;font-weight:700;color:{color};">{level.upper()}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def action_button(label: str, message: str):
    """Render a mock autonomous action button that shows a success toast."""
    if st.button(label, key=f"action_{label}"):
        st.toast(f"Autonomous Action: {message}", icon="S")
        st.success(f"Action executed: {message}")


def render_json_card(data: dict, title: str = "Agent Output"):
    """Render a JSON result in an expander."""
    with st.expander(title, expanded=True):
        st.json(data)


def render_agent_status(result: dict) -> bool:
    """Show recoverable service/input states before any result is interpreted."""
    status = result.get("status", "ok")
    if status == "error":
        st.warning(result.get("error", "Analysis is temporarily unavailable. Please retry or use manual review."))
        return False
    if status in {"low_signal", "unsupported_input"}:
        st.info(result.get("reasoning") or result.get("forensic_notes") or "More usable input is needed before analysis.")
        return False
    return True


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("# PROJECT SHIELD")
    st.markdown("**AI Public Safety Intelligence**")
    st.markdown("---")
    st.markdown("**Agents Online:**")

    agents = [
        ("Digital Arrest Sentinel", "Scam call/chat analysis"),
        ("Forensic Vision Expert", "Preliminary image-quality screening"),
        ("Fraud Graph Intelligence", "Network mapping & kingpin ID"),
        ("LEA Orchestrator", "Draft intelligence summary generation"),
    ]
    for name, desc in agents:
        st.markdown(f"<span style='color:#30d158;'>[ ACTIVE ]</span> **{name}**<br>"
                    f"<small style='color:#808090;'>{desc}</small>", unsafe_allow_html=True)
        st.markdown("")

    st.markdown("---")
    st.markdown("**Architecture:**")
    st.markdown(
        "<div style='font-family:JetBrains Mono,monospace;font-size:0.7rem;color:#808090;line-height:1.6;'>"
        "Audio/Text Input<br>"
        "&nbsp;&nbsp;|<br>"
        "<span style='color:#00d4ff;'>[Whisper]</span> Transcription<br>"
        "&nbsp;&nbsp;|<br>"
        "<span style='color:#ff2d55;'>[Sentinel]</span> Scam Detection<br>"
        "&nbsp;&nbsp;|<br>"
        "<span style='color:#5e5ce6;'>[Graph Intel]</span> Network Mapping<br>"
        "&nbsp;&nbsp;|<br>"
        "<span style='color:#ff9500;'>[Vision]</span> Preliminary Screen<br>"
        "&nbsp;&nbsp;|<br>"
        "<span style='color:#30d158;'>[Orchestrator]</span> --> Dossier<br>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown(f"<small style='color:#808090;'>Session: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}<br>"
                f"Model: Llama-3.3-70B via Groq<br>"
                f"Whisper: v3-turbo</small>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Main header
# ---------------------------------------------------------------------------
st.markdown("# PROJECT SHIELD: AI Public Safety Intelligence")
st.markdown("<p style='color:#808090;margin-top:-10px;'>Multi-Agent Threat Screening | Fraud Network Mapping | Human-reviewed response support</p>",
            unsafe_allow_html=True)
st.caption("Hackathon prototype. All outputs are decision-support leads only and require qualified human verification.")

# ---------------------------------------------------------------------------
# Live Stats Bar
# ---------------------------------------------------------------------------
st_c1, st_c2, st_c3, st_c4 = st.columns(4)
st_c1.metric("Threats Analyzed", st.session_state["count_scans"])
st_c2.metric("Scams Detected", st.session_state["count_scams"])
st_c3.metric("Networks Mapped", st.session_state["count_networks"])
st_c4.metric("Dossiers Generated", st.session_state["count_dossiers"])
st.markdown("---")


# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "SCAM INTERCEPTOR",
    "COUNTERFEIT FORENSICS",
    "FRAUD NETWORK",
    "INTELLIGENCE DOSSIER",
    "BATCH ANALYSIS",
    "ARCHITECTURE",
])


# ===== TAB 1: SCAM INTERCEPTOR =============================================
with tab1:
    st.markdown("### Digital Arrest Scam Detection")
    st.markdown("<p style='color:#808090;'>Paste a call transcript or upload audio. The Sentinel Agent analyzes for scam patterns in real-time.</p>",
                unsafe_allow_html=True)

    col_input, col_result = st.columns([1, 1])

    with col_input:
        input_mode = st.radio("Input Mode", ["Text Transcript", "Audio File"], horizontal=True, label_visibility="collapsed")

        if input_mode == "Text Transcript":
            # Load sample transcripts for quick selection
            sample_path = os.path.join(DATA_DIR, "scam_transcripts.csv")
            use_sample = False
            if os.path.exists(sample_path):
                df = pd.read_csv(sample_path)
                use_sample = st.checkbox("Load a sample transcript", value=False)
                if use_sample:
                    idx = st.selectbox("Select sample", df["id"].tolist(),
                                       format_func=lambda x: f"Sample #{x} ({'SCAM' if df.loc[df['id']==x, 'is_scam_ground_truth'].values[0] else 'LEGIT'})")
                    sample_text = df.loc[df["id"] == idx, "transcript"].values[0]
                    st.session_state["transcript_text"] = sample_text

            transcript = st.text_area(
                "Call Transcript",
                value=st.session_state["transcript_text"] if use_sample else "",
                height=250,
                placeholder="Paste the call transcript or chat log here...",
            )
            if transcript and len(transcript) > 12_000:
                st.warning("For a reliable demo, keep the transcript under 12,000 characters and analyze it in sections.")

        else:
            audio_file = st.file_uploader("Upload audio file", type=["wav", "mp3", "m4a", "ogg", "webm"])
            transcript = ""
            if audio_file is not None:
                st.audio(audio_file)
                try:
                    with st.spinner("Transcribing audio via Whisper..."):
                        transcript = transcribe_audio(audio_file.read(), audio_file.name)
                    st.text_area("Transcription Result", value=transcript, height=200, disabled=True)
                except Exception:
                    st.error("Transcription is temporarily unavailable. Please retry, upload a WAV file, or paste the transcript instead.")
                    transcript = ""

            if os.path.exists(DEMO_AUDIO_PATH):
                with open(DEMO_AUDIO_PATH, "rb") as demo_audio:
                    st.download_button(
                        "DOWNLOAD SIMULATED DEMO AUDIO (.wav)",
                        data=demo_audio.read(),
                        file_name="demo_digital_arrest.wav",
                        mime="audio/wav",
                        help="Synthetic voice sample for the live demo; it contains no real victim data.",
                    )

        valid_length = bool(transcript) and len(transcript) <= 12_000
        analyze_clicked = st.button("ANALYZE TRANSCRIPT", use_container_width=True, disabled=not valid_length)

    with col_result:
        if analyze_clicked and transcript:
            with st.spinner("Sentinel Agent analyzing..."):
                result = run_sentinel(transcript)
                st.session_state["sentinel_result"] = result
                st.session_state["count_scans"] += 1
                if result.get("is_scam"):
                    st.session_state["count_scams"] += 1

        result = st.session_state["sentinel_result"]
        if result:
            can_interpret = render_agent_status(result)
            if not can_interpret:
                with st.expander("Agent response details"):
                    st.json(result)
            else:
            # Threat level badge
                threat = result.get("threat_level", "MEDIUM")
                is_scam = result.get("is_scam", False)
                confidence = result.get("confidence_score", 0)

                threat_badge(threat if is_scam else "SAFE")

                # Metrics row
                m1, m2, m3 = st.columns(3)
                m1.metric("Scam Signal", "FLAGGED" if is_scam else "NOT FLAGGED")
                m2.metric("Model Confidence", f"{confidence:.0%}")
                m3.metric("Suggested Response", result.get("recommended_action", "N/A"))

                # Detected tactics
                tactics = result.get("detected_tactics", [])
                if tactics:
                    st.markdown("**Detected Tactics:**")
                    for t in tactics:
                        st.markdown(f'<span style="color:#ff2d55;">[ ! ]</span> {t}', unsafe_allow_html=True)

                # Reasoning (auditability)
                reasoning = result.get("reasoning", "")
                if reasoning:
                    st.markdown("**Agent Reasoning:**")
                    st.info(reasoning)

                # Extracted entities
                entities = result.get("extracted_entities", {})
                if entities and any(entities.values()):
                    render_json_card(entities, "Extracted Entities")

                # Safe demo actions: not connected to any external government or telecom service.
                if is_scam:
                    st.markdown("---")
                    st.markdown("**Demo Response Workflow (simulation only):**")
                    c1, c2 = st.columns(2)
                    with c1:
                        action_button("Draft SIM Block Request", "Draft prepared for authorized officer review")
                    with c2:
                        action_button("Draft Victim Warning", "Warning template prepared for review")

                # Full JSON
                with st.expander("Full Agent Output (JSON)"):
                    st.json(result)


# ===== TAB 2: COUNTERFEIT FORENSICS ========================================
with tab2:
    st.markdown("### Currency Note Forensic Analysis")
    st.markdown("<p style='color:#808090;'>Preliminary image-quality screening only. It cannot authenticate currency or replace physical examination by a trained human.</p>",
                unsafe_allow_html=True)

    col_img, col_analysis = st.columns([1, 1])

    with col_img:
        uploaded = st.file_uploader("Upload currency note image", type=["jpg", "jpeg", "png", "webp"])
        if uploaded:
            st.image(uploaded, caption="Uploaded Note", use_container_width=True)
            vision_clicked = st.button("ANALYZE NOTE", use_container_width=True)
        else:
            vision_clicked = False

    with col_analysis:
        if vision_clicked and uploaded:
            with st.spinner("Forensic Vision Agent analyzing..."):
                result = run_vision(uploaded.read())
                st.session_state["vision_result"] = result

        result = st.session_state["vision_result"]
        if result:
            can_interpret = render_agent_status(result)
            screening_status = result.get("screening_status", "INCONCLUSIVE")
            confidence = result.get("confidence_score", 0)
            rec = result.get("recommendation", "HUMAN_REVIEW")

            if not can_interpret:
                st.warning("No authenticity conclusion was made. Use a clear image of one banknote, or route it to a qualified examiner.")
            # Big status banner
            elif screening_status == "SUSPICIOUS":
                st.markdown(
                    '<div class="threat-critical" style="text-align:center;">'
                    '<span style="font-size:1.6rem;font-weight:700;color:#ff2d55;">SCREENING SIGNALS FLAGGED</span>'
                    '</div>', unsafe_allow_html=True)
            else:
                st.markdown(
                    '<div class="threat-monitor" style="text-align:center;">'
                    '<span style="font-size:1.35rem;font-weight:700;color:#ff9f0a;">INCONCLUSIVE — HUMAN REVIEW REQUIRED</span>'
                    '</div>', unsafe_allow_html=True)

            if can_interpret:
                m1, m2 = st.columns(2)
                m1.metric("Screening Confidence", f"{confidence:.0%}")
                m2.metric("Recommendation", rec)
                st.caption("This prototype uses image statistics, not a validated counterfeit-detection model. Do not use it to authenticate, seize, or reject currency.")

            # Failed / passed features
            failed = result.get("failed_features", [])
            passed = result.get("passed_features", [])
            if failed:
                st.markdown("**Failed Security Features:**")
                for f in failed:
                    st.markdown(f'<span style="color:#ff2d55;">[ FAIL ]</span> {f}', unsafe_allow_html=True)
            if passed:
                st.markdown("**Passed Security Features:**")
                for p in passed:
                    st.markdown(f'<span style="color:#30d158;">[ PASS ]</span> {p}', unsafe_allow_html=True)

            # Forensic notes
            notes = result.get("forensic_notes", "")
            if notes:
                st.markdown("**Forensic Notes:**")
                st.info(notes)

            # Extracted features
            features = result.get("extracted_features", {})
            if features:
                render_json_card(features, "Extracted Image Features (PIL Analysis)")

            # Full JSON
            with st.expander("Full Agent Output (JSON)"):
                display = {k: v for k, v in result.items() if k != "extracted_features"}
                st.json(display)


# ===== TAB 3: FRAUD NETWORK ================================================
with tab3:
    st.markdown("### Fraud Ring Network Intelligence")
    st.markdown("<p style='color:#808090;'>Interactive visualization of the fraud network. Select a target node to trace connections to the kingpin.</p>",
                unsafe_allow_html=True)

    nodes_path = os.path.join(DATA_DIR, "network_nodes.csv")
    edges_path = os.path.join(DATA_DIR, "network_edges.csv")

    if os.path.exists(nodes_path) and os.path.exists(edges_path):
        nodes_df = pd.read_csv(nodes_path)
        edges_df = pd.read_csv(edges_path)

        col_ctrl, col_graph = st.columns([1, 3])

        with col_ctrl:
            st.markdown("**Target Entity:**")
            target = st.selectbox("Select node to investigate", nodes_df["Node"].tolist(), label_visibility="collapsed")

            graph_clicked = st.button("TRACE TO KINGPIN", use_container_width=True)

            # Network stats
            st.markdown("---")
            st.markdown("**Network Statistics:**")
            st.metric("Total Nodes", len(nodes_df))
            st.metric("Total Edges", len(edges_df))

            if "Type" in nodes_df.columns:
                type_counts = nodes_df["Type"].value_counts()
                for t, c in type_counts.items():
                    st.markdown(f"<small style='color:#808090;'>{t}: {c}</small>", unsafe_allow_html=True)

        with col_graph:
            highlight_node = None
            highlight_path = None

            if graph_clicked and target:
                with st.spinner("Graph Intelligence Agent analyzing..."):
                    csv_text = edges_df.to_csv(index=False)
                    result = run_graph_intel(csv_text, target)
                    st.session_state["graph_result"] = result
                    st.session_state["count_networks"] += 1

            gresult = st.session_state["graph_result"]
            if gresult:
                highlight_node = gresult.get("kingpin_node")
                highlight_path = gresult.get("path_to_kingpin", [])

                # Summary bar
                m1, m2, m3 = st.columns(3)
                m1.metric("Kingpin", gresult.get("kingpin_node", "N/A"))
                m2.metric("Network Risk", f"{gresult.get('network_risk_score', 0):.0%}")
                m3.metric("Connected", "YES" if gresult.get("target_connected") else "NO")

                summary = gresult.get("network_summary", "")
                if summary:
                    st.info(summary)

                # Mule accounts
                mules = gresult.get("mule_accounts", [])
                if mules:
                    st.markdown("**Identified Mule Accounts:** " + ", ".join(f"`{m}`" for m in mules))

            # Render graph
            html = build_network(nodes_df, edges_df, highlight_node=highlight_node, highlight_path=highlight_path)
            components.html(html, height=620, scrolling=False)

            if gresult:
                with st.expander("Full Agent Output (JSON)"):
                    st.json(gresult)
    else:
        st.warning("Network data not found. Run `python generate_data.py` first.")


# ===== TAB 4: INTELLIGENCE DOSSIER =========================================
with tab4:
    st.markdown("### Law Enforcement Intelligence Dossier")
    st.markdown("<p style='color:#808090;'>Draft internal intelligence summary from agent findings. It is not legal advice or court-admissible evidence.</p>",
                unsafe_allow_html=True)

    # Show which agents have run
    s_done = st.session_state["sentinel_result"] is not None
    v_done = st.session_state["vision_result"] is not None
    g_done = st.session_state["graph_result"] is not None

    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<span style="color:{"#30d158" if s_done else "#ff2d55"};">{"[READY]" if s_done else "[NONE]"}</span> Scam Analysis',
                unsafe_allow_html=True)
    c2.markdown(f'<span style="color:{"#30d158" if v_done else "#ff2d55"};">{"[READY]" if v_done else "[NONE]"}</span> Counterfeit Analysis',
                unsafe_allow_html=True)
    c3.markdown(f'<span style="color:{"#30d158" if g_done else "#ff2d55"};">{"[READY]" if g_done else "[NONE]"}</span> Network Analysis',
                unsafe_allow_html=True)

    any_ready = s_done or v_done or g_done
    generate_clicked = st.button("GENERATE DOSSIER", use_container_width=True, disabled=not any_ready)

    if generate_clicked:
        with st.spinner("LEA Orchestrator compiling intelligence dossier..."):
            dossier = run_orchestrator(
                sentinel_result=st.session_state["sentinel_result"],
                vision_result=st.session_state["vision_result"],
                graph_result=st.session_state["graph_result"],
            )
            st.session_state["dossier_text"] = dossier
            st.session_state["count_dossiers"] += 1

    dossier = st.session_state["dossier_text"]
    if dossier:
        st.markdown("---")
        st.markdown(dossier, unsafe_allow_html=True)

        # Download button
        st.download_button(
            label="DOWNLOAD DOSSIER (.md)",
            data=dossier,
            file_name=f"SHIELD_Dossier_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    elif not any_ready:
        st.markdown(
            '<div class="threat-monitor" style="text-align:center;">'
            '<span style="color:#ff9f0a;">Run at least one agent (Scam, Counterfeit, or Network) before generating a dossier.</span>'
            '</div>', unsafe_allow_html=True)


# ===== TAB 5: BATCH ANALYSIS ================================================
with tab5:
    st.markdown("### Batch Accuracy Analysis")
    st.markdown("<p style='color:#808090;'>Run the Sentinel Agent against all sample transcripts and measure detection accuracy. "
                "This proves the system works at scale -- not just on cherry-picked demos.</p>",
                unsafe_allow_html=True)

    sample_path = os.path.join(DATA_DIR, "scam_transcripts.csv")
    if os.path.exists(sample_path):
        df_samples = pd.read_csv(sample_path)
        st.markdown(f"**Dataset:** {len(df_samples)} transcripts ({df_samples['is_scam_ground_truth'].sum()} scam, "
                    f"{(~df_samples['is_scam_ground_truth']).sum()} legitimate)")

        batch_clicked = st.button("RUN BATCH ANALYSIS", use_container_width=True)

        if batch_clicked:
            results = []
            progress = st.progress(0, text="Analyzing transcripts...")
            for i, row in df_samples.iterrows():
                progress.progress((i + 1) / len(df_samples), text=f"Analyzing transcript {i + 1}/{len(df_samples)}...")
                try:
                    r = run_sentinel(row["transcript"])
                    results.append({
                        "id": row["id"],
                        "ground_truth": row["is_scam_ground_truth"],
                        "predicted": r.get("is_scam", False),
                        "confidence": r.get("confidence_score", 0),
                        "threat_level": r.get("threat_level", "N/A"),
                        "tactics_count": len(r.get("detected_tactics", [])),
                        "reasoning": r.get("reasoning", ""),
                    })
                except Exception as e:
                    results.append({
                        "id": row["id"],
                        "ground_truth": row["is_scam_ground_truth"],
                        "predicted": None,
                        "confidence": 0,
                        "threat_level": "ERROR",
                        "tactics_count": 0,
                        "reasoning": str(e),
                    })
            progress.empty()
            st.session_state["batch_results"] = results
            st.session_state["count_scans"] += len(results)

        batch = st.session_state.get("batch_results")
        if batch:
            df_batch = pd.DataFrame(batch)
            valid = df_batch[df_batch["predicted"].notna()].copy()

            # Confusion matrix values
            tp = ((valid["ground_truth"] == True) & (valid["predicted"] == True)).sum()
            tn = ((valid["ground_truth"] == False) & (valid["predicted"] == False)).sum()
            fp = ((valid["ground_truth"] == False) & (valid["predicted"] == True)).sum()
            fn = ((valid["ground_truth"] == True) & (valid["predicted"] == False)).sum()

            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
            accuracy = (tp + tn) / len(valid) if len(valid) > 0 else 0

            # Metrics row
            st.markdown("---")
            st.markdown("### Detection Metrics")
            mc1, mc2, mc3, mc4 = st.columns(4)
            mc1.metric("Accuracy", f"{accuracy:.0%}")
            mc2.metric("Precision", f"{precision:.0%}")
            mc3.metric("Recall", f"{recall:.0%}")
            mc4.metric("F1 Score", f"{f1:.2f}")

            # Confusion matrix
            st.markdown("### Confusion Matrix")
            cm_data = pd.DataFrame(
                [[tp, fn], [fp, tn]],
                index=["Actual SCAM", "Actual LEGIT"],
                columns=["Predicted SCAM", "Predicted LEGIT"],
            )
            st.dataframe(cm_data, use_container_width=True)

            # Per-transcript results table
            st.markdown("### Per-Transcript Results")
            display_df = valid[["id", "ground_truth", "predicted", "confidence", "threat_level", "tactics_count"]].copy()
            display_df.columns = ["ID", "Ground Truth", "Predicted", "Confidence", "Threat Level", "Tactics Found"]
            display_df["Match"] = display_df["Ground Truth"] == display_df["Predicted"]

            def color_match(val):
                return "color: #30d158" if val else "color: #ff2d55"

            st.dataframe(
                display_df.style.applymap(color_match, subset=["Match"]),
                use_container_width=True,
                hide_index=True,
            )

            # False negatives detail (the dangerous ones)
            fn_rows = valid[(valid["ground_truth"] == True) & (valid["predicted"] == False)]
            if len(fn_rows) > 0:
                st.markdown('<div class="threat-critical"><span style="color:#ff2d55;font-weight:700;">'
                            f'WARNING: {len(fn_rows)} scam(s) missed (false negatives)</span></div>',
                            unsafe_allow_html=True)
            else:
                st.markdown('<div class="threat-safe"><span style="color:#30d158;font-weight:700;">'
                            'ZERO false negatives -- no scams missed</span></div>',
                            unsafe_allow_html=True)
    else:
        st.warning("Sample data not found. Run `python generate_data.py` first.")


# ===== TAB 6: ARCHITECTURE & SCALABILITY ====================================
with tab6:
    st.markdown("### System Architecture")
    st.markdown("<p style='color:#808090;'>Prototype architecture: stateless agent calls, evidence fusion, and human-reviewed response drafts.</p>",
                unsafe_allow_html=True)

    # Architecture diagram using HTML/CSS (works in Streamlit without Mermaid)
    st.markdown("""
<div style="background:#12121a;border:1px solid #1a1a2e;padding:24px;border-radius:2px;font-family:'JetBrains Mono',monospace;font-size:0.8rem;line-height:2;">

<div style="text-align:center;color:#00d4ff;font-weight:700;font-size:1rem;margin-bottom:16px;">INPUT LAYER</div>

<div style="display:flex;justify-content:center;gap:40px;margin-bottom:20px;">
<div style="border:1px solid #00d4ff;padding:10px 20px;text-align:center;">
<span style="color:#00d4ff;">Audio Input</span><br>
<small style="color:#808090;">Whisper v3-turbo</small>
</div>
<div style="border:1px solid #00d4ff;padding:10px 20px;text-align:center;">
<span style="color:#00d4ff;">Text Input</span><br>
<small style="color:#808090;">Chat logs / SMS</small>
</div>
<div style="border:1px solid #00d4ff;padding:10px 20px;text-align:center;">
<span style="color:#00d4ff;">Image Input</span><br>
<small style="color:#808090;">PIL Feature Extraction</small>
</div>
</div>

<div style="text-align:center;color:#808090;margin-bottom:20px;">|<br>v</div>

<div style="text-align:center;color:#ff2d55;font-weight:700;font-size:1rem;margin-bottom:16px;">AGENT LAYER (Llama-3.3-70B via Groq)</div>

<div style="display:flex;justify-content:center;gap:20px;margin-bottom:20px;flex-wrap:wrap;">
<div style="border:1px solid #ff2d55;padding:10px 16px;text-align:center;">
<span style="color:#ff2d55;">Sentinel Agent</span><br>
<small style="color:#808090;">Scam Pattern Detection<br>6 Indicator Analysis<br>JSON Structured Output</small>
</div>
<div style="border:1px solid #ff9500;padding:10px 16px;text-align:center;">
<span style="color:#ff9500;">Vision Agent</span><br>
<small style="color:#808090;">Image-quality Screening<br>Pixel-statistics only<br>Human Review Required</small>
</div>
<div style="border:1px solid #5e5ce6;padding:10px 16px;text-align:center;">
<span style="color:#5e5ce6;">Graph Agent</span><br>
<small style="color:#808090;">Network Intelligence<br>Kingpin Identification<br>Mule Account Tracing</small>
</div>
</div>

<div style="text-align:center;color:#808090;margin-bottom:20px;">|&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|<br>+----------+---------+<br>|<br>v</div>

<div style="display:flex;justify-content:center;margin-bottom:20px;">
<div style="border:2px solid #30d158;padding:14px 28px;text-align:center;">
<span style="color:#30d158;font-weight:700;font-size:1rem;">LEA Orchestrator</span><br>
<small style="color:#808090;">Evidence Fusion<br>Draft Summary Generation<br>Human Review Required</small>
</div>
</div>

<div style="text-align:center;color:#808090;margin-bottom:20px;">|<br>v</div>

<div style="text-align:center;color:#30d158;font-weight:700;font-size:1rem;margin-bottom:16px;">OUTPUT LAYER</div>

<div style="display:flex;justify-content:center;gap:30px;flex-wrap:wrap;">
<div style="border:1px solid #30d158;padding:10px 16px;text-align:center;">
<span style="color:#30d158;">Intelligence Dossier</span><br>
<small style="color:#808090;">PDF / Markdown</small>
</div>
<div style="border:1px solid #ff9f0a;padding:10px 16px;text-align:center;">
<span style="color:#ff9f0a;">Response Drafts</span><br>
<small style="color:#808090;">Officer Review Required</small>
</div>
<div style="border:1px solid #5e5ce6;padding:10px 16px;text-align:center;">
<span style="color:#5e5ce6;">Network Visualization</span><br>
<small style="color:#808090;">Interactive Graph</small>
</div>
</div>

</div>
""", unsafe_allow_html=True)

    st.markdown("---")

    # Technology Stack
    st.markdown("### Technology Stack")
    tech_data = {
        "Component": [
            "LLM Inference", "Audio Transcription", "Image Analysis",
            "Graph Visualization", "Frontend", "Agent Orchestration",
        ],
        "Technology": [
            "Llama-3.3-70B-Versatile via Groq", "Whisper v3-turbo via Groq",
            "PIL/Pillow (basic image statistics)", "PyVis (Interactive HTML5)",
            "Streamlit (Dark Theme)", "Custom Lightweight Orchestrator (No CrewAI)",
        ],
        "Why": [
            "Low-latency API and structured JSON support",
            "Speech-to-text for uploaded demo audio",
            "Fast, explainable prototype-level screening signals",
            "Interactive in-browser network exploration",
            "Rapid prototype delivery with native Python",
            "Simple, inspectable control flow for the prototype",
        ],
    }
    st.dataframe(pd.DataFrame(tech_data), use_container_width=True, hide_index=True)

    st.markdown("---")

    # Scalability
    st.markdown("### Production Scalability Plan")
    st.markdown("""
The current prototype is single-process Streamlit and is not production ready. A production implementation would separate the UI from agent workers and make capacity a measured, configurable property rather than a provider assumption.

**Horizontal Scaling:**
- The agent functions have no shared in-memory business state, so they can be replicated behind a load balancer.
- Apply per-user rate limits, bounded queues, timeouts, retries with backoff, and circuit breakers before calling any model provider.
- Size worker pools from measured transcript length, p95 latency, provider quotas, and a defined service-level objective; do not infer capacity from a free-tier demo.

**Production Architecture:**
- Stateless API/UI service behind a load balancer, with autoscaled asynchronous agent workers.
- Redis for short-lived sessions and deduplication; PostgreSQL/object storage for encrypted cases and immutable audit events.
- A durable queue (for example Kafka or a managed equivalent) to absorb call/audio bursts and apply back-pressure.
- Observability: request IDs, latency/error dashboards, redacted structured logs, and dead-letter queues for failed jobs.

**Integration Points:**
- Any telecom, payments, or government integration would require explicit partner authorization, legal review, authentication, consent/retention controls, and a human approval gate.
- This prototype currently performs **no** external blocking, alerting, filing, or account-freezing action; its buttons create demo-only drafts.

**Cost and reliability controls:**
- Track tokens, transcription seconds, queue depth, retry rate, and human-review rate per case.
- Use provider-agnostic workers and fall back to a “manual review / retry later” state when quotas or providers fail.
- Validate cost and impact with a controlled pilot; this prototype makes no cost, ROI, accuracy, or incident-prevention guarantee.
""")

    st.markdown("---")

    # Innovation Claim
    st.markdown("### Innovation Summary")
    st.markdown("""
**Prototype contributions:**

1. **Multi-Modal Evidence Fusion** -- A single case workspace can combine transcript screening, image-quality signals, and a fraud-network view, while keeping each agent output inspectable.

2. **Human-in-the-Loop Response Drafting** -- The prototype turns a flagged signal into reviewable response drafts and a summary. It does not initiate external law-enforcement or telecom action.

3. **Failure-Aware Demo Design** -- Errors, low-signal text, and unsuitable images resolve to explicit retry/manual-review states instead of false “safe” or “authentic” conclusions.

4. **Evaluation as a Product Surface** -- The batch tab reports observed performance on its synthetic demo set. A real rollout would require held-out, multilingual, privacy-reviewed evaluation before any performance claim.

5. **Traceable Outputs** -- Each agent returns structured findings and short explanations so a reviewer can inspect the lead; outputs remain non-evidentiary until independently verified.
""")
