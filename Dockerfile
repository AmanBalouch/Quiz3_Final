# FA23-BAI-012 - Abbtak News Scraper
# CSC413 DevOps for Cloud Computing

FROM python:3.11-slim-bookworm

# System dependencies
RUN apt-get update && apt-get install -y \
    wget curl unzip gnupg ca-certificates \
    fonts-liberation libasound2 libatk-bridge2.0-0 libatk1.0-0 \
    libcups2 libdbus-1-3 libnspr4 libnss3 libx11-xcb1 \
    libxcomposite1 libxdamage1 libxrandr2 xdg-utils libgbm1 \
    libxss1 libglib2.0-0 libnss3 libx11-6 \
    --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Install Google Chrome
RUN wget -q -O /tmp/chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb \
    && apt-get update \
    && apt-get install -y /tmp/chrome.deb \
    && rm /tmp/chrome.deb \
    && rm -rf /var/lib/apt/lists/*

# Install ChromeDriver using a simple shell script (no python heredoc)
RUN CHROME_MAJOR=$(google-chrome --version | sed 's/Google Chrome //' | cut -d. -f1) \
    && echo "Chrome major: $CHROME_MAJOR" \
    && wget -q "https://googlechromelabs.github.io/chrome-for-testing/known-good-versions-with-downloads.json" -O /tmp/cft.json \
    && DRIVER_URL=$(python3 -c "import json; d=json.load(open('/tmp/cft.json')); vs=[v for v in d['versions'] if v['version'].startswith('${CHROME_MAJOR}.')]; last=vs[-1] if vs else d['versions'][-1]; cds=last.get('downloads',{}).get('chromedriver',[]); linux=[x for x in cds if x.get('platform')=='linux64']; print(linux[0]['url'] if linux else '')") \
    && echo "Driver URL: $DRIVER_URL" \
    && wget -q "$DRIVER_URL" -O /tmp/chromedriver.zip \
    && unzip -j /tmp/chromedriver.zip "*/chromedriver" -d /usr/bin/ \
    && chmod +x /usr/bin/chromedriver \
    && rm /tmp/chromedriver.zip /tmp/cft.json \
    && chromedriver --version

# App setup
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .

EXPOSE 7000
CMD ["python", "app.py"]
