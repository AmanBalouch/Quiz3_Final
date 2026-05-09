from flask import Flask, jsonify, request
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re

app = Flask(__name__)

REGISTRATION = "FA23-BAI-012"
NEWS_SOURCE  = "Abbtak News"
BASE_URL     = "https://abbtakk.tv/"


def get_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(service=service, options=options)
    return driver


def summarize_text(text, num_sentences=4):
    text = re.sub(r'\s+', ' ', text).strip()
    sentences = re.split(r'(?<=[.!?])\s+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 30]
    if not sentences:
        return text[:600] if len(text) > 600 else text
    words = re.findall(r'\w+', text.lower())
    freq = {}
    for w in words:
        if len(w) > 3:
            freq[w] = freq.get(w, 0) + 1
    scored = []
    for i, sent in enumerate(sentences):
        score = sum(freq.get(w, 0) for w in re.findall(r'\w+', sent.lower()))
        if i < 3:
            score *= 1.5
        scored.append((score, i, sent))
    scored.sort(reverse=True)
    top = sorted(scored[:num_sentences], key=lambda x: x[1])
    return ' '.join(s[2] for s in top)


def is_article_url(href):
    """Valid abbtakk article URL check"""
    if not href:
        return False
    if not href.startswith("https://abbtakk.tv/"):
        return False
    if href.rstrip("/") == BASE_URL.rstrip("/"):
        return False
    skip = ['/tag/', '/category/', '/author/', '/page/', '/wp-content/',
            '/wp-admin/', '/feed/', 'contact-us', 'live-tv', 'about',
            '?s=', '#']
    return not any(s in href for s in skip)


def scrape_article(keyword):
    driver = get_driver()
    article_url = BASE_URL
    summary = ""

    try:
        # ── Step 1: Navigate directly to WordPress search URL ─────
        # abbtakk.tv redirects ?s= to /search/ — both work
        search_url = f"{BASE_URL}?s={keyword.replace(' ', '+')}"
        driver.get(search_url)

        # Wait until h2 tags appear (search results)
        wait = WebDriverWait(driver, 15)
        try:
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h2 a")))
        except:
            time.sleep(4)

        # ── Step 2: Get ALL h2 links — these are search result titles ─
        # On abbtakk search page, results are inside <h2> tags
        # Header trending news is in <h3> tags — so h2 is safe
        found_url = None
        h2_links = driver.find_elements(By.CSS_SELECTOR, "h2 a")
        for link in h2_links:
            try:
                href = link.get_attribute("href") or ""
                if is_article_url(href):
                    found_url = href
                    break
            except:
                continue

        # ── Fallback: any valid article link on page ──────────────
        if not found_url:
            all_links = driver.find_elements(By.CSS_SELECTOR, "a[href]")
            for link in all_links:
                try:
                    href = link.get_attribute("href") or ""
                    if is_article_url(href):
                        found_url = href
                        break
                except:
                    continue

        if not found_url:
            summary = f"No article found for keyword: {keyword}"
            return article_url, summary

        article_url = found_url

        # ── Step 3: Open the article ──────────────────────────────
        driver.get(article_url)
        time.sleep(2)

        # ── Step 4: Extract article body paragraphs ───────────────
        text_parts = []
        for selector in [
            ".entry-content p",
            ".post-content p",
            ".article-content p",
            ".td-post-content p",
            ".single-post-content p",
            "article .content p",
            ".story-content p",
            "article p",
        ]:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                for el in elements:
                    t = el.text.strip()
                    if t and len(t) > 40:
                        text_parts.append(t)
                if text_parts:
                    break

        # Final fallback
        if not text_parts:
            for p in driver.find_elements(By.TAG_NAME, "p"):
                t = p.text.strip()
                if len(t) > 50:
                    text_parts.append(t)

        full_text = " ".join(text_parts)
        summary = summarize_text(full_text) if full_text else f"No content for: {keyword}"

    except Exception as e:
        summary = f"Error: {str(e)[:300]}"
    finally:
        driver.quit()

    return article_url, summary


@app.route("/get", methods=["GET"])
def get_news():
    keyword = request.args.get("keyword", "").strip()
    if not keyword:
        return jsonify({"error": "keyword parameter is required"}), 400
    article_url, summary = scrape_article(keyword)
    return jsonify({
        "registration": REGISTRATION,
        "newssource":   NEWS_SOURCE,
        "keyword":      keyword,
        "url":          article_url,
        "summary":      summary,
    })


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message":      "Abbtak News Scraper API",
        "registration": REGISTRATION,
        "usage":        "GET /get?keyword=<your_keyword>",
        "port":         7000,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7000, debug=False)
