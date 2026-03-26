import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
import io
import random
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Construction Operations Platform",
    page_icon="🏗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Custom CSS - professional dark-friendly styling
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* Header area */
    .main-header {
        padding: 1.2rem 0 0.4rem 0;
    }
    .main-header h1 {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        font-size: 1rem;
        opacity: 0.6;
        margin-top: 0.15rem;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 16px 20px;
    }
    div[data-testid="stMetric"] label {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        opacity: 0.55;
    }

    /* Kanban card */
    .kanban-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 8px;
        padding: 12px 14px;
        margin-bottom: 10px;
        font-size: 0.85rem;
        line-height: 1.45;
    }
    .kanban-card .card-id {
        font-weight: 700;
        font-size: 0.78rem;
        opacity: 0.5;
    }
    .kanban-card .card-title {
        font-weight: 600;
        margin: 4px 0 6px 0;
    }
    .kanban-card .card-property {
        font-size: 0.78rem;
        opacity: 0.65;
    }

    /* Priority badges */
    .badge-critical { color: #ff4b4b; font-weight: 700; }
    .badge-high { color: #ffa62b; font-weight: 600; }
    .badge-medium { color: #4da6ff; }
    .badge-low { color: #7dde92; }

    /* Stage column headers */
    .stage-header {
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        padding-bottom: 8px;
        margin-bottom: 10px;
        border-bottom: 2px solid rgba(255,255,255,0.12);
        text-align: center;
    }

    /* Tab styling */
    button[data-baseweb="tab"] {
        font-size: 0.9rem;
    }

    /* Dataframe adjustments */
    .stDataFrame { font-size: 0.85rem; }

    /* Upload area */
    section[data-testid="stFileUploader"] {
        border: 2px dashed rgba(255,255,255,0.15);
        border-radius: 10px;
        padding: 8px;
    }

    /* Divider */
    hr { opacity: 0.12; }

    /* Hide default streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
STAGES = [
    "Deficiency Identified",
    "Estimate Requested",
    "Estimate Received",
    "Work Approved",
    "In Progress",
    "Completed",
    "Invoiced",
]

STAGE_COLORS = {
    "Deficiency Identified": "#ff4b4b",
    "Estimate Requested": "#ffa62b",
    "Estimate Received": "#ffe14d",
    "Work Approved": "#4da6ff",
    "In Progress": "#a78bfa",
    "Completed": "#7dde92",
    "Invoiced": "#94a3b8",
}

PRIORITY_BADGE = {
    "Critical": "badge-critical",
    "High": "badge-high",
    "Medium": "badge-medium",
    "Low": "badge-low",
}

CONTRACTORS = [
    "Arctic Mechanical Services",
    "ProFlow Plumbing Inc.",
    "Voltaic Electric Co.",
    "Summit Paving & Sealcoat",
    "Guardian Fire Protection",
    "Apex Elevator Corp.",
    "GreenScape Tree & Land",
    "Metro Flooring Solutions",
    "BuildRight General Contractors",
    "Apex Roofing & Waterproofing",
    "DoorTech Commercial Services",
    "ClearView Glass & Glazing",
]

DEFICIENCY_TYPES = [
    "Roof Leak", "HVAC Failure", "Plumbing Issue", "Electrical - Panel Upgrade",
    "Parking Lot - Pothole Repair", "Fire Alarm System", "Window Seal Failure",
    "Ceiling Tile Damage", "Loading Dock Door", "Elevator Maintenance",
    "Exterior Lighting", "Concrete Spalling", "Landscaping - Tree Removal",
    "Flooring - Carpet Replacement", "HVAC - Ductwork", "Restroom Renovation",
    "Roof Maintenance", "Security Camera System",
]

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    data_path = os.path.join(os.path.dirname(__file__), "sample_data", "deficiencies.json")
    with open(data_path, "r") as f:
        records = json.load(f)
    return records


def get_df():
    """Return a DataFrame from session state records."""
    return pd.DataFrame(st.session_state.records)


def init_session():
    if "records" not in st.session_state:
        st.session_state.records = load_data()
    if "next_id" not in st.session_state:
        st.session_state.next_id = 19  # next DEF-019


init_session()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="main-header">'
    "<h1>Construction Operations Automation Platform</h1>"
    "<p>Airtable + Email + Workflow Engine</p>"
    "</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_dashboard, tab_intake, tab_workflow, tab_subcontractor, tab_reports = st.tabs(
    ["Dashboard", "Estimate Intake", "Workflow Board", "Subcontractor Portal", "Reports"]
)

# ===================================================================
# TAB 1 - DASHBOARD
# ===================================================================
with tab_dashboard:
    df = get_df()

    # --- Top metrics row ---
    m1, m2, m3, m4, m5 = st.columns(5)

    open_items = len(df[df["stage"].isin(STAGES[:5])])
    completed = len(df[df["stage"] == "Completed"])
    invoiced = len(df[df["stage"] == "Invoiced"])
    total_est = df["estimated_cost"].dropna().sum()
    critical_count = len(df[(df["priority"] == "Critical") & df["stage"].isin(STAGES[:5])])

    m1.metric("Open Deficiencies", open_items)
    m2.metric("Completed", completed)
    m3.metric("Invoiced", invoiced)
    m4.metric("Total Estimated", f"${total_est:,.0f}")
    m5.metric("Critical Items", critical_count, delta=None)

    st.divider()

    # --- Charts row ---
    col_left, col_right = st.columns([1.1, 1])

    with col_left:
        st.markdown("##### Pipeline by Stage")
        stage_counts = df["stage"].value_counts().reindex(STAGES, fill_value=0)
        fig_bar = go.Figure(
            go.Bar(
                x=stage_counts.values,
                y=stage_counts.index,
                orientation="h",
                marker_color=[STAGE_COLORS[s] for s in stage_counts.index],
                text=stage_counts.values,
                textposition="auto",
            )
        )
        fig_bar.update_layout(
            height=340,
            margin=dict(l=0, r=20, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(size=12),
            yaxis=dict(autorange="reversed"),
            xaxis=dict(showgrid=False, showticklabels=False),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.markdown("##### Cost Distribution by Type")
        cost_by_type = (
            df.dropna(subset=["estimated_cost"])
            .groupby("deficiency_type")["estimated_cost"]
            .sum()
            .sort_values(ascending=False)
            .head(8)
        )
        fig_pie = px.pie(
            names=cost_by_type.index,
            values=cost_by_type.values,
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Set3,
        )
        fig_pie.update_layout(
            height=340,
            margin=dict(l=0, r=0, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
            legend=dict(font=dict(size=10)),
        )
        fig_pie.update_traces(textinfo="percent+value", texttemplate="%{percent:.0%}<br>$%{value:,.0f}")
        st.plotly_chart(fig_pie, use_container_width=True)

    st.divider()

    # --- Aging alerts ---
    st.markdown("##### Aging Alerts")
    aging_df = df[df["stage"].isin(STAGES[:5])].copy()
    aging_df["days_in_stage"] = aging_df["days_in_stage"].fillna(0).astype(int)
    overdue = aging_df[aging_df["days_in_stage"] >= 7].sort_values("days_in_stage", ascending=False)

    if len(overdue) > 0:
        for _, row in overdue.iterrows():
            badge = PRIORITY_BADGE.get(row["priority"], "")
            st.markdown(
                f'<div class="kanban-card">'
                f'<span class="card-id">{row["id"]}</span> &nbsp; '
                f'<span class="{badge}">{row["priority"]}</span><br>'
                f'<span class="card-title">{row["deficiency_type"]}</span> '
                f'<span class="card-property">| {row["property"]}</span><br>'
                f'Stage: <strong>{row["stage"]}</strong> &mdash; '
                f'<span style="color:#ff4b4b;font-weight:600;">{row["days_in_stage"]} days in stage</span>'
                f"</div>",
                unsafe_allow_html=True,
            )
    else:
        st.success("No items overdue. All items progressing within expected timelines.")

    st.divider()

    # --- Recent Activity table ---
    st.markdown("##### All Deficiency Records")
    display_df = df[["id", "property", "deficiency_type", "priority", "stage", "contractor", "estimated_cost", "days_in_stage"]].copy()
    display_df.columns = ["ID", "Property", "Type", "Priority", "Stage", "Contractor", "Est. Cost", "Days in Stage"]
    display_df["Est. Cost"] = display_df["Est. Cost"].apply(lambda x: f"${x:,.0f}" if pd.notna(x) else "-")
    display_df["Contractor"] = display_df["Contractor"].fillna("-")
    display_df["Days in Stage"] = display_df["Days in Stage"].fillna(0).astype(int)
    st.dataframe(display_df, use_container_width=True, hide_index=True, height=420)


# ===================================================================
# TAB 2 - ESTIMATE INTAKE
# ===================================================================
with tab_intake:
    st.markdown("##### PDF Estimate Intake")
    st.markdown(
        "Upload a contractor estimate PDF. The system will extract key data and create "
        "a new record in the Airtable pipeline automatically."
    )

    col_upload, col_preview = st.columns([1, 1.3])

    with col_upload:
        uploaded = st.file_uploader("Upload Estimate PDF", type=["pdf"], key="pdf_upload")

        if uploaded is not None:
            st.success(f"Received: **{uploaded.name}** ({uploaded.size / 1024:.1f} KB)")

            # Simulate extraction
            st.markdown("---")
            st.markdown("**Extracted Data** (AI-parsed)")
            mock_contractor = random.choice(CONTRACTORS)
            mock_cost = round(random.uniform(1500, 18000), 2)
            mock_items = random.randint(2, 6)
            mock_date = (datetime.now() - timedelta(days=random.randint(0, 5))).strftime("%Y-%m-%d")

            ext_contractor = st.text_input("Contractor", value=mock_contractor, key="ext_contractor")
            ext_date = st.text_input("Estimate Date", value=mock_date, key="ext_date")
            ext_total = st.number_input("Total Amount", value=mock_cost, format="%.2f", key="ext_total")

            st.markdown(f"**Line Items Detected:** {mock_items}")

            line_items_data = []
            item_descriptions = [
                "Mobilization & Setup", "Material - Primary", "Labor - Installation",
                "Debris Removal & Cleanup", "Permit & Inspection Fees", "Equipment Rental",
            ]
            remaining = mock_cost
            for i in range(mock_items):
                if i == mock_items - 1:
                    amt = round(remaining, 2)
                else:
                    amt = round(random.uniform(200, remaining / 2), 2)
                    remaining -= amt
                line_items_data.append({
                    "Item": item_descriptions[i % len(item_descriptions)],
                    "Amount": f"${amt:,.2f}",
                })
            st.dataframe(pd.DataFrame(line_items_data), use_container_width=True, hide_index=True)

    with col_preview:
        if uploaded is not None:
            st.markdown("##### Create Pipeline Record")
            st.markdown("Review the extracted data, then create a new deficiency record tied to this estimate.")

            with st.form("intake_form"):
                rec_property = st.selectbox("Property", [
                    "1420 Industrial Blvd, Unit 3A",
                    "875 Commerce Park Dr",
                    "2200 Westfield Plaza, Suite 110",
                    "560 Lakeshore Blvd, Building C",
                    "3350 Airport Industrial Way",
                    "1100 Riverside Corporate Center",
                    "445 Market Street, Floor 4",
                ])
                rec_type = st.selectbox("Deficiency Type", DEFICIENCY_TYPES)
                rec_priority = st.selectbox("Priority", ["Critical", "High", "Medium", "Low"])
                rec_description = st.text_area("Description", height=100)
                rec_notes = st.text_area("Notes", value="Estimate auto-imported from PDF upload.", height=68)

                submitted = st.form_submit_button("Create Record in Airtable", use_container_width=True, type="primary")

                if submitted:
                    new_id = f"DEF-{st.session_state.next_id:03d}"
                    st.session_state.next_id += 1
                    new_record = {
                        "id": new_id,
                        "property": rec_property,
                        "deficiency_type": rec_type,
                        "description": rec_description,
                        "priority": rec_priority,
                        "stage": "Estimate Received",
                        "reported_date": datetime.now().strftime("%Y-%m-%d"),
                        "estimated_cost": ext_total,
                        "contractor": ext_contractor,
                        "contact_email": None,
                        "notes": rec_notes,
                        "photos": [],
                        "invoice_number": None,
                        "days_in_stage": 0,
                    }
                    st.session_state.records.append(new_record)
                    st.success(f"Record **{new_id}** created and synced to Airtable.")
                    st.markdown(
                        f"**Outlook Draft:** Pre-filled email draft created for {ext_contractor} "
                        f"confirming estimate receipt and requesting scheduling timeline."
                    )
        else:
            st.info("Upload a PDF on the left to begin the intake process.")
            st.markdown("---")
            st.markdown("##### How It Works")
            st.markdown(
                "1. Contractor emails estimate PDF to your intake address\n"
                "2. System auto-detects new estimate emails in Outlook\n"
                "3. AI extracts contractor, amounts, line items, and dates\n"
                "4. Record created in Airtable with stage set to *Estimate Received*\n"
                "5. Pre-filled Outlook draft created for your review (never auto-sends)"
            )


# ===================================================================
# TAB 3 - WORKFLOW BOARD (Kanban)
# ===================================================================
with tab_workflow:
    st.markdown("##### 7-Stage Workflow Board")
    st.caption("Click any item below to advance it to the next stage, add notes, or reassign.")

    df = get_df()

    # Use a compact 4-then-3 layout so columns aren't too narrow
    row1_cols = st.columns(4)
    row2_cols = st.columns([1, 1, 1, 1])

    all_cols = row1_cols + row2_cols[:3]  # 7 columns total

    for idx, stage in enumerate(STAGES):
        col = all_cols[idx]
        stage_items = df[df["stage"] == stage]

        with col:
            color = STAGE_COLORS[stage]
            short_name = stage.replace("Deficiency ", "").replace("Estimate ", "Est. ")
            st.markdown(
                f'<div class="stage-header" style="color:{color};">'
                f"{short_name} ({len(stage_items)})</div>",
                unsafe_allow_html=True,
            )

            for _, row in stage_items.iterrows():
                badge_class = PRIORITY_BADGE.get(row["priority"], "")
                contractor_line = f"<br><span style='opacity:0.5;font-size:0.75rem;'>{row['contractor']}</span>" if row.get("contractor") else ""
                cost_line = f" | ${row['estimated_cost']:,.0f}" if pd.notna(row.get("estimated_cost")) else ""

                st.markdown(
                    f'<div class="kanban-card">'
                    f'<span class="card-id">{row["id"]}</span>'
                    f' <span class="{badge_class}" style="font-size:0.75rem;">{row["priority"]}</span>'
                    f'{cost_line}'
                    f'<div class="card-title">{row["deficiency_type"]}</div>'
                    f'<div class="card-property">{row["property"]}</div>'
                    f'{contractor_line}'
                    f"</div>",
                    unsafe_allow_html=True,
                )

    st.divider()

    # --- Stage transition controls ---
    st.markdown("##### Advance a Work Item")
    adv_col1, adv_col2, adv_col3 = st.columns([1, 1, 1.5])

    active_records = [r for r in st.session_state.records if r["stage"] != "Invoiced"]
    record_labels = [f'{r["id"]} - {r["deficiency_type"]} ({r["stage"]})' for r in active_records]

    with adv_col1:
        selected_label = st.selectbox("Select Item", record_labels, key="adv_select")

    if selected_label:
        sel_id = selected_label.split(" - ")[0]
        sel_record = next((r for r in st.session_state.records if r["id"] == sel_id), None)

        if sel_record:
            current_idx = STAGES.index(sel_record["stage"])
            next_stage = STAGES[current_idx + 1] if current_idx < len(STAGES) - 1 else None

            with adv_col2:
                if next_stage:
                    st.markdown(f"**Current:** {sel_record['stage']}")
                    st.markdown(f"**Next:** {next_stage}")
                else:
                    st.info("This item is already at the final stage.")

            with adv_col3:
                if next_stage:
                    transition_note = st.text_input("Transition Note (optional)", key="trans_note")
                    assign_contractor = None
                    if next_stage == "Estimate Requested":
                        assign_contractor = st.selectbox("Assign Contractor", ["(keep current)"] + CONTRACTORS, key="assign_contr")

                    if st.button(f"Advance to {next_stage}", type="primary", key="advance_btn"):
                        for r in st.session_state.records:
                            if r["id"] == sel_id:
                                r["stage"] = next_stage
                                r["days_in_stage"] = 0
                                if transition_note:
                                    r["notes"] = (r.get("notes") or "") + f" | {transition_note}"
                                if assign_contractor and assign_contractor != "(keep current)":
                                    r["contractor"] = assign_contractor
                                break
                        st.success(f"{sel_id} advanced to **{next_stage}**.")

                        if next_stage in ["Estimate Requested", "Work Approved"]:
                            contractor_name = sel_record.get("contractor") or "contractor"
                            st.info(f"Outlook draft created: notification to {contractor_name} regarding stage change.")

                        st.rerun()


# ===================================================================
# TAB 4 - SUBCONTRACTOR PORTAL
# ===================================================================
with tab_subcontractor:
    st.markdown("##### Subcontractor Portal")
    st.markdown("Subcontractors use this portal to upload progress photos, completion evidence, and mark work as done.")

    df = get_df()
    in_progress = df[df["stage"].isin(["In Progress", "Work Approved"])].to_dict("records")

    if not in_progress:
        st.info("No items currently in progress or awaiting work start.")
    else:
        portal_col1, portal_col2 = st.columns([1, 1.5])

        with portal_col1:
            work_labels = [
                f'{r["id"]} - {r["deficiency_type"]} @ {r["property"]}'
                for r in in_progress
            ]
            selected_work = st.selectbox("Select Work Order", work_labels, key="sub_select")
            sel_work_id = selected_work.split(" - ")[0]
            sel_work_record = next((r for r in st.session_state.records if r["id"] == sel_work_id), None)

            if sel_work_record:
                st.markdown("---")
                st.markdown(f"**ID:** {sel_work_record['id']}")
                st.markdown(f"**Type:** {sel_work_record['deficiency_type']}")
                st.markdown(f"**Property:** {sel_work_record['property']}")
                st.markdown(f"**Stage:** {sel_work_record['stage']}")
                st.markdown(f"**Contractor:** {sel_work_record.get('contractor', 'Unassigned')}")
                if sel_work_record.get("estimated_cost"):
                    st.markdown(f"**Budget:** ${sel_work_record['estimated_cost']:,.2f}")

                existing_photos = sel_work_record.get("photos", [])
                if existing_photos:
                    st.markdown(f"**Uploaded Photos:** {len(existing_photos)}")
                    for p in existing_photos:
                        st.markdown(f"- {p}")

        with portal_col2:
            if sel_work_record:
                st.markdown("##### Upload Progress Photos")
                photos = st.file_uploader(
                    "Drag and drop photos here",
                    type=["jpg", "jpeg", "png"],
                    accept_multiple_files=True,
                    key="photo_upload",
                )

                if photos:
                    st.success(f"{len(photos)} photo(s) ready to upload.")
                    for photo in photos:
                        st.image(photo, width=200, caption=photo.name)

                st.markdown("---")
                st.markdown("##### Completion Report")

                with st.form("completion_form"):
                    comp_notes = st.text_area(
                        "Work Completion Notes",
                        placeholder="Describe the work completed, any issues encountered, and materials used...",
                        height=120,
                    )
                    comp_hours = st.number_input("Total Labor Hours", min_value=0.0, step=0.5, value=0.0)
                    comp_materials = st.text_input("Materials Used (brief summary)")
                    mark_complete = st.checkbox("Mark work as COMPLETED")

                    sub_submitted = st.form_submit_button("Submit Report", use_container_width=True, type="primary")

                    if sub_submitted:
                        photo_names = [p.name for p in photos] if photos else []
                        for r in st.session_state.records:
                            if r["id"] == sel_work_id:
                                r["photos"] = r.get("photos", []) + photo_names
                                if comp_notes:
                                    r["notes"] = (r.get("notes") or "") + f" | Subcontractor: {comp_notes}"
                                if mark_complete:
                                    r["stage"] = "Completed"
                                    r["days_in_stage"] = 0
                                break

                        st.success("Report submitted successfully.")
                        if photo_names:
                            st.info(f"{len(photo_names)} photo(s) attached to record.")
                        if mark_complete:
                            st.info(f"{sel_work_id} moved to **Completed**. Outlook draft created for property manager notification.")
                            st.rerun()


# ===================================================================
# TAB 5 - REPORTS
# ===================================================================
with tab_reports:
    st.markdown("##### Report Generator")
    st.markdown("Generate Excel reports filtered by date range, stage, and contractor. Reports include all record details and summary statistics.")

    df = get_df()

    rpt_col1, rpt_col2 = st.columns([1, 2])

    with rpt_col1:
        st.markdown("**Filters**")

        rpt_stages = st.multiselect(
            "Stage",
            STAGES,
            default=STAGES,
            key="rpt_stages",
        )

        contractors_in_data = sorted(df["contractor"].dropna().unique().tolist())
        rpt_contractors = st.multiselect(
            "Contractor",
            contractors_in_data,
            default=contractors_in_data,
            key="rpt_contractors",
        )

        rpt_priorities = st.multiselect(
            "Priority",
            ["Critical", "High", "Medium", "Low"],
            default=["Critical", "High", "Medium", "Low"],
            key="rpt_priorities",
        )

        rpt_date_from = st.date_input("From Date", value=datetime(2026, 2, 1), key="rpt_from")
        rpt_date_to = st.date_input("To Date", value=datetime(2026, 3, 31), key="rpt_to")

    # Apply filters
    filtered = df.copy()
    filtered = filtered[filtered["stage"].isin(rpt_stages)]
    filtered = filtered[filtered["priority"].isin(rpt_priorities)]
    if rpt_contractors:
        filtered = filtered[
            filtered["contractor"].isin(rpt_contractors) | filtered["contractor"].isna()
        ]
    filtered["reported_date_dt"] = pd.to_datetime(filtered["reported_date"])
    filtered = filtered[
        (filtered["reported_date_dt"] >= pd.Timestamp(rpt_date_from))
        & (filtered["reported_date_dt"] <= pd.Timestamp(rpt_date_to))
    ]

    with rpt_col2:
        st.markdown(f"**Preview** ({len(filtered)} records)")

        preview_df = filtered[
            ["id", "property", "deficiency_type", "priority", "stage", "contractor", "estimated_cost", "reported_date"]
        ].copy()
        preview_df.columns = ["ID", "Property", "Type", "Priority", "Stage", "Contractor", "Est. Cost", "Date"]
        preview_df["Est. Cost"] = preview_df["Est. Cost"].apply(lambda x: f"${x:,.0f}" if pd.notna(x) else "-")
        preview_df["Contractor"] = preview_df["Contractor"].fillna("-")
        st.dataframe(preview_df, use_container_width=True, hide_index=True, height=320)

        # Summary stats
        sum_col1, sum_col2, sum_col3, sum_col4 = st.columns(4)
        sum_col1.metric("Records", len(filtered))
        sum_col2.metric("Total Est. Cost", f"${filtered['estimated_cost'].dropna().sum():,.0f}")
        sum_col3.metric("Avg. Days in Stage", f"{filtered['days_in_stage'].fillna(0).mean():.1f}")
        sum_col4.metric("Unique Contractors", filtered["contractor"].dropna().nunique())

        # Generate Excel
        st.markdown("---")
        if st.button("Generate Excel Report", type="primary", key="gen_excel"):
            output = io.BytesIO()
            export_df = filtered.drop(columns=["reported_date_dt"], errors="ignore").copy()

            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                # Detail sheet
                export_df.to_excel(writer, index=False, sheet_name="Deficiency Detail")

                # Summary by stage
                stage_summary = (
                    filtered.groupby("stage")
                    .agg(
                        Count=("id", "count"),
                        Total_Cost=("estimated_cost", "sum"),
                        Avg_Days=("days_in_stage", "mean"),
                    )
                    .reindex(STAGES)
                    .fillna(0)
                )
                stage_summary.to_excel(writer, sheet_name="Summary by Stage")

                # Summary by contractor
                contr_summary = (
                    filtered.dropna(subset=["contractor"])
                    .groupby("contractor")
                    .agg(
                        Count=("id", "count"),
                        Total_Cost=("estimated_cost", "sum"),
                    )
                    .sort_values("Total_Cost", ascending=False)
                )
                contr_summary.to_excel(writer, sheet_name="Summary by Contractor")

            output.seek(0)
            st.download_button(
                label="Download Excel File",
                data=output,
                file_name=f"deficiency_report_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            st.success("Report generated. Click the download button above.")

    st.divider()

    # --- Charts in reports tab ---
    st.markdown("##### Visual Summary")
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("###### Records by Priority")
        priority_counts = filtered["priority"].value_counts()
        fig_pri = px.bar(
            x=priority_counts.index,
            y=priority_counts.values,
            color=priority_counts.index,
            color_discrete_map={
                "Critical": "#ff4b4b",
                "High": "#ffa62b",
                "Medium": "#4da6ff",
                "Low": "#7dde92",
            },
            labels={"x": "Priority", "y": "Count"},
        )
        fig_pri.update_layout(
            height=280,
            margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
        )
        st.plotly_chart(fig_pri, use_container_width=True)

    with chart_col2:
        st.markdown("###### Cost by Contractor")
        cost_by_contr = (
            filtered.dropna(subset=["estimated_cost", "contractor"])
            .groupby("contractor")["estimated_cost"]
            .sum()
            .sort_values(ascending=True)
        )
        if len(cost_by_contr) > 0:
            fig_contr = go.Figure(
                go.Bar(
                    x=cost_by_contr.values,
                    y=cost_by_contr.index,
                    orientation="h",
                    marker_color="#4da6ff",
                    text=[f"${v:,.0f}" for v in cost_by_contr.values],
                    textposition="auto",
                )
            )
            fig_contr.update_layout(
                height=280,
                margin=dict(l=0, r=20, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(showgrid=False, showticklabels=False),
                yaxis=dict(showgrid=False),
            )
            st.plotly_chart(fig_contr, use_container_width=True)
        else:
            st.info("No cost data available for the selected filters.")
