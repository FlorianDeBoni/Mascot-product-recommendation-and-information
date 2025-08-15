from django.test import TestCase
from shared.concurrent import executor
from core.frontend_interface import translate_message, extract_and_match_attributes_from_request, find_product_matches
from core.attribute_matching import test

DEFAULT_ATTRIBUTES_TO_MATCH = [
    "product_type",
    "available_colors",
    "features",
    "certification",
    "industry_name",
    "product_range"
]


def full_extraction(input: str, n_matches=5):
    # Translate the message to English
    translation = translate_message(input)

    # Extract attributes from the translated message
    n = 5
    prompts = {'Product type': None, 'Available colors': None, 'Features': None,
               'Certification': None, 'Industry name': None, 'Product range': None}

    format_dict = [
        "Product type",
        "Available colors",
        "Features",
        "Certification",
        "Industry name",
        "Product range",
    ]

    exact_matches = {}
    semantic_matches = {}
    keywords = {}

    inputs = [
        (translation, "product_type", n, prompts["Product type"]),
        (translation, "available_colors",
            n, prompts["Available colors"]),
        (translation, "features", n, prompts["Features"]),
        (translation, "certification", n, prompts["Certification"]),
        (translation, "industry_name", n, prompts["Industry name"]),
        (translation, "product_range", n, prompts["Product range"]),
    ]

    futures = [executor.submit(extract_and_match_attributes_from_request, *args)
               for args in inputs]
    results = [future.result() for future in futures]
    for k in range(len(format_dict)):
        exact_match, semantic_match, keyword = results[k]
        exact_matches[format_dict[k]] = exact_match
        semantic_matches[format_dict[k]] = semantic_match
        keywords[format_dict[k]] = keyword

    # Generating product recommendations
    convert_keys = {"Product type": "product_type",
                    "Available colors": "available_colors",
                    "Features": "features",
                    "Certification": "certification",
                    "Industry name": "industry_name",
                    "Product range": "product_range"}

    keywords = {convert_keys[key]: value for key, value in keywords.items()}
    exact_attributes = {
        convert_keys[key]: value for key, value in exact_matches.items()}
    semantic_attributes = {
        convert_keys[key]: value for key, value in semantic_matches.items()}

    products = find_product_matches(
        exact_attributes, semantic_attributes, keywords, 5)
    return products

# Template class to create unit tests
# To run: python manage.py test recommendation


class Template(TestCase):

    # It needs to start with 'test'
    def test_template(self):
        test()
        # Optional assertion to write in the report if the test passed successfully
        self.assertTrue(True)


class FullProcess(TestCase):

    def test_just_certification(self):
        prompt = "Find products with ProWash certification"
        products = full_extraction(prompt)
        for product in products:
            self.assertIn("ProWash®", product["Certifications"])

    def test_just_certification2(self):
        prompt = "Find OEKO-TEX® STANDARD 100 certification"
        products = full_extraction(prompt)
        for product in products:
            self.assertIn("OEKO-TEX® STANDARD 100", product["Certifications"])

    def test_certif_product_type(self):
        prompt = "Find skirts with OEKO-TEX® STANDARD 100 certification"
        products = full_extraction(prompt)
        for product in products:
            self.assertIn("Skirt", product["Type"])
            self.assertIn("OEKO-TEX® STANDARD 100", product["Certifications"])

    def test_colors(self):
        prompt = "Do you have any parka jackets in yellow/navy?"
        products = full_extraction(prompt)
        product = products[0]
        self.assertTrue(any("yellow" in color.lower() or "navy" in color.lower()
                        for color in product["Colors"]))
        self.assertIn("Parka Jacket", product["Type"])
