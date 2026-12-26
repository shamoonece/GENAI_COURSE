import sys
import re 
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import streamlit as st
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'}


def fetch_page(url):
    if urlparse(url).scheme not in ('http', 'https') or not urlparse(url).hostname:
        raise ValueError('Enter a valid HTTP or HTTPS URL.')
    response = requests.get(url, headers=HEADERS, timeout=20)
    response.raise_for_status()
    if response.status_code != 200:
        raise ValueError(f'Unexpected HTTP status: {response.status_code}')
    response.encoding = "utf-8"  # Decode UTF-8 characters, including Tamil
    return BeautifulSoup(response.content, 'html.parser')


def detect_tags(soup):
    candidates = {}
    for tag in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a', 'div', 'span', 'p']):
        if tag.find_parent(['nav', 'footer', 'aside']):
            continue
        classes = tag.get('class', [])
        markers = [c for c in classes if re.search(r'headline|title|heading', c, re.I)]
        semantic = tag.get('itemprop') == 'headline' or tag.get('role') == 'heading'
        if not (re.fullmatch(r'h[1-6]', tag.name) or markers or semantic):
            continue
        headline = ' '.join(tag.stripped_strings)
        if not headline or len(headline.split()) < 3 or len(headline) > 350:
            continue
        if semantic:
            selector = f'{tag.name}[itemprop="headline"]' if tag.get('itemprop') == 'headline' else f'{tag.name}[role="heading"]'
        elif markers:
            selector = f'{tag.name}[class~="{markers[0]}"]'
        else:
            selector = tag.name
        candidates.setdefault(selector, []).append(headline)
    return {key: list(dict.fromkeys(values)) for key, values in candidates.items()}


def extract_headlines(soup, selectors):
    if not selectors:
        return []
    headlines, seen = [], set()
    for tag in soup.select(', '.join(selectors)):
        if tag.find_parent(['nav', 'footer', 'aside']):
            continue
        headline = ' '.join(tag.get_text(' ', strip=True).split())
        if not headline or len(headline.split()) < 3 or len(headline) > 350:
            continue
        key = headline.casefold()
        if key not in seen:
            seen.add(key)
            headlines.append(headline)
        if len(headlines) == 5:
            break
    return headlines


st.set_page_config(page_title='News Headline Extractor', page_icon='📰')
st.title('📰 News Headline Extractor')
url = st.text_input('News website URL', placeholder='https://www.example.com')
if st.button('Inspect website', type='primary'):
    st.session_state.pop('page_html', None)
    st.session_state['scan_id'] = st.session_state.get('scan_id', 0) + 1
    try:
        with st.spinner('Fetching and inspecting HTML...'):
            soup = fetch_page(url.strip())
            st.session_state['page_html'] = str(soup)
            st.session_state['source_url'] = url.strip()
    except (requests.RequestException, ValueError) as exc:
        st.error(f'Unable to fetch website: {exc}')

if 'page_html' in st.session_state:
    soup = BeautifulSoup(st.session_state['page_html'], 'html.parser')
    candidates = detect_tags(soup)
    st.caption(f"Inspected: {st.session_state['source_url']}")
    st.subheader('Detected headline selectors')
    selected = []
    if not candidates:
        st.warning('No likely headline tags found in the returned HTML.')
    for i, (selector, examples) in enumerate(candidates.items()):
        if st.checkbox(f'{selector} ({len(examples)} unique candidates)', key=f"{st.session_state['scan_id']}_{i}"):
            selected.append(selector)
        with st.expander('Preview matching text'):
            for example in examples[:3]:
                st.write(example)
    st.subheader('Top 5 headlines')
    if selected:
        headlines = extract_headlines(soup, selected)
        for i, headline in enumerate(headlines, 1):
            st.write(f'{i}. {headline}')
        if len(headlines) < 5:
            st.warning(f'Only {len(headlines)} unique headlines found.')
        if st.button('Print headlines to terminal'):
            for i, headline in enumerate(headlines, 1):
                print(f'{i}. {headline}', flush=True)
            st.success('Headlines printed to the terminal.')
    else:
        st.info('Select one or more headline selectors above.')
