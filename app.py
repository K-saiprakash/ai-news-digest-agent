import os
import streamlit as st
from newsapi import NewsApiClient
from transformers import pipeline
import pandas as pd
from newspaper import Article
import re

# ---------- Setup ----------
newsapi = NewsApiClient(api_key=os.environ['NEWSAPI_KEY'])
summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")

# ---------- Helper ----------
def clean_text(t):
    return re.sub(r'\s+', ' ', t).strip() if t else ""

def extract_text(url):
    try:
        art = Article(url); art.download(); art.parse()
        return clean_text(art.text)
    except:
        return ""

def summarize_text(text):
    if len(text.split()) < 40:
        return text
    try:
        s = summarizer(text, max_length=120, min_length=40, do_sample=False)
        return clean_text(s[0]['summary_text'])
    except:
        return text[:200]

# ---------- Streamlit UI ----------
st.title("📰 AI News Digest Agent")
st.write("Automatically fetches and summarizes today's headlines.")

category = st.selectbox("Select Category", ["technology","business","science","sports","health","entertainment"])

if st.button("Generate Digest"):
    st.write("Fetching latest news…")
    res = newsapi.get_top_headlines(country="us", category=category, page_size=5)
    articles = res.get("articles", [])
    data = []
    for art in articles:
        title, url, desc = art["title"], art["url"], art.get("description","")
        text = extract_text(url) or desc
        summary = summarize_text(text)
        data.append({"title": title, "summary": summary, "url": url})
    df = pd.DataFrame(data)
    for i, row in df.iterrows():
        st.subheader(row["title"])
        st.write(row["summary"])
        st.markdown(f"[🔗 Read Full Article]({row['url']})")
    st.success("Digest Ready ✅")
