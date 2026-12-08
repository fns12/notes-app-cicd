FROM python:3.12-slim

# Chromium browser and its matching driver for headless Selenium tests
RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium chromium-driver \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /tests

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY test_app.py .

ENV CHROME_BIN=/usr/bin/chromium \
    CHROMEDRIVER_PATH=/usr/bin/chromedriver \
    HOME=/tmp

RUN mkdir -p /reports && chmod 777 /reports

# Test results are written in JUnit XML format to /reports/report.xml
CMD ["pytest", "-v", "-p", "no:cacheprovider", "--junitxml=/reports/report.xml"]
