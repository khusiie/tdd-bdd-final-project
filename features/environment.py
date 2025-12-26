"""
Environment for Behave Testing
"""
import os
import logging
from selenium import webdriver
from os import getenv
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

WAIT_SECONDS = int(getenv('WAIT_SECONDS', '30'))
BASE_URL = getenv('BASE_URL', 'http://localhost:8080')
DRIVER = getenv('DRIVER', 'firefox').lower()

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def before_all(context):
    """
    Executed once before all tests
    Setup that applies to all scenarios
    """
    context.base_url = BASE_URL
    context.wait_seconds = WAIT_SECONDS
    logger.info(f"Base URL: {context.base_url}")
    logger.info(f"Wait seconds: {context.wait_seconds}")


def before_scenario(context, scenario):
    """
    Executed before each scenario
    Sets up the browser/driver
    """
    print(f"Starting scenario: {scenario.name}")
    
    if DRIVER == 'chrome':
        # Setup Chrome options for headless mode
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run in headless mode
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Create Chrome driver
        context.driver = webdriver.Chrome(options=chrome_options)
        context.driver.implicitly_wait(context.wait_seconds)
        
    elif DRIVER == 'firefox':
        # Setup Firefox options for headless mode
        firefox_options = webdriver.FirefoxOptions()
        firefox_options.add_argument("--headless")
        
        # Create Firefox driver
        context.driver = webdriver.Firefox(options=firefox_options)
        context.driver.implicitly_wait(context.wait_seconds)
        
    else:
        raise ValueError(f"Unsupported driver: {DRIVER}")
    
    # Set page load timeout
    context.driver.set_page_load_timeout(context.wait_seconds)
    
    # Initialize clipboard for copy/paste operations
    context.clipboard = None


def after_scenario(context, scenario):
    """
    Executed after each scenario
    Cleans up the browser/driver
    """
    logger.info(f"Finished scenario: {scenario.name} - Status: {scenario.status}")
    
    if hasattr(context, 'driver'):
        # Take screenshot if scenario failed
        if scenario.status == 'failed':
            screenshot_name = f"{scenario.name.replace(' ', '_')}_failure.png"
            context.driver.save_screenshot(screenshot_name)
            logger.info(f"Screenshot saved: {screenshot_name}")
        
        # Close the browser
        context.driver.quit()


def after_all(context):
    """
    Executed once after all tests
    Final cleanup
    """
    logger.info("All scenarios completed")