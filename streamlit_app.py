# src/streamlit_app.py
import streamlit as st
import pandas as pd
import io
import os
from datetime import datetime

# import your cleaner (adjust path if your cleaning.py is elsewhere)
from cleaning import AICleaner

# ---------- Helpers ----------
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
DATA_DIR = os.path.normpath(DATA_DIR)

def list_csv_files(folder):
    if not os.path.exists(folder):
        return []
    return [f for f in os.listdir(folder) if f.lower().endswith(".csv")]

def read_csv_from_bytes(uploaded_file):
    # read bytes into pandas
    return pd.read_csv(io.BytesIO(uploaded_file.read()))

def df_to_bytes(df):
    buffer = io.BytesIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return buffer.getvalue()

# ---------- Streamlit UI ----------
st.set_page_config(page_title="AI Data Cleaning UI", layout="wide")
st.title("AI Data Cleaning — Upload & Clean")

st.markdown(
    """
    **Options:** Upload a CSV from your computer, or choose one from the project `data/` folder.
    After previewing, click **Run Cleaner** to produce a cleaned CSV and download or save it.
    """
)

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1) Upload CSV (from your computer)")
    uploaded = st.file_uploader("Choose a CSV file", type=["csv"], accept_multiple_files=False)

with col2:
    st.subheader("OR 2) Choose project CSV")
    csv_files = list_csv_files(DATA_DIR)
    chosen = st.selectbox("Choose existing CSV file", ["-- none --"] + csv_files)

# determine which dataframe to use
df = None
source_label = None
if uploaded is not None:
    try:
        df = read_csv_from_bytes(uploaded)
        source_label = f"Uploaded: {uploaded.name}"
    except Exception as e:
        st.error(f"Failed to read uploaded CSV: {e}")
elif chosen and chosen != "-- none --":
    path = os.path.join(DATA_DIR, chosen)
    try:
        df = pd.read_csv(path)
        source_label = f"Project file: {chosen}"
    except Exception as e:
        st.error(f"Failed to read project CSV {chosen}: {e}")

if df is None:
    st.info("No CSV selected yet. Upload a file or choose one from project data.")
    st.stop()

# preview raw data
st.subheader("Preview — Raw Data")
st.write(f"Source: {source_label}")
st.dataframe(df.head(100))

# run cleaning
st.markdown("---")
st.subheader("Run Cleaner")
run = st.button("Run AI Cleaner")

if run:
    try:
        cleaner = AICleaner(df)
        cleaned_df, cleaning_report = cleaner.clean()
    except Exception as e:
        st.error(f"Cleaner failed: {e}")
        st.stop()

    st.success("Cleaning finished ✅")

    # show report
    st.subheader("Cleaning Report")
    for item in cleaning_report:
        st.write("- " + item)

    # preview cleaned
    st.subheader("Preview — Cleaned Data")
    st.dataframe(cleaned_df.head(100))

    # download button
    csv_bytes = df_to_bytes(cleaned_df)
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    default_name = f"cleaned_data_{now}.csv"
    st.download_button("Download cleaned CSV", data=csv_bytes, file_name=default_name, mime="text/csv")

    # save to project data folder
    if st.button("Save cleaned CSV to project (data/cleaned_data.csv)"):
        os.makedirs(DATA_DIR, exist_ok=True)
        out_path = os.path.join(DATA_DIR, "cleaned_data.csv")
        try:
            cleaned_df.to_csv(out_path, index=False)
            st.success(f"Saved cleaned CSV to `{out_path}`")
        except Exception as e:
            st.error(f"Failed to save file: {e}")

            
    

