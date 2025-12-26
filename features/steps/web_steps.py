######################################################################
# Copyright 2016, 2021 John J. Rofrano. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
######################################################################

# pylint: disable=function-redefined, missing-function-docstring
# flake8: noqa
"""
Web Steps

Steps file for web interactions with Selenium

For information on Waiting until elements are present in the HTML see:
    https://selenium-python.readthedocs.io/waits.html
"""

import logging
from behave import when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Element IDs from the UI
ID_PREFIX = 'product_'

# Logging
logger = logging.getLogger(__name__)


@when('I visit the "Home Page"')
def step_impl(context):
    """Visit the home page"""
    context.driver.get(context.base_url)
    # Wait for page to load
    WebDriverWait(context.driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )


@when('I set the "{element_name}" to "{text_string}"')
def step_impl(context, element_name, text_string):
    """Set an input field to a value"""
    element_id = ID_PREFIX + element_name.lower().replace(' ', '_')
    element = context.driver.find_element(By.ID, element_id)
    element.clear()
    element.send_keys(text_string)


@when('I select "{text}" in the "{element_name}" dropdown')
def step_impl(context, text, element_name):
    """Select a value from a dropdown"""
    element_id = ID_PREFIX + element_name.lower().replace(' ', '_')
    element = Select(context.driver.find_element(By.ID, element_id))
    element.select_by_visible_text(text)


@when('I press the "{button}" button')
def step_impl(context, button):
    """Press a button on the page"""
    button_id = button.lower() + '-btn'
    element = context.driver.find_element(By.ID, button_id)
    element.click()
    # Wait a moment for the action to complete
    import time
    time.sleep(0.5)


@when('I copy the "{element_name}" field')
def step_impl(context, element_name):
    """Copy the value from a field to clipboard (context)"""
    element_id = ID_PREFIX + element_name.lower().replace(' ', '_')
    element = context.driver.find_element(By.ID, element_id)
    context.clipboard = element.get_attribute('value')
    logger.info(f"Copied to clipboard: {context.clipboard}")


@when('I paste the "{element_name}" field')
def step_impl(context, element_name):
    """Paste the value from clipboard (context) to a field"""
    element_id = ID_PREFIX + element_name.lower().replace(' ', '_')
    element = context.driver.find_element(By.ID, element_id)
    element.clear()
    element.send_keys(context.clipboard)
    logger.info(f"Pasted from clipboard: {context.clipboard}")


@when('I change "{element_name}" to "{text_string}"')
def step_impl(context, element_name, text_string):
    """Change a field value (alias for set)"""
    element_id = ID_PREFIX + element_name.lower().replace(' ', '_')
    element = context.driver.find_element(By.ID, element_id)
    element.clear()
    element.send_keys(text_string)


@then('I should see "{text_string}" in the title')
def step_impl(context, text_string):
    """Check if text appears in the page title"""
    assert text_string in context.driver.title, \
        f"Expected '{text_string}' in title but got '{context.driver.title}'"


@then('I should not see "{text_string}"')
def step_impl(context, text_string):
    """Check that text does not appear on the page"""
    page_source = context.driver.page_source
    assert text_string not in page_source, \
        f"Did not expect to see '{text_string}' on page"


@then('I should see "{text_string}" in the "{element_name}" field')
def step_impl(context, text_string, element_name):
    """Check if a field contains specific text"""
    element_id = ID_PREFIX + element_name.lower().replace(' ', '_')
    element = context.driver.find_element(By.ID, element_id)
    actual_value = element.get_attribute('value')
    assert text_string == actual_value, \
        f"Expected '{text_string}' in {element_name} but got '{actual_value}'"


@then('I should see "{text_string}" in the "{element_name}" dropdown')
def step_impl(context, text_string, element_name):
    """Check if a dropdown has a specific value selected"""
    element_id = ID_PREFIX + element_name.lower().replace(' ', '_')
    element = Select(context.driver.find_element(By.ID, element_id))
    selected_text = element.first_selected_option.text
    assert text_string == selected_text, \
        f"Expected '{text_string}' in {element_name} dropdown but got '{selected_text}'"


@then('the "{element_name}" field should be empty')
def step_impl(context, element_name):
    """Check if a field is empty"""
    element_id = ID_PREFIX + element_name.lower().replace(' ', '_')
    element = context.driver.find_element(By.ID, element_id)
    actual_value = element.get_attribute('value')
    assert actual_value == '', \
        f"Expected {element_name} field to be empty but got '{actual_value}'"


@then('I should see the message "{message}"')
def step_impl(context, message):
    """Check if a flash message appears"""
    # Flash messages typically appear in an element with id "flash_message"
    # Wait for the message to appear
    WebDriverWait(context.driver, 10).until(
        EC.presence_of_element_located((By.ID, "flash_message"))
    )
    element = context.driver.find_element(By.ID, "flash_message")
    assert message in element.text, \
        f"Expected message '{message}' but got '{element.text}'"


@then('I should see "{name}" in the results')
def step_impl(context, name):
    """Check if a product name appears in the results table"""
    # Wait for results table to be present
    WebDriverWait(context.driver, 10).until(
        EC.presence_of_element_located((By.ID, "search_results"))
    )
    element = context.driver.find_element(By.ID, "search_results")
    assert name in element.text, \
        f"Expected to see '{name}' in results but didn't find it"


@then('I should not see "{name}" in the results')
def step_impl(context, name):
    """Check that a product name does NOT appear in the results"""
    element = context.driver.find_element(By.ID, "search_results")
    assert name not in element.text, \
        f"Did not expect to see '{name}' in results but found it"