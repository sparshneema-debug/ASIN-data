import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup

def scrape_amazon(url):
    headers = {'User-Agent': 'Mozilla/5.0'}
    r = requests.get(url, headers=headers)
    if r.status_code != 200:
        return {}
    soup = BeautifulSoup(r.text, 'html.parser')
    try: title = soup.find(id='productTitle').get_text(strip=True)
    except: title = None
    try: price = soup.select_one('#priceblock_ourprice, #priceblock_dealprice, #priceblock_saleprice').get_text(strip=True)
    except: price = None
    return {"Product Title": title, "Price": price, "URL": url}

st.title("Amazon Scraper (Demo, non-Selenium, for Streamlit Cloud only)")
uploaded_file = st.file_uploader("Upload Excel with ASINs or URLs (column 'ASIN' or 'URL')", type=['xlsx'])

if uploaded_file:
    df_in = pd.read_excel(uploaded_file)
    if 'ASIN' in df_in.columns:
        urls = [f"https://www.amazon.com/dp/{x}" for x in df_in['ASIN']]
    elif 'URL' in df_in.columns:
        urls = df_in['URL'].tolist()
    else:
        st.warning("No ASIN or URL column found!")
        urls = []
    if st.button("Scrape"):
        data = []
        bar = st.progress(0)
        for i, url in enumerate(urls):
            data.append(scrape_amazon(url))
            bar.progress((i+1)/len(urls))
        out_df = pd.DataFrame(data)
        st.dataframe(out_df)
        st.download_button("Download Results", out_df.to_excel(index=False), "scraped_amazon.xlsx")