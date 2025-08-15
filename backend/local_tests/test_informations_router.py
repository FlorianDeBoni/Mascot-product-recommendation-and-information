import sys
from pathlib import Path

# Add the product recommendation folder to PATH
backend_root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_root_dir))

from information.core.router import is_recommendation_request

while True:

    request = input("\n\n>>> ")
    formatted_request = {"role": "user", "content": request}
    request_type, message = is_recommendation_request([None, formatted_request])
    print(f"\n\n>>> IDENTIFIED REQUEST TYPE: {request_type}")
    print(f">>> SYSTEM ANSWER: {message}")