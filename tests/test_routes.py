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
Product API Service Test Suite

Test cases can be run with the following:
  nosetests -v --with-spec --spec-color
  coverage report -m
  codecov --token=$CODECOV_TOKEN

  While debugging just these tests it's convenient to use this:
    nosetests --stop tests/test_service.py:TestProductService
"""
import os
import logging
from decimal import Decimal
from unittest import TestCase
from service import app
from service.common import status
from service.models import db,  Product
from tests.factories import ProductFactory

# Disable all but critical errors during normal test run
# uncomment for debugging failing tests
# logging.disable(logging.CRITICAL)

# DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///../db/test.db')
DATABASE_URI = os.getenv(
    "DATABASE_URI", "postgresql://postgres:postgres@localhost:5432/postgres"
)
BASE_URL = "/products"


######################################################################
#  T E S T   C A S E S
######################################################################
# pylint: disable=too-many-public-methods
class TestProductRoutes(TestCase):
    """Test Cases for Product Routes"""

    @classmethod
    def setUpClass(cls):
        """This runs once before the entire test suite"""
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
        app.logger.setLevel(logging.CRITICAL)
        Product.init_db(app)

    @classmethod
    def tearDownClass(cls):
        """This runs once after the entire test suite"""
        db.session.close()

    def setUp(self):
        """This runs before each test"""
        self.client = app.test_client()
        db.session.query(Product).delete()  # clean up the last tests
        db.session.commit()

    def tearDown(self):
        """This runs after each test"""
        db.session.remove()

    ######################################################################
    #  H E L P E R   M E T H O D S
    ######################################################################

    def _create_products(self, count):
        """Factory method to create products in bulk"""
        products = []
        for _ in range(count):
            test_product = ProductFactory()
            response = self.client.post(
                BASE_URL, json=test_product.serialize())
            self.assertEqual(
                response.status_code,
                status.HTTP_201_CREATED,
                "Could not create test product")
            new_product = response.get_json()
            test_product.id = new_product["id"]
            products.append(test_product)
        return products

    ######################################################################
    #  T E S T   C A S E S
    ######################################################################

    def test_index(self):
        """It should call the home page"""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_create_product(self):
        """It should Create a new Product"""
        test_product = ProductFactory()
        logging.debug("Test Product: %s", test_product.serialize())
        response = self.client.post(BASE_URL, json=test_product.serialize())
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Make sure location header is set
        location = response.headers.get("Location", None)
        self.assertIsNotNone(location)

        # Check the data is correct
        new_product = response.get_json()
        self.assertEqual(new_product["name"], test_product.name)
        self.assertEqual(new_product["description"], test_product.description)
        self.assertEqual(Decimal(new_product["price"]), test_product.price)
        self.assertEqual(new_product["available"], test_product.available)
        self.assertEqual(new_product["category"], test_product.category.name)

    # ----------------------------------------------------------
    # TEST READ
    # ----------------------------------------------------------
    def test_get_product(self):
        """It should Read a single Product"""
        # Create one product using the helper method
        test_product = self._create_products(1)[0]

        # Make a GET request to retrieve the product
        response = self.client.get(f"{BASE_URL}/{test_product.id}")

        # Assert that the return code was HTTP_200_OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check the json that was returned
        data = response.get_json()
        self.assertEqual(data["name"], test_product.name)

    def test_get_product_not_found(self):
        """It should not Read a Product that is not found"""
        # Make a GET request with an invalid product id (0)
        response = self.client.get(f"{BASE_URL}/0")

        # Assert that the return code was HTTP_404_NOT_FOUND
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ----------------------------------------------------------
    # TEST UPDATE
    # ----------------------------------------------------------
    def test_update_product(self):
        """It should Update an existing Product"""
        # Create a product to update
        test_product = self._create_products(1)[0]

        # Update the product data
        test_product.description = "Updated description"

        # Make a PUT request to update the product
        response = self.client.put(
            f"{BASE_URL}/{test_product.id}",
            json=test_product.serialize()
        )

        # Assert that the return code was HTTP_200_OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check the json that was returned
        data = response.get_json()
        self.assertEqual(data["description"], "Updated description")

    def test_update_product_not_found(self):
        """It should not Update a Product that is not found"""
        # Create product data
        test_product = ProductFactory()

        # Make a PUT request with an invalid product id (0)
        response = self.client.put(
            f"{BASE_URL}/0",
            json=test_product.serialize()
        )

        # Assert that the return code was HTTP_404_NOT_FOUND
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ----------------------------------------------------------
    # TEST DELETE
    # ----------------------------------------------------------
    def test_delete_product(self):
        """It should Delete a Product"""
        # Create a product to delete
        test_product = self._create_products(1)[0]

        # Make a DELETE request
        response = self.client.delete(f"{BASE_URL}/{test_product.id}")

        # Assert that the return code was HTTP_204_NO_CONTENT
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        # Assert that the response body is empty
        self.assertEqual(len(response.data), 0)

        # Verify the product was deleted by trying to get it
        response = self.client.get(f"{BASE_URL}/{test_product.id}")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ----------------------------------------------------------
    # TEST LIST
    # ----------------------------------------------------------
    def test_get_product_list(self):
        """It should Get a list of Products"""
        # Create 5 products
        self._create_products(5)

        # Make a GET request to list all products
        response = self.client.get(BASE_URL)

        # Assert that the return code was HTTP_200_OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check that we got back 5 products
        data = response.get_json()
        self.assertEqual(len(data), 5)

    def test_query_by_name(self):
        """It should Query Products by name"""
        # Create 5 products
        products = self._create_products(5)

        # Get the name of the first product
        test_name = products[0].name

        # Count how many have that name
        name_count = len([p for p in products if p.name == test_name])

        # Make a GET request with name query parameter
        response = self.client.get(
            BASE_URL,
            query_string=f"name={test_name}"
        )

        # Assert that the return code was HTTP_200_OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check that the count matches
        data = response.get_json()
        self.assertEqual(len(data), name_count)

        # Check that all products have the correct name
        for product in data:
            self.assertEqual(product["name"], test_name)

    def test_query_by_category(self):
        """It should Query Products by category"""
        # Create 10 products
        products = self._create_products(10)

        # Get the category of the first product
        test_category = products[0].category

        # Count how many have that category
        category_count = len(
            [p for p in products if p.category == test_category])

        # Make a GET request with category query parameter
        response = self.client.get(
            BASE_URL,
            query_string=f"category={test_category.name}"
        )

        # Assert that the return code was HTTP_200_OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check that the count matches
        data = response.get_json()
        self.assertEqual(len(data), category_count)

        # Check that all products have the correct category
        for product in data:
            self.assertEqual(product["category"], test_category.name)

    def test_query_by_availability(self):
        """It should Query Products by availability"""
        # Create 10 products
        products = self._create_products(10)

        # Get the availability of the first product
        test_availability = products[0].available
        # Count how many have that availability
        availability_count = len(
            [p for p in products if p.available == test_availability])

        # Make a GET request with available query parameter
        response = self.client.get(
            BASE_URL,
            query_string=f"available={str(test_availability).lower()}"
        )

        # Assert that the return code was HTTP_200_OK
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check that the count matches
        data = response.get_json()
        self.assertEqual(len(data), availability_count)

        # Check that all products have the correct availability
        for product in data:
            self.assertEqual(product["available"], test_availability)
