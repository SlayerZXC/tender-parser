import time
import logging
import re
import random
from selenium import webdriver
from selenium.webdriver.chrome.options import Options  # Для Chrome
from selenium.webdriver.edge.options import Options as EdgeOptions  # Для Edge
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from bs4 import BeautifulSoup
from selenium.common.exceptions import TimeoutException, WebDriverException
import undetected_chromedriver as uc

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def fetch_tender_details(link, driver):
    try:
        driver.get(link)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "body"))
        )
        # Имитация прокрутки
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(random.uniform(0.5, 1.5))
        soup = BeautifulSoup(driver.page_source, "html.parser")
        details_tag = soup.select_one(".b2b-lot-info__description, .tender-details, .lot-description")
        return details_tag.text.strip() if details_tag else "N/A"
    except Exception as e:
        logging.error(f"Error fetching details for {link}: {e}")
        return "N/A"

def handle_captcha(driver):
    try:
        # Проверка наличия CAPTCHA
        captcha = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".px-captcha, .g-recaptcha, .h-captcha"))
        )
        logging.info("CAPTCHA detected, attempting to bypass...")
        if "px-captcha" in captcha.get_attribute("class"):
            ActionChains(driver).click_and_hold(captcha).pause(random.uniform(2, 4)).release().perform()
            time.sleep(random.uniform(1, 2))
        logging.info("CAPTCHA bypass attempted. Check if successful.")
    except TimeoutException:
        logging.info("No CAPTCHA detected.")
    except Exception as e:
        logging.error(f"Error handling CAPTCHA: {e}")

def fetch_tenders(max_items=100):
    # Настройка для Chrome с undetected-chromedriver
    options = Options()
    options.headless = False  # Для отладки
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36")
    options.add_argument("--disable-blink-features=AutomationControlled")

    # Альтернатива для Edge (раскомментируйте, если используете Edge)
    # options = EdgeOptions()
    # options.use_chromium = True  # Для поддержки Chromium-опций
    # options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/128.0.0.0 Safari/537.36")
    # options.add_argument("--disable-blink-features=AutomationControlled")

    driver = uc.Chrome(options=options)  # Для Chrome
    # driver = webdriver.Edge(options=options)  # Для Edge (раскомментируйте, если нужно)

    # Отключение признаков автоматизации
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": """
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        """
    })

    tenders = []
    page = 1
    last_category = "N/A"

    try:
        while len(tenders) < max_items:
            url = f"https://www.b2b-center.ru/market/?page={page}"
            logging.info(f"Opening {url}")
            for attempt in range(3):
                try:
                    driver.get(url)
                    WebDriverWait(driver, 30).until(
                        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "table tr"))
                    )
                    # Имитация человеческого поведения
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
                    ActionChains(driver).move_by_offset(random.randint(50, 200), random.randint(50, 200)).perform()
                    time.sleep(random.uniform(0.5, 1.5))
                    handle_captcha(driver)
                    break
                except (TimeoutException, WebDriverException) as e:
                    logging.error(f"Attempt {attempt + 1} failed for page {page}: {e}")
                    if attempt == 2:
                        logging.error(f"Failed to load page {page} after 3 attempts. Page source saved to page.html")
                        with open("page.html", "w", encoding="utf-8") as f:
                            f.write(driver.page_source)
                        return tenders
                    time.sleep(5)

            soup = BeautifulSoup(driver.page_source, "html.parser")
            rows = soup.select("table tr")[1:]
            if not rows:
                logging.warning("No cards found, stopping.")
                break

            for row in rows:
                if len(tenders) >= max_items:
                    break

                category_tag = row.select_one("td strong")
                if category_tag and not row.select_one("td a"):
                    last_category = category_tag.text.strip()
                    continue

                title_tag = row.select_one("td:nth-child(1) a")
                title = title_tag.text.strip() if title_tag else "N/A"
                number_match = re.match(r"^(.*?№\s*\d+)", title)
                number = number_match.group(0).strip() if number_match else "N/A"
                goods = title.replace(number, "").strip() if number_match else title
                link = "https://www.b2b-center.ru" + title_tag["href"] if title_tag and title_tag.get("href") else "N/A"
                buyer_tag = row.select_one("td:nth-child(2)")
                buyer = buyer_tag.text.strip() if buyer_tag else "N/A"
                pub_date_tag = row.select_one("td:nth-child(3)")
                pub_date = pub_date_tag.text.strip() if pub_date_tag else "N/A"
                end_date_tag = row.select_one("td:nth-child(4)")
                end_date = end_date_tag.text.strip() if end_date_tag else "N/A"
                details = fetch_tender_details(link, driver) if link != "N/A" else "N/A"

                tenders.append({
                    "number": number,
                    "goods": goods,
                    "link": link,
                    "buyer": buyer,
                    "category": last_category,
                    "publish_date": pub_date,
                    "end_date": end_date,
                    "details": details
                })
                logging.info(f"Fetched: {title[:50]}")

            page += 1
            time.sleep(random.uniform(2, 5))

        logging.info(f"Total tenders fetched: {len(tenders)}")
        return tenders

    finally:
        try:
            driver.quit()
        except Exception as e:
            logging.error(f"Error closing driver: {e}")