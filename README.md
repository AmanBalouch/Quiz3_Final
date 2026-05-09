# Abbtak News Scraper API

**Student:** FA23-BAI-012  
**Course:** CSC413 – DevOps for Cloud Computing  
**News Source:** Abbtak News (https://abbtakk.tv/)

---

## Project Structure

```
abbtak-news-scraper/
├── app.py              # Flask API + Selenium scraper + summarizer
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker image definition
└── README.md
```

---

## How It Works

1. Flask REST API listens on **port 7000**
2. On `GET /get?keyword=<word>`, Selenium launches headless Chrome
3. Opens `https://abbtakk.tv/`, clicks the search icon
4. Types the keyword and presses Enter
5. Opens the **first search result** article
6. Extracts article text and generates an **extractive summary**
7. Returns JSON with registration, source, keyword, URL, and summary

---

## Build & Run

### Option 1: Docker (Recommended)

```bash
# Build image
docker build -t fga23-bai-012-abbtak .

# Run container
docker run -p 7000:7000 fga23-bai-012-abbtak
```

### Option 2: Local Python

```bash
pip install -r requirements.txt
python app.py
```

---

## API Usage

**Endpoint:** `GET /get`  
**Port:** `7000`  
**Query Param:** `keyword` (string)

```bash
# Example
curl "http://localhost:7000/get?keyword=pakistan"
```

**Sample Response:**
```json
{
  "registration": "FA23-BAI-012",
  "newssource": "Abbtak News",
  "keyword": "pakistan",
  "url": "https://abbtakk.tv/some-article",
  "summary": "Extracted summary of the first search result..."
}
```

---

## Docker Hub

```bash
# Tag and push
docker tag fga23-bai-012-abbtak <your-dockerhub-username>/fga23-bai-012-abbtak:latest
docker push <your-dockerhub-username>/fga23-bai-012-abbtak:latest

# Pull and run (anyone)
docker pull <your-dockerhub-username>/fga23-bai-012-abbtak:latest
docker run -p 7000:7000 <your-dockerhub-username>/fga23-bai-012-abbtak:latest
```
