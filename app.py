import streamlit as st
import pandas as pd
from datetime import date, datetime
from openai import OpenAI

st.set_page_config(
    page_title="MediTrack | Smart Hospital",
    page_icon="🏥",
    layout="wide",
)

st.markdown("""
<style>
    .main {background-color: #f7f9fc;}
    div[data-testid="stMetric"] {
        background: white; padding: 14px; border-radius: 12px;
        border: 1px solid #e7edf5;
    }
    .block-container {padding-top: 1.5rem;}
</style>
""", unsafe_allow_html=True)

st.title("🏥 MediTrack")
st.caption("Smart Hospital Equipment Management — Demonstration Prototype")

# Demo-only records. Session state is temporary and resets when the app session ends.
DEMO_EQUIPMENT = [
    {
        "Equipment ID": "MT-001",
        "Equipment Name": "ECG Machine",
        "Department": "Cardiology",
        "Location": "Room 02",
        "Manufacturer": "Demo Manufacturer",
        "Status": "Working",
        "Last Maintenance": date(2026, 12, 1),
        "Next Maintenance": date(2027, 3, 1),
    },
    {
        "Equipment ID": "MT-002",
        "Equipment Name": "Ultrasound Machine",
        "Department": "Radiology",
        "Location": "Room 04",
        "Manufacturer": "Demo Manufacturer",
        "Status": "Under Maintenance",
        "Last Maintenance": date(2026, 11, 20),
        "Next Maintenance": date(2027, 2, 20),
    },
    {
        "Equipment ID": "MT-003",
        "Equipment Name": "Patient Monitor",
        "Department": "ICU",
        "Location": "Bed Area 05",
        "Manufacturer": "Demo Manufacturer",
        "Status": "Faulty",
        "Last Maintenance": date(2026, 10, 15),
        "Next Maintenance": date(2027, 1, 15),
    },
]

if "equipment" not in st.session_state:
    st.session_state.equipment = pd.DataFrame(DEMO_EQUIPMENT)
if "maintenance" not in st.session_state:
    st.session_state.maintenance = pd.DataFrame(
        columns=["Date", "Equipment ID", "Work Reported", "Action Taken", "Engineer"]
    )

equipment = st.session_state.equipment

with st.sidebar:
    st.header("MediTrack Menu")
    page = st.radio(
        "Navigate",
        ["Dashboard", "Equipment", "Report a Fault", "Maintenance History", "Grok AI Assistant"],
    )
    st.divider()
    st.caption("Prototype only • Sample data • Not for clinical decisions")

if page == "Dashboard":
    st.subheader("Hospital Equipment Dashboard")
    total = len(equipment)
    working = int((equipment["Status"] == "Working").sum()) if total else 0
    faulty = int((equipment["Status"] == "Faulty").sum()) if total else 0
    maintenance = int((equipment["Status"] == "Under Maintenance").sum()) if total else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Equipment", total)
    c2.metric("Working", working)
    c3.metric("Faulty", faulty)
    c4.metric("Under Maintenance", maintenance)

    st.markdown("### Equipment overview")
    if total:
        st.dataframe(equipment, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Download equipment report (CSV)",
            equipment.to_csv(index=False).encode("utf-8"),
            file_name="meditrack_equipment_report.csv",
            mime="text/csv",
        )
    else:
        st.info("No equipment records yet. Add equipment from the Equipment page.")

elif page == "Equipment":
    st.subheader("Medical Equipment Registry")
    st.write("Add and review hospital equipment. Use demonstration data only.")

    with st.form("add_equipment_form", clear_on_submit=True):
        a, b = st.columns(2)
        equipment_id = a.text_input("Equipment ID", placeholder="MT-004")
        equipment_name = b.text_input("Equipment name", placeholder="ECG Machine")
        department = a.selectbox(
            "Department",
            ["Cardiology", "Radiology", "ICU", "Emergency", "Laboratory", "Other"],
        )
        location = b.text_input("Room / Location", placeholder="Room 03")
        manufacturer = a.text_input("Manufacturer")
        status = b.selectbox("Status", ["Working", "Faulty", "Under Maintenance"])
        last_date = a.date_input("Last maintenance date", value=date.today())
        next_date = b.date_input("Next maintenance date", value=date.today())
        submitted = st.form_submit_button("➕ Add equipment", use_container_width=True)

        if submitted:
            if not equipment_id.strip() or not equipment_name.strip():
                st.error("Please enter both Equipment ID and Equipment name.")
            elif equipment_id.strip() in equipment["Equipment ID"].astype(str).values:
                st.error("This Equipment ID already exists. Please use a unique ID.")
            else:
                new_record = {
                    "Equipment ID": equipment_id.strip(),
                    "Equipment Name": equipment_name.strip(),
                    "Department": department,
                    "Location": location.strip(),
                    "Manufacturer": manufacturer.strip(),
                    "Status": status,
                    "Last Maintenance": last_date,
                    "Next Maintenance": next_date,
                }
                st.session_state.equipment = pd.concat(
                    [st.session_state.equipment, pd.DataFrame([new_record])],
                    ignore_index=True,
                )
                st.success("Equipment record added.")
                st.rerun()

    st.markdown("### Existing equipment")
    st.dataframe(st.session_state.equipment, use_container_width=True, hide_index=True)

    if not st.session_state.equipment.empty:
        st.markdown("### Update equipment status")
        ids = st.session_state.equipment["Equipment ID"].tolist()
        selected_id = st.selectbox("Select equipment ID", ids)
        new_status = st.selectbox(
            "New status", ["Working", "Faulty", "Under Maintenance"], key="status_update"
        )
        if st.button("Save status", use_container_width=True):
            idx = st.session_state.equipment.index[
                st.session_state.equipment["Equipment ID"] == selected_id
            ][0]
            st.session_state.equipment.loc[idx, "Status"] = new_status
            st.success("Equipment status updated.")
            st.rerun()

elif page == "Report a Fault":
    st.subheader("Report an Equipment Fault")
    if st.session_state.equipment.empty:
        st.info("Add equipment first.")
    else:
        ids = st.session_state.equipment["Equipment ID"].tolist()
        with st.form("fault_form", clear_on_submit=True):
            selected_id = st.selectbox("Equipment ID", ids)
            report = st.text_area(
                "Describe the reported issue",
                placeholder="Example: Device does not power on. This is a demo report.",
            )
            reporter = st.text_input("Reported by (staff name or role)")
            submit_fault = st.form_submit_button("Submit fault report")
            if submit_fault:
                if not report.strip():
                    st.error("Please describe the issue.")
                else:
                    idx = st.session_state.equipment.index[
                        st.session_state.equipment["Equipment ID"] == selected_id
                    ][0]
                    st.session_state.equipment.loc[idx, "Status"] = "Faulty"
                    new_log = {
                        "Date": date.today(),
                        "Equipment ID": selected_id,
                        "Work Reported": report.strip(),
                        "Action Taken": "Awaiting biomedical engineering review",
                        "Engineer": reporter.strip() or "Not assigned",
                    }
                    st.session_state.maintenance = pd.concat(
                        [st.session_state.maintenance, pd.DataFrame([new_log])],
                        ignore_index=True,
                    )
                    st.success("Demo fault report saved and equipment marked Faulty.")
                    st.rerun()

elif page == "Maintenance History":
    st.subheader("Maintenance History")
    history = st.session_state.maintenance
    if history.empty:
        st.info("No maintenance reports have been recorded in this session.")
    else:
        st.dataframe(history, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Download maintenance history (CSV)",
            history.to_csv(index=False).encode("utf-8"),
            file_name="meditrack_maintenance_history.csv",
            mime="text/csv",
        )

    st.markdown("### Add a maintenance record")
    if not st.session_state.equipment.empty:
        with st.form("maintenance_form", clear_on_submit=True):
            selected_id = st.selectbox(
                "Equipment ID",
                st.session_state.equipment["Equipment ID"].tolist(),
                key="maintenance_equipment",
            )
            work = st.text_area("Work performed / inspection notes")
            action = st.text_area("Action taken")
            engineer = st.text_input("Biomedical engineer name or role")
            save_log = st.form_submit_button("Save maintenance record")
            if save_log:
                if not work.strip():
                    st.error("Please enter the work performed.")
                else:
                    record = {
                        "Date": date.today(),
                        "Equipment ID": selected_id,
                        "Work Reported": work.strip(),
                        "Action Taken": action.strip(),
                        "Engineer": engineer.strip() or "Not assigned",
                    }
                    st.session_state.maintenance = pd.concat(
                        [st.session_state.maintenance, pd.DataFrame([record])],
                        ignore_index=True,
                    )
                    st.success("Maintenance record saved.")
                    st.rerun()

elif page == "Grok AI Assistant":
    st.subheader("🤖 Grok AI — Maintenance Information Assistant")
    st.warning(
        "Use only fictional equipment examples. Do not enter patient information, "
        "patient identifiers, confidential hospital records, or safety-critical instructions."
    )
    question = st.text_area(
        "Ask about equipment inventory or maintenance record organization",
        placeholder="Example: Summarize the demo equipment status and suggest which records need review.",
    )

    try:
        xai_key = st.secrets.get("XAI_API_KEY", "")
    except Exception:
        xai_key = ""

    if not xai_key:
        st.info(
            "Grok API is not connected yet. After deployment, add XAI_API_KEY "
            "in Streamlit app Settings → Secrets."
        )
    elif st.button("Ask Grok", type="primary", disabled=not question.strip()):
        try:
            client = OpenAI(api_key=xai_key, base_url="https://api.x.ai/v1")
            inventory_text = st.session_state.equipment.to_string(index=False)
            response = client.chat.completions.create(
                model="grok-4.7",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an assistant for a student biomedical engineering "
                            "equipment-management demo. You may summarize inventory and "
                            "explain administrative maintenance-record organization. "
                            "Do not diagnose patients, give clinical advice, tell users "
                            "to repair medical devices, bypass safety systems, or decide "
                            "whether a device is safe for patient use. Recommend that "
                            "qualified biomedical staff follow the manufacturer's manual "
                            "and hospital procedures for technical work."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Demo equipment inventory:\n{inventory_text}\n\n"
                            f"Question: {question}"
                        ),
                    },
                ],
            )
            st.markdown("### Grok response")
            st.write(response.choices[0].message.content)
        except Exception as exc:
            st.error(f"Grok API request failed: {exc}")

st.divider()
st.caption(
    "MediTrack is an educational prototype. It is not a certified medical device, "
    "does not monitor patients, and must not be used to make clinical or equipment-safety decisions."
)
