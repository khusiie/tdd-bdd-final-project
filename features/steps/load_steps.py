######################################################################
# Copyright 2016, 2023 John J. Rofrano. All Rights Reserved.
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

"""
Product Steps

Steps file for products.feature

For information on Waiting until elements are present in the HTML see:
    https://selenium-python.readthedocs.io/waits.html
"""
"""
Background Steps for BDD scenarios
File: features/steps/load_steps.py
"""
import requests
from behave import given

# HTTP Status Codes
HTTP_200_OK = 200
HTTP_201_CREATED = 201
HTTP_204_NO_CONTENT = 204


@given('the following products')
def step_impl(context):
    """
    Delete all Products and load new ones
    
    This step is executed before each scenario to ensure a clean state.
    The context.table contains the data from the Background section.
    """
    # Get the REST API endpoint from the context
    rest_endpoint = f"{context.base_url}/products"
    
    # Delete all existing products to start with a clean slate
    # First, get all products
    context.resp = requests.get(rest_endpoint)
    if context.resp.status_code == 200:
        products = context.resp.json()
        # Delete each product individually
        for product in products:
            delete_resp = requests.delete(f"{rest_endpoint}/{product['id']}")
            assert delete_resp.status_code == HTTP_204_NO_CONTENT
    
    # Load the database with new products from the Background table
    for row in context.table:
        # Create payload with product data from the table row
        payload = {
            "name": row['name'],
            "description": row['description'],
            "price": row['price'],
            "available": row['available'] in ['True', 'true', '1'],
            "category": row['category']
        }
        
        # Send a POST request to create the product
        context.resp = requests.post(rest_endpoint, json=payload)
        
        # Assert that the product was created successfully
        assert context.resp.status_code == HTTP_201_CREATED