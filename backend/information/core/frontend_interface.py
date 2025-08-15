from typing import List, Dict, Optional, Generator, Any

from .router import is_recommendation_request
from .product_information_functions import identify_product_id, check_id_format, get_product_info, answer_user_query


def is_product_recommendation_request(history: List[Dict[str, Any]], base_prompt: Optional[str], structures: Optional[Dict]) -> bool:
    return is_recommendation_request(history, base_prompt, structures)


def ID_extraction(history: List[Dict[str, Any]], base_prompt: Optional[str], structure: Optional[str]) -> List[str]:
    return identify_product_id(history, base_prompt, structure)


def is_valid_ID(extracted_product_id: str) -> bool:
    return check_id_format(extracted_product_id)


def get_product_informations(product_id: str) -> Dict[str, Any]:
    return get_product_info(product_id)


def generate_reply(history: List[Dict[str, Any]], products_information: Dict[str, Any], base_prompt: Optional[str]) -> Generator[str, None, None]:
    return answer_user_query(history, products_information, base_prompt)
