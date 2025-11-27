import streamlit as st
import pandas as pd
import os
import urllib.parse

st.set_page_config(page_title="Lead Tracker", layout="centered")

DATA_FILE = "cleaned_leads.csv"
STATUS_FILE = "lead_status.csv"

@st.cache_data
def load_leads():
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        for col in ["Name", "Phone", "Location"]:
            if col not in df.columns:
                df[col] = ""
    else:
        df = pd.DataFrame(columns=["Name", "Phone", "Location"])
    return df

def load_status():
    if os.path.exists(STATUS_FILE):
        return pd.read_csv(STATUS_FILE)
    else:
        return pd.DataFrame(columns=["Phone", "Status"])

def save_status(df_status):
    df_status.to_csv(STATUS_FILE, index=False)

st.title("📞 Lead Manager with WhatsApp Integration")

# Load data
leads_df = load_leads()
status_df = load_status()

# Merge leads and status
df = pd.merge(leads_df, status_df, on="Phone", how="left")
df["Status"].fillna("Pending", inplace=True)

# ---- 🔍 Filters ----
col_search, col_filter = st.columns([3, 1])
with col_search:
    query = st.text_input("🔍 Search by name, phone, or location:")

with col_filter:
    status_filter = st.selectbox("🗂️ Filter by status", ["All", "Pending", "Done", "Not Interested"])

# Apply search filter
if query:
    query = query.lower()
    df = df[df.apply(lambda row: query in str(row["Name"]).lower() or 
                                 query in str(row["Phone"]).lower() or 
                                 query in str(row["Location"]).lower(), axis=1)]

# Apply status filter
if status_filter != "All":
    df = df[df["Status"] == status_filter]

st.write(f"📄 Showing {len(df)} leads")

# ---- 📝 Editable list ----
updated_status = []
for idx, row in df.iterrows():
    st.markdown("---")
    col1, col2, col3, col4, col5 = st.columns([3, 3, 3, 3, 4])
    unique_key = f"{idx}_{row['Phone']}"

    with col1:
        st.write(f"📌 **{row['Name']}**")
    with col2:
        st.write(f"📞 {row['Phone']}")
    with col3:
        maps_link = f"https://www.google.com/maps/search/{row['Location'].replace(' ', '+')}"
        st.markdown(f"📍 [Map]({maps_link})", unsafe_allow_html=True)

    with col4:
        new_status = st.selectbox(
            "Status",
            ["Pending", "Done", "Not Interested"],
            index=["Pending", "Done", "Not Interested"].index(row["Status"]),
            key=f"status_{unique_key}"
        )
        updated_status.append((row["Phone"], new_status))

    with col5:
        default_message = f"Hi {row['Name']} team, we’d love to offer our services. Let’s connect!"
        custom_msg = st.text_input(f"✉️ Message for {row['Phone']}", value=default_message, key=f"msg_{unique_key}")
        if st.button("📤 Send on WhatsApp", key=f"btn_{unique_key}"):
            encoded_msg = urllib.parse.quote(custom_msg)
            phone_clean = ''.join(filter(str.isdigit, str(row['Phone'])))
            wa_url = f"https://wa.me/{phone_clean}?text={encoded_msg}"
            st.markdown(f"[🟢 Click here to open WhatsApp]({wa_url})", unsafe_allow_html=True)

# ---- 💾 Save Button ----
if st.button("💾 Save Status"):
    updated_df = pd.DataFrame(updated_status, columns=["Phone", "Status"])
    save_status(updated_df)
    st.success("✅ Status updated!")