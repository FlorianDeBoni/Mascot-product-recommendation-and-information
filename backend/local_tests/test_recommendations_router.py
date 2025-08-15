import sys
from pathlib import Path

# Add the product recommendation folder to PATH
backend_root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_root_dir))

from recommendation.core.router import is_information_request

while True:

    request = input("\n\n>>> ")
    formatted_request = {"role": "user", "content": request}
    is_recommendation, message = is_information_request([None, formatted_request])
    print(f"\n\n>>> SYSTEM ANSWER: {is_recommendation, message}")