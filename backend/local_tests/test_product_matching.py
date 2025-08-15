import sys
from pathlib import Path

# Add the product recommendation folder to PATH
backend_root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_root_dir))

from recommendation.core.product_matching import full_pipeline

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

request = input("\nInput request: ").lower()
full_pipeline(request, ATTRIBUTE_TYPES, verbose=True)
