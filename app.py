import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

st.title("CORD-19 Data Explorer")
st.write("A simple interactive dashboard for exploring COVID-19 research papers.")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("metadata.csv")
    df = df.dropna(subset=["title", "abstract"])
    df.columns = df.columns.str.strip()

    #Ensure publish_time exists
    if "Publish_time" not in df.columns:
        st.error(f"'publish_time' column not found in metadata.csv Available columns: {df.columns.tolist()}")
        st.write(df.columns.tolist())
        return pd.DataFrame()

    # Convert publish_time to datetime
    df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce", infer_datetime_format=True)

    # Show how many invalid dates were dropped
    invalid_dates = df["publish_time"].isna().sum()
    if invalid_dates > 0:
        st.warning(f" {invalid_dates} rows had invalid publish_time and were dropped.")

    # Drop rows were publish_time could not be parsed
    df = df.dropna(subset=["publish_time"])

    # Extract year
    df["year"] = df["publish_time"].dt.year

    # Handle missing journal names
    df["journal"] = df["journal"].fillna("Unknown")

    return df

df = load_data()

if not df.empty:
    # Year filter
    min_year, max_year = int(df["year"].min()), int(df["year"].max())
    years = st.slider("Select year range:", min_year, max_year, (2020, 2021))
    filtered_df = df[(df["year"] >= years[0]) & (df["year"] <= years[1])]

    # Publications by year
    st.subheader("Publications by Year")
    papers_per_year = filtered_df["year"].value_counts().sort_index()
    st.bar_chart(papers_per_year)

    # Top journals
    st.subheader("Top Journals")
    top_journals = filtered_df["journal"].value_counts().head(10)
    st.write(top_journals)

# Word Cloud of Titles
st.subheader("Word Cloud of Titles")
if not filtered_df["title"].dropna().empty:
    
    text = " ".join(filtered_df["title"].dropna())
    wordcloud = WordCloud(width=800, height=400, background_color="white").generate(text)
    st.image(wordcloud.to_array())
else:
    st.write("No titles available for the selected range.")
                                                