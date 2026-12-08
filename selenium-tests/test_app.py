"""Selenium test cases for the Notes App, run in headless Chromium."""

import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

APP_URL = os.environ.get("APP_URL", "http://localhost:5000")


@pytest.fixture
def driver():
    options = Options()
    options.binary_location = os.environ.get("CHROME_BIN", "/usr/bin/chromium")
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage",
                "--disable-gpu", "--window-size=1280,800"):
        options.add_argument(arg)
    service = Service(os.environ.get("CHROMEDRIVER_PATH", "/usr/bin/chromedriver"))
    browser = webdriver.Chrome(service=service, options=options)
    browser.implicitly_wait(5)
    yield browser
    browser.quit()


def test_home_page_loads(driver):
    """Test 1: the home page opens and shows the title, input box and button."""
    driver.get(APP_URL)
    assert "Notes App" in driver.title
    assert driver.find_element(By.ID, "title").text == "Notes App"
    assert driver.find_element(By.ID, "note-input").is_displayed()
    assert driver.find_element(By.ID, "add-btn").is_displayed()


def test_add_note_is_saved_in_database(driver):
    """Test 2: a new note is added through the form and still shows after a reload."""
    note = f"Selenium note {uuid.uuid4().hex[:8]}"
    driver.get(APP_URL)
    driver.find_element(By.ID, "note-input").send_keys(note)
    driver.find_element(By.ID, "add-btn").click()
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element((By.ID, "notes-list"), note)
    )
    driver.get(APP_URL)
    notes = [item.text for item in driver.find_elements(By.CSS_SELECTOR, "#notes-list .note")]
    assert note in notes


def test_health_endpoint_reports_database(driver):
    """Test 3: the health endpoint confirms the app can reach its database."""
    driver.get(APP_URL + "/health")
    assert "connected" in driver.page_source
