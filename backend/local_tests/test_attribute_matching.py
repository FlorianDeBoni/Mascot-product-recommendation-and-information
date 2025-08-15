import sys
from pathlib import Path

# Add the product recommendation folder to PATH
backend_root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_root_dir))

from recommendation.core.attribute_matching import match_attributes

ATTRIBUTE_TYPES = [
    "product_type",
    "available_colors",
    "features",
    "certification",
    "industry_name",
    "product_range",
    "customer_segment",
    "quality_number",
    "materials"
]

# Get request
request = input("\nInput text: ").lower()

all_exact_matches = {}
all_semantic_matches = {}
all_extracted_keywords = {}

# Match attributes
for attribute_type in ATTRIBUTE_TYPES:

    exact_matches, semantic_matches, extracted_keywords = match_attributes(
        request, attribute_type, n_matches=None
    )

    all_exact_matches[attribute_type] = exact_matches
    all_semantic_matches[attribute_type] = semantic_matches
    all_extracted_keywords[attribute_type] = extracted_keywords

# Display output
for attribute_type, keywords in all_extracted_keywords.items():

    if len(keywords) == 0:
        continue

    print(f"\nExtracted {attribute_type} keyword(s): {keywords}")
    print(f"Exact matches found ({attribute_type}):")
    for attribute_name, sim in all_exact_matches[attribute_type].items():
        print(f" - {attribute_name}: {round(sim, 2)}")
    print(f"Semantic matches found ({attribute_type}):")
    for attribute_name, sim in all_semantic_matches[attribute_type].items():
        print(f" - {attribute_name}: {round(sim, 2)}")
