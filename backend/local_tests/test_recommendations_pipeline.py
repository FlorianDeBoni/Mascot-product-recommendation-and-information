import sys
from pathlib import Path

# Add the product recommendation folder to PATH
backend_root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_root_dir))

from recommendation.core.frontend_interface import ATTRIBUTES_TO_MATCH, extract_and_match_attributes_from_request, match_user_attribute_request, find_product_matches, generate_reply_email


request = "Find green rain jackets for women carpenters"

res1_attributes_exact = {}
res1_attributes_semantic = {}
res1_keywords = {}
for attribute_type in ATTRIBUTES_TO_MATCH:
    exact_matches, semantic_matches, extracted_keywords = extract_and_match_attributes_from_request(
        request, attribute_type, 5, None)
    res1_attributes_exact[attribute_type] = exact_matches
    res1_attributes_semantic[attribute_type] = semantic_matches
    res1_keywords[attribute_type] = extracted_keywords
print(res1_attributes_exact)
print(res1_attributes_semantic)
print(res1_keywords)
print("\n################################\n")

res2 = match_user_attribute_request("Waterproof", "features", 5)
print(res2)
print("\n################################\n")

res3 = find_product_matches(res1_attributes_exact, res1_attributes_semantic, res1_keywords, 5)
print(res3)
print("\n################################\n")

res4 = generate_reply_email(request, res3)
print("".join(res4))
