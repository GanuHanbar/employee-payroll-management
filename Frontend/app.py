import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import textwrap

# --- Page Setup ---
st.set_page_config(
    page_title="EPM Core | Enterprise Dark Terminal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize active navigation module state
if "active_nav" not in st.session_state:
    st.session_state["active_nav"] = "Dashboard"

def set_nav(nav_name):
    st.session_state["active_nav"] = nav_name

# --- High-Contrast Dark, Neon Table & Custom CSS ---
st.markdown("""
<style>
    /* Absolute Jet-Black Foundation */
    .stApp {
        background: #05070E;
        color: #F8FAFC;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Sidebar Foundation */
    section[data-testid="stSidebar"] {
        background-color: #090D16 !important;
        border-right: 1px solid #1E293B;
    }

    /* Interface Instruction & Comment Boxes */
    .hint-callout {
        background: rgba(15, 23, 42, 0.95);
        border: 1px solid #334155;
        border-left: 4px solid #38BDF8;
        padding: 12px 16px;
        border-radius: 8px;
        margin: 12px 0 20px 0;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);
    }
    .hint-title {
        color: #38BDF8;
        font-weight: 700;
        font-size: 0.85rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        display: block;
        margin-bottom: 3px;
    }
    .hint-desc {
        color: #E2E8F0;
        font-size: 0.92rem;
        margin: 0;
    }

    /* Field Micro-Labels (Glowing Accent Tags) */
    .field-tag {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        padding: 2px 8px;
        border-radius: 4px;
        margin-bottom: 6px;
    }
    .tag-cyan { background: rgba(56, 189, 248, 0.15); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.4); }
    .tag-emerald { background: rgba(52, 211, 153, 0.15); color: #34D399; border: 1px solid rgba(52, 211, 153, 0.4); }
    .tag-amber { background: rgba(251, 191, 36, 0.15); color: #FBBF24; border: 1px solid rgba(251, 191, 36, 0.4); }
    .tag-purple { background: rgba(192, 132, 252, 0.15); color: #C084FC; border: 1px solid rgba(192, 132, 252, 0.4); }

    /* Glassmorphism Header */
    .portal-hero {
        padding: 1.5rem 2rem;
        background: linear-gradient(135deg, #0F172A 0%, #111827 100%);
        border: 1px solid #1E293B;
        border-left: 5px solid #6366F1;
        border-radius: 12px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7);
    }
    .portal-hero h2 {
        margin: 0;
        color: #FFFFFF;
        font-size: 1.8rem;
        font-weight: 800;
    }
    .portal-hero p {
        margin-top: 6px;
        color: #94A3B8;
        font-size: 0.95rem;
    }

    /* Form Input Fields */
    .stTextInput > div > div > input, 
    .stNumberInput > div > div > input,
    .stSelectbox > div > div {
        background-color: #0F172A !important;
        color: #FFFFFF !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
    .stTextInput > div > div > input:focus, 
    .stNumberInput > div > div > input:focus {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 10px rgba(56, 189, 248, 0.3) !important;
    }

    /* Metric Counters */
    div[data-testid="stMetric"] {
        background: #0B1120 !important;
        border: 1px solid #1E293B !important;
        border-radius: 12px !important;
        padding: 16px 20px !important;
    }
    div[data-testid="stMetricValue"] {
        color: #38BDF8 !important;
        font-weight: 800 !important;
    }

    /* Action Buttons */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #4F46E5, #6366F1) !important;
        border: none !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
        box-shadow: 0 0 15px rgba(99, 102, 241, 0.4);
    }

    /* --- Modern Glowing Data Table --- */
    div[data-testid="stDataFrame"] {
        border: 1px solid #1E293B !important;
        border-radius: 12px !important;
        overflow: hidden !important;
        background-color: #090D16 !important;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.6), 0 0 15px rgba(56, 189, 248, 0.05) !important;
    }
    div[data-testid="stDataFrame"] div[role="columnheader"] {
        background-color: #0F172A !important;
        color: #38BDF8 !important;
        font-weight: 700 !important;
        font-size: 0.82rem !important;
        letter-spacing: 0.05em !important;
        text-transform: uppercase !important;
        border-bottom: 2px solid #334155 !important;
    }
    div[data-testid="stDataFrame"] div[role="gridcell"] {
        background-color: #090D16 !important;
        color: #F1F5F9 !important;
        font-size: 0.88rem !important;
        border-bottom: 1px solid #1E293B !important;
        border-right: 1px solid rgba(255, 255, 255, 0.03) !important;
    }
    div[data-testid="stDataFrame"] div[role="row"]:hover div[role="gridcell"] {
        background-color: #1E293B !important;
        color: #38BDF8 !important;
        transition: all 0.15s ease-in-out !important;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #10B981, #059669) !important;
        color: #FFFFFF !important;
        border: 1px solid #34D399 !important;
        box-shadow: 0 0 14px rgba(16, 185, 129, 0.4) !important;
    }
    /* All form buttons (Save / Delete) will follow this danger red style */
div[data-testid="stFormSubmitButton"] > button {
    background-color: #EF4444 !important;
    color: white !important;
    border: none !important;
}

div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #DC2626 !important;
}
    
</style>
""", unsafe_allow_html=True)

API_BASE_URL = "http://127.0.0.1:8000"

# --- Sidebar (Navigated with Action Buttons) ---
with st.sidebar:
    st.markdown("## ⚡ EPM Core")
    st.markdown("""
    <div style="margin-bottom: 15px;">
        <span class="field-tag tag-cyan">FastAPI Gateway</span>
          <span class="field-tag tag-purple">PostgreSQL Engine</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Server Gateway Status Ping
    try:
        health_check = requests.get(f"{API_BASE_URL}/docs", timeout=2)
        if health_check.status_code == 200:
            st.markdown('<span class="field-tag tag-emerald">● Gateway Live (Port 8000)</span>', unsafe_allow_html=True)
    except requests.exceptions.RequestException:
        st.markdown('<span class="field-tag tag-amber">● Gateway Disconnected</span>', unsafe_allow_html=True)

    st.write("")
    st.markdown('<span class="field-tag tag-cyan">Portal Navigation Menu</span>', unsafe_allow_html=True)

    # Dynamic Navigation Buttons
    nav_buttons = [
        ("📊 Dashboard & Registry", "Dashboard"),
        ("👤 Register Personnel", "Register"),
        ("⚙️ Manage & Mutate Record", "Manage"),
        ("💳 Automated Payroll Hub", "Payroll")
    ]

    for label, target in nav_buttons:
        is_active = (st.session_state["active_nav"] == target)
        btn_type = "primary" if is_active else "secondary"
        if st.button(label, use_container_width=True, type=btn_type, key=f"nav_btn_{target}"):
            set_nav(target)
            st.rerun()

    st.divider()
    st.markdown('<span class="field-tag tag-cyan">Live Target Host</span>', unsafe_allow_html=True)
    st.code(API_BASE_URL, language="http")

def parse_api_error(res):
    try:
        data = res.json()
        if "detail" in data:
            return data["detail"]
        if "message" in data:
            return data["message"]
        return str(data)
    except Exception:
        return res.text

# =========================================================
# 1. DASHBOARD & REGISTRY
# =========================================================
if st.session_state["active_nav"] == "Dashboard":
    st.markdown("""
    <div class="portal-hero">
        <h2>📊 EMPLOYEE AND PAYROLL MANAGEMENT SYSTEM</h2>
        <p>Live corporate headcount analytics, compensation summaries, and division filters.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hint-callout">
        <span class="hint-title">💡 System Guideline: Query & Pagination</span>
        <p class="hint-desc">Use the parameters below to page through large employee datasets or filter by specific corporate units.</p>
    </div>
    """, unsafe_allow_html=True)

    f1, f2, f3 = st.columns([3, 1, 1])
    with f1:
        st.markdown('<span class="field-tag tag-cyan">Query Filter</span>', unsafe_allow_html=True)
        dept_filter = st.text_input("Filter by Department", placeholder="e.g. IT, HR, Engineering", label_visibility="collapsed")
    with f2:
        st.markdown('<span class="field-tag tag-purple">Batch Size</span>', unsafe_allow_html=True)
        limit_val = st.number_input("Limit", min_value=5, max_value=200, value=50, step=5, label_visibility="collapsed")
    with f3:
        st.markdown('<span class="field-tag tag-purple">Row Offset</span>', unsafe_allow_html=True)
        skip_val = st.number_input("Skip", min_value=0, max_value=500, value=0, step=5, label_visibility="collapsed")

    params = {"skip": skip_val, "limit": limit_val}
    if dept_filter.strip():
        params["department"] = dept_filter.strip()
        
    res = requests.get(f"{API_BASE_URL}/employees/", params=params)

    if res.status_code == 200:
        employees = res.json()
        total_retrieved = len(employees)
        active_count = sum(1 for e in employees if e.get("status") == "ACTIVE")
        avg_base = (
            sum(float(e.get("base_salary", 0)) for e in employees) / total_retrieved 
            if total_retrieved > 0 else 0.0
        )

        st.write("")
        c1, c2, c3 = st.columns(3)
        c1.metric("Retrieved Records", f"{total_retrieved}")
        c2.metric("Active Personnel", f"{active_count}")
        c3.metric("Average Base Salary", f"₹{avg_base:,.2f}")

        st.write("")
        if total_retrieved > 0:
            df = pd.DataFrame(employees)
            cols = ["id", "first_name", "last_name", "email", "department", "designation", "base_salary", "status", "joining_date"]
            ordered_cols = [c for c in cols if c in df.columns]

            # --- Attractive Dark Neon Custom Employee Table ---
            table_rows = ""
            for _, r in df.iterrows():
                eid = str(r.get("id", "")).replace("#", "")
                fname = r.get("first_name", "")
                lname = r.get("last_name", "")
                email = r.get("email", "")
                dept = r.get("department", "")
                desig = r.get("designation", "")
                st_val = str(r.get("status", "ACTIVE"))
                hdate = str(r.get("joining_date", ""))[:10]
                
                try:
                    s_clean = float(str(r.get("base_salary", 0)).replace("₹", "").replace(",", ""))
                    sal_fmt = f"₹{s_clean:,.2f}"
                except ValueError:
                    sal_fmt = f"₹{r.get('base_salary', 0)}"

                st_class = "tbl-status-active" if st_val == "ACTIVE" else "tbl-status-other"

                table_rows += f"""<tr>
<td class="tbl-id">#{eid}</td>
<td class="tbl-name">{fname} {lname}</td>
<td class="tbl-email">{email}</td>
<td><span class="tbl-badge-dept">{dept}</span></td>
<td>{desig}</td>
<td class="tbl-salary">{sal_fmt}</td>
<td><span class="{st_class}">{st_val}</span></td>
<td style="color:#94A3B8;">{hdate}</td>
</tr>"""

            raw_html = f"""
<style>
.neon-table-container {{
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(56, 189, 248, 0.25);
    background: #090D16;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.55);
    margin: 15px 0 25px 0;
}}
.neon-table {{
    width: 100%;
    border-collapse: collapse;
    font-family: 'Inter', sans-serif;
    font-size: 13.5px;
    color: #E2E8F0;
}}
.neon-table thead tr {{
    background: #0F172A;
    border-bottom: 2px solid rgba(56, 189, 248, 0.35);
    text-align: left;
}}
.neon-table th {{
    padding: 14px 16px;
    color: #38BDF8;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}}
.neon-table td {{
    padding: 13px 16px;
    border-bottom: 1px solid #1E293B;
    vertical-align: middle;
}}
.neon-table tbody tr:hover {{
    background-color: rgba(30, 41, 59, 0.6);
}}
.tbl-id {{ color: #38BDF8; font-weight: 700; }}
.tbl-name {{ color: #FFFFFF; font-weight: 600; }}
.tbl-email {{ color: #94A3B8; font-size: 12.5px; }}
.tbl-badge-dept {{
    background: rgba(148, 163, 184, 0.12);
    border: 1px solid rgba(148, 163, 184, 0.25);
    color: #CBD5E1;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 11.5px;
}}
.tbl-salary {{ color: #34D399; font-weight: 600; }}
.tbl-status-active {{
    background: rgba(52, 211, 153, 0.15);
    color: #34D399;
    border: 1px solid rgba(52, 211, 153, 0.35);
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
}}
.tbl-status-other {{
    background: rgba(239, 68, 68, 0.15);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.35);
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
}}
</style>
<div class="neon-table-container">
    <table class="neon-table">
        <thead>
            <tr>
                <th>ID #</th>
                <th>Employee</th>
                <th>Corporate Email</th>
                <th>Department</th>
                <th>Designation</th>
                <th>Monthly Base</th>
                <th>State</th>
                <th>Hire Date</th>
            </tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>
</div>
"""
            st.markdown(textwrap.dedent(raw_html), unsafe_allow_html=True)
        else:
            st.info("No employee records match the given criteria.")
    else:
        st.warning(f"Notification: {parse_api_error(res)}")

# =========================================================
# 2. REGISTER PERSONNEL
# =========================================================
elif st.session_state["active_nav"] == "Register":
    st.markdown("""
    <div class="portal-hero">
        <h2>👤 Onboard New Personnel</h2>
        <p>Register verified staff into database tables. All fields marked with an asterisk (*) are strictly validated.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hint-callout">
        <span class="hint-title">📝 Data Entry Validation</span>
        <p class="hint-desc">Emails must be globally unique. Base salary must be a positive decimal greater than 0.00.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("onboard_form", clear_on_submit=True):
        r1, r2 = st.columns(2)
        with r1:
            st.markdown('<span class="field-tag tag-cyan">Personal Identity</span>', unsafe_allow_html=True)
            first_name = st.text_input("First Name *", placeholder="e.g. Raj")
            st.markdown('<span class="field-tag tag-cyan">Corporate Communication</span>', unsafe_allow_html=True)
            email = st.text_input("Corporate Email *", placeholder="raj.patil@company.com")
            st.markdown('<span class="field-tag tag-emerald">Workplace Unit</span>', unsafe_allow_html=True)
            department = st.text_input("Department *", placeholder="e.g. Engineering")
        with r2:
            st.markdown('<span class="field-tag tag-cyan">Family Name</span>', unsafe_allow_html=True)
            last_name = st.text_input("Last Name *", placeholder="e.g. Patil")
            st.markdown('<span class="field-tag tag-emerald">Professional Role</span>', unsafe_allow_html=True)
            designation = st.text_input("Job Title *", placeholder="e.g. Software Engineer")
            st.markdown('<span class="field-tag tag-purple">Financial Base</span>', unsafe_allow_html=True)
            base_salary = st.number_input("Base Monthly Salary (₹) *", min_value=1.0, value=60000.0, step=1000.0)

        st.write("")
        submitted = st.form_submit_button("Commit & Add Staff Member", type="primary")

        if submitted:
            if not all([first_name.strip(), last_name.strip(), email.strip(), department.strip(), designation.strip()]):
                st.error("Validation Error: Please fill in all mandatory fields.")
            else:
                payload = {
                    "first_name": first_name.strip(),
                    "last_name": last_name.strip(),
                    "email": email.strip(),
                    "department": department.strip(),
                    "designation": designation.strip(),
                    "base_salary": base_salary
                }
                res = requests.post(f"{API_BASE_URL}/employees/", json=payload)
                if res.status_code == 201:
                    new_id = res.json().get('id')
                    st.success(f"🎉 Employee record successfully generated! Assigned ID: **#{new_id}**")
                else:
                    st.error(f"Error ({res.status_code}): {parse_api_error(res)}")

# =========================================================
# 3. MANAGE & MUTATE RECORD (Direct Dual Input: ID or Date)
# =========================================================
elif st.session_state["active_nav"] == "Manage":
    st.markdown("""
    <div class="portal-hero">
        <h2>⚙️ Staff Record Mutation & Controls</h2>
        <p>Inspect existing profile attributes by ID or Hire Date, run PUT updates, or decommission records.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hint-callout">
        <span class="hint-title">⚡ Quick Search</span>
        <p class="hint-desc">Enter an <strong>Employee ID</strong> or pick a <strong>Joining Date</strong> (or both) to pull details.</p>
    </div>
    """, unsafe_allow_html=True)

    # 1 Row: ID and Date side-by-side with single Fetch button
    c_id, c_date, c_btn = st.columns([2, 2, 1])
    with c_id:
        st.markdown('<span class="field-tag tag-cyan">Target Employee ID</span>', unsafe_allow_html=True)
        search_id = st.text_input("Emp ID", placeholder="e.g. 1", key="m_search_id", label_visibility="collapsed")
    with c_date:
        st.markdown('<span class="field-tag tag-amber">Target Joining Date</span>', unsafe_allow_html=True)
        search_date = st.date_input("Joining Date", value=None, key="m_search_date", label_visibility="collapsed")
    with c_btn:
        st.markdown('<span class="field-tag tag-purple">Action</span>', unsafe_allow_html=True)
        fetch_btn = st.button("🔍 Search Profile", type="primary", use_container_width=True)

    if fetch_btn:
        id_val = int(search_id.strip()) if search_id.strip().isdigit() else None
        date_val = str(search_date) if search_date else None

        if not id_val and not date_val:
            st.warning("Please provide either an Employee ID or a Joining Date to search.")
        else:
            try:
                # Case 1: Search strictly by ID
                if id_val and not date_val:
                    res = requests.get(f"{API_BASE_URL}/employees/{id_val}")
                    if res.status_code == 200:
                        st.session_state["loaded_employee"] = res.json()
                        st.session_state.pop("search_results", None)
                    else:
                        st.session_state.pop("loaded_employee", None)
                        st.error(f"❌ Employee #{id_val} not found.")

                # Case 2: Search by Joining Date (or both ID and Date combined)
                else:
                    params = {}
                    if id_val:
                        params["employee_id"] = id_val
                    if date_val:
                        params["joining_date"] = date_val

                    res = requests.get(f"{API_BASE_URL}/employees/search/", params=params)
                    if res.status_code == 200:
                        results = res.json()
                        if len(results) == 1:
                            st.session_state["loaded_employee"] = results[0]
                            st.session_state.pop("search_results", None)
                        elif len(results) > 1:
                            st.session_state["search_results"] = results
                            st.session_state.pop("loaded_employee", None)
                        else:
                            st.session_state.pop("loaded_employee", None)
                            st.session_state.pop("search_results", None)
                            st.info("No matching records found.")
                    else:
                        st.session_state.pop("loaded_employee", None)
                        st.session_state.pop("search_results", None)
                        st.error(f"❌ {parse_api_error(res)}")
            except requests.exceptions.RequestException:
                st.error("🚨 Backend server is unreachable. Ensure Uvicorn is active.")

    # Dropdown appears only if multiple people share the same joining date
    if "search_results" in st.session_state and st.session_state["search_results"]:
        st.write("")
        st.info("Multiple employees matched your search. Select one below to view:")
        emp_options = {
            f"ID #{e['id']} - {e['first_name']} {e['last_name']} ({e.get('designation', '')} - {e.get('department', '')})": e 
            for e in st.session_state["search_results"]
        }
        chosen = st.selectbox("Matching Personnel", list(emp_options.keys()))
        if st.button("Load Selected Profile", type="primary"):
            st.session_state["loaded_employee"] = emp_options[chosen]
            st.session_state.pop("search_results", None)
            st.rerun()

    # Form Editor for the Loaded Record
    if "loaded_employee" in st.session_state and st.session_state["loaded_employee"]:
        emp = st.session_state["loaded_employee"]
        st.write("")
        st.markdown(f"""
        <div style="background: #0B1120; padding: 12px 18px; border-radius: 8px; border-left: 4px solid #38BDF8; margin-bottom: 20px;">
            Target Profile: <strong>{emp['first_name']} {emp['last_name']}</strong> &nbsp;|&nbsp; 
            ID: <code>#{emp['id']}</code> &nbsp;|&nbsp; 
            Joining Date: <code>{emp.get('joining_date')}</code> &nbsp;|&nbsp; 
            Status: <code>{emp.get('status')}</code>
        </div>
        """, unsafe_allow_html=True)

        with st.form("mutation_form"):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown('<span class="field-tag tag-cyan">Given Name</span>', unsafe_allow_html=True)
                u_fname = st.text_input("First Name", value=emp.get("first_name", ""), label_visibility="collapsed")
                st.markdown('<span class="field-tag tag-cyan">Corporate Email</span>', unsafe_allow_html=True)
                u_email = st.text_input("Email", value=emp.get("email", ""), label_visibility="collapsed")
                st.markdown('<span class="field-tag tag-emerald">Assigned Dept</span>', unsafe_allow_html=True)
                u_dept = st.text_input("Department", value=emp.get("department", ""), label_visibility="collapsed")
                st.markdown('<span class="field-tag tag-amber">Employment State</span>', unsafe_allow_html=True)
                status_opts = ["ACTIVE", "ON_LEAVE", "TERMINATED"]
                curr_idx = status_opts.index(emp.get("status", "ACTIVE")) if emp.get("status") in status_opts else 0
                u_status = st.selectbox("Status", status_opts, index=curr_idx, label_visibility="collapsed")

            with c2:
                st.markdown('<span class="field-tag tag-cyan">Surname</span>', unsafe_allow_html=True)
                u_lname = st.text_input("Last Name", value=emp.get("last_name", ""), label_visibility="collapsed")
                st.markdown('<span class="field-tag tag-emerald">Job Title</span>', unsafe_allow_html=True)
                u_desig = st.text_input("Designation", value=emp.get("designation", ""), label_visibility="collapsed")
                st.markdown('<span class="field-tag tag-purple">Monthly Base ($)</span>', unsafe_allow_html=True)
                u_salary = st.number_input("Salary", min_value=1.0, value=float(emp.get("base_salary", 0.0)), step=500.0, label_visibility="collapsed")

            st.write("")
            save_btn = st.form_submit_button("💾 Commit Updates (PUT)", type="primary")

            if save_btn:
                payload = {
                    "first_name": u_fname.strip(),
                    "last_name": u_lname.strip(),
                    "email": u_email.strip(),
                    "department": u_dept.strip(),
                    "designation": u_desig.strip(),
                    "base_salary": u_salary,
                    "status": u_status
                }
                up_res = requests.put(f"{API_BASE_URL}/employees/{emp['id']}", json=payload)
                if up_res.status_code == 200:
                    st.success("✅ Profile updated successfully!")
                    st.session_state["loaded_employee"] = up_res.json()
                else:
                    st.error(f"Update failed: {parse_api_error(up_res)}")

        # Decommission Zone
        st.write("")
        with st.expander("🚨 Decommission Staff Profile"):
            st.markdown("""
            <div class="hint-callout" style="border-left-color: #EF4444;">
                <span class="hint-title" style="color: #EF4444;">Warning: Permanent Action</span>
                <p class="hint-desc">If historical payroll records exist, the employee will automatically be set to TERMINATED status to protect accounting integrity.</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Confirm Deletion", type="secondary"):
                del_res = requests.delete(f"{API_BASE_URL}/employees/{emp['id']}")
                if del_res.status_code == 200:
                    st.warning(del_res.json().get("message", "Profile decommissioned."))
                    st.session_state.pop("loaded_employee", None)
                else:
                    st.error(parse_api_error(del_res))

# =========================================================
# 4. AUTOMATED PAYROLL HUB
# =========================================================
elif st.session_state["active_nav"] == "Payroll":
    st.markdown("""
    <div class="portal-hero">
        <h2>💳 Corporate Payroll & Payslip Operations</h2>
        <p>Run financial cycles, calculate net disbursements, and audit historical payouts.</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["⚡ Process Payslip", "📑 Audit Historical Records", "🗑️ Revoke Period Record"])

    # Tab 1: Generate Payslip
    with tab1:
        st.markdown("""
        <div class="hint-callout">
            <span class="hint-title">💰 Payroll Calculation Rules</span>
            <p class="hint-desc">Gross = Base + Allowances. Taxable = Gross - Deductions. Tax = Taxable × Rate. Net = Gross - Deductions - Tax.</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("generate_payslip_form"):
            p1, p2 = st.columns(2)
            with p1:
                st.markdown('<span class="field-tag tag-cyan">Target Employee</span>', unsafe_allow_html=True)
                p_emp_id = st.number_input("Employee ID #", min_value=1, step=1, label_visibility="collapsed")
                st.markdown('<span class="field-tag tag-emerald">Cycle Format (YYYY-MM)</span>', unsafe_allow_html=True)
                default_period = datetime.now().strftime("%Y-%m")
                p_period = st.text_input("Period", value=default_period, label_visibility="collapsed")
                st.markdown('<span class="field-tag tag-purple">Added Allowances (₹)</span>', unsafe_allow_html=True)
                p_allowance = st.number_input("Allowances", min_value=0.0, value=1500.0, step=100.0, label_visibility="collapsed")
            with p2:
                st.markdown('<span class="field-tag tag-amber">Voluntary Deductions (₹)</span>', unsafe_allow_html=True)
                p_deductions = st.number_input("Deductions", min_value=0.0, value=300.0, step=100.0, label_visibility="collapsed")
                st.markdown('<span class="field-tag tag-amber">Tax Withholding Rate (%)</span>', unsafe_allow_html=True)
                p_tax_rate = st.number_input("Tax Rate", min_value=0.0, max_value=100.0, value=10.0, step=0.5, label_visibility="collapsed")

            st.write("")
            pay_submit = st.form_submit_button("⚡ Execute & Finalize Payslip", type="primary")

            if pay_submit:
                payload = {
                    "pay_period": p_period.strip(),
                    "allowances": p_allowance,
                    "deductions": p_deductions,
                    "tax_rate_percent": p_tax_rate
                }
                pay_res = requests.post(f"{API_BASE_URL}/employees/{p_emp_id}/payroll", json=payload)
                if pay_res.status_code == 201:
                    data = pay_res.json()
                    st.success(f"🎉 Payslip issued for employee **#{p_emp_id}** during period **{data.get('pay_period')}**")
                    
                    st.write("")
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Base Salary", f"₹{float(data.get('base_salary', 0)):,.2f}")
                    c2.metric("Gross Allowances", f"+₹{float(data.get('allowances', 0)):,.2f}")
                    c3.metric("Statutory Tax", f"−₹{float(data.get('tax', 0)):,.2f}")
                    c4.metric("Net Disbursed", f"₹{float(data.get('net_salary', 0)):,.2f}")
                else:
                    st.error(f"Payroll Failed: {parse_api_error(pay_res)}")

   # Tab 2: History (All or Specific Period)
    with tab2:
        st.markdown("""
        <div class="hint-callout">
            <span class="hint-title">📑 Historical Audit Trail</span>
            <p class="hint-desc">Enter an Employee ID to view all past records, or <strong>add a Pay Period (YYYY-MM)</strong> to view that specific month's payslip.</p>
        </div>
        """, unsafe_allow_html=True)

        h1, h2, h3 = st.columns([1, 1, 1])
        with h1:
            st.markdown('<span class="field-tag tag-cyan">Target Employee *</span>', unsafe_allow_html=True)
            hist_id = st.number_input("Employee ID", min_value=1, step=1, key="hist_emp_id", label_visibility="collapsed")
        with h2:
            st.markdown('<span class="field-tag tag-amber">Pay Period (Optional: YYYY-MM)</span>', unsafe_allow_html=True)
            hist_period = st.text_input("Period Code", placeholder="e.g. 2026-10 (leave blank for all)", key="hist_period_key", label_visibility="collapsed")
        with h3:
            st.markdown('<span class="field-tag tag-purple">Action</span>', unsafe_allow_html=True)
            hist_btn = st.button("🔍Retrieve Ledger", type="primary", use_container_width=True)

        if hist_btn:
            period_clean = hist_period.strip()
            
            # If period is provided, fetch single month; otherwise fetch all records
            try:
                if period_clean:
                    h_res = requests.get(f"{API_BASE_URL}/employees/{hist_id}/payrolls/{period_clean}")
                else:
                    h_res = requests.get(f"{API_BASE_URL}/employees/{hist_id}/payrolls")

                if h_res.status_code == 200:
                    h_data = h_res.json()
                    
                    # Normalize data into a valid list of records
                    if isinstance(h_data, dict):
                        # Verify the dictionary actually contains a record, not null/empty
                        h_data = [h_data] if h_data and h_data.get("id") else []
                    elif not isinstance(h_data, list):
                        h_data = []

                    if h_data:
                        pay_rows = ""
                        for r in h_data:
                            r_id = r.get("id", "-")
                            period = r.get("pay_period", "-")
                            base = float(r.get("base_salary", 0))
                            allow = float(r.get("allowances", 0))
                            deduct = float(r.get("deductions", 0))
                            tax = float(r.get("tax", 0))
                            net = float(r.get("net_salary", 0))
                            p_state = r.get("status", "PAID")
                            tstamp = str(r.get("processed_at", ""))[:19].replace("T", " ")

                            pay_rows += f"""<tr>
<td style="color:#A855F7; font-weight:600;">#{r_id}</td>
<td class="p-cycle">{period}</td>
<td>₹{base:,.2f}</td>
<td style="color:#38BDF8;">+₹{allow:,.2f}</td>
<td class="p-deduct">−₹{deduct:,.2f}</td>
<td class="p-deduct">−₹{tax:,.2f}</td>
<td class="p-net">₹{net:,.2f}</td>
<td><span class="p-badge">{p_state}</span></td>
<td style="color:#94A3B8; font-size:12px;">{tstamp}</td>
</tr>"""

                        raw_pay_html = f"""
<style>
.pay-tbl-container {{
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(192, 132, 252, 0.3);
    background: #090D16;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.55);
    margin: 15px 0 25px 0;
}}
.pay-tbl {{
    width: 100%;
    border-collapse: collapse;
    font-family: 'Inter', sans-serif;
    font-size: 13.5px;
    color: #E2E8F0;
}}
.pay-tbl thead tr {{
    background: #0F172A;
    border-bottom: 2px solid rgba(192, 132, 252, 0.35);
    text-align: left;
}}
.pay-tbl th {{
    padding: 14px 16px;
    color: #C084FC;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}}
.pay-tbl td {{
    padding: 13px 16px;
    border-bottom: 1px solid #1E293B;
    vertical-align: middle;
}}
.pay-tbl tbody tr:hover {{
    background-color: rgba(30, 41, 59, 0.6);
}}
.p-cycle {{ color: #38BDF8; font-weight: 600; }}
.p-net {{ color: #34D399; font-weight: 700; font-size: 14px; }}
.p-deduct {{ color: #F87171; }}
.p-badge {{
    background: rgba(52, 211, 153, 0.15);
    color: #34D399;
    border: 1px solid rgba(52, 211, 153, 0.3);
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
}}
</style>
<div class="pay-tbl-container">
    <table class="pay-tbl">
        <thead>
            <tr>
                <th>Record ID</th>
                <th>Cycle Period</th>
                <th>Base Salary</th>
                <th>Allowances</th>
                <th>Deductions</th>
                <th>Tax</th>
                <th>Net Payout</th>
                <th>State</th>
                <th>Timestamp</th>
            </tr>
        </thead>
        <tbody>
            {pay_rows}
        </tbody>
    </table>
</div>
"""
                        st.markdown(textwrap.dedent(raw_pay_html), unsafe_allow_html=True)
                    else:
                        st.info(f"ℹ️ No payroll records found for Employee #{hist_id}" + (f" for period '{period_clean}'." if period_clean else "."))
                elif h_res.status_code == 404:
                    st.warning(f"⚠️ No payroll records found for Employee #{hist_id}" + (f" for period '{period_clean}'." if period_clean else "."))
                else:
                    st.error(f"Error ({h_res.status_code}): {parse_api_error(h_res)}")
            except requests.exceptions.RequestException:
                st.error("🚨 Backend server is unreachable. Check that FastAPI is running on port 8000.")

    # Tab 3: Revoke by Period or All
    with tab3:
        st.markdown("""
        <div class="hint-callout" style="border-left-color: #F59E0B;">
            <span class="hint-title" style="color: #F59E0B;">⚠️ Payroll Revocation</span>
            <p class="hint-desc">Enter a Pay Period (YYYY-MM) to delete that specific month's record, or <strong>leave it blank to purge all past payroll history</strong> for this employee.</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("delete_period_form"):
            d1, d2 = st.columns(2)
            with d1:
                st.markdown('<span class="field-tag tag-cyan">Target Employee</span>', unsafe_allow_html=True)
                del_id = st.number_input("Employee ID #", min_value=1, step=1, key="del_emp_key", label_visibility="collapsed")
            with d2:
                st.markdown('<span class="field-tag tag-amber">Pay Period (Optional: YYYY-MM)</span>', unsafe_allow_html=True)
                del_period = st.text_input("Period Code", placeholder="Leave blank to delete ALL records", label_visibility="collapsed")

            st.write("")
            del_submit = st.form_submit_button("🗑️ Execute Payroll Deletion", type="primary")

            if del_submit:
                period_clean = del_period.strip()
                if period_clean:
                    # Specific period deletion
                    del_res = requests.delete(f"{API_BASE_URL}/employees/{del_id}/payrolls/{period_clean}")
                else:
                    # Total payroll purge for this employee
                    del_res = requests.delete(f"{API_BASE_URL}/employees/{del_id}/payrolls")

                if del_res.status_code == 200:
                    st.success(del_res.json().get("message", "Record(s) deleted successfully."))
                else:
                    st.error(parse_api_error(del_res))