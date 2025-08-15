from pathlib import Path
import json
from typing import Generator, Optional, Dict, List, Tuple, Any

from shared.openai_utils import send_chat_completion_basic, send_chat_completion_stream, load_prompt
from .attribute_matching import match_attributes, find_matches
from .product_matching import match_products


# Define what attributes will be used without any user overwriting
ATTRIBUTES_TO_MATCH = [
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


def extract_and_match_attributes_from_request(
    request: str,
    attribute_type: str,
    n_matches: int,
    base_prompt: str,
    structure_description: str,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
    """
    Extracts and matches attributes from the user request, for a specific attribute type.

    Parameters
    ----------
    request : str
        The user request from which attributes will be extracted.
    attribute_type: str
        The name of the attribute type we want to extract.
    n_matches : int
        The maximum number of matches to return for each attribute type.
    base_prompt : str
        The base prompt to guide the GPT for attribute extraction.
    structure_description  : str
        The overloading description for the structure description.

    Returns
    -------
    list[dict]
        A list of dictionaries, containing the exact attribute matches in the form:
            - "value": The attribute name as a string.
            - "similarity": The score as a float.
    list[dict]
        A list of dictionaries, containing the semantic attribute matches in the form:
            - "value": The attribute name as a string.
            - "similarity": The score as a float.
    list[str]
        The list of extracted keywords.
    """
    # Perform attribute matching from the request
    exact_matches_attributes, semantic_matches_attributes, extracted_keywords = match_attributes(
        request, attribute_type, n_matches=n_matches, base_prompt=base_prompt, structure_description=structure_description)
    # Format the output to satisfy frontend constraints
    exact_matches = []
    for attribute_name, sim in exact_matches_attributes.items():
        exact_matches.append(
            {"value": attribute_name, "similarity": sim})
    semantic_matches = []
    for attribute_name, sim in semantic_matches_attributes.items():
        semantic_matches.append(
            {"value": attribute_name, "similarity": sim})
    return exact_matches, semantic_matches, extracted_keywords


def match_user_attribute_request(
    attribute_request: str,
    attribute_type: str,
    n_matches: int
) -> List[Dict[str, float]]:
    """
    Finds the database attributes that match the user additional attribute request the best.

    Parameters
    ----------
    attribute_request : str
        The user-defined attribute request.
    attribute_type : str
        The type of attribute to search.
    n_matches : int
        The number of matches to return.

    Returns
    -------
    list[dict[str, float]]
        A list of dictionaries, each containing:
        - "value": The matched attribute name as a string.
        - "similarity": The similarity score as a float.
    """
    # Load database attribute embeddings
    attribute_embeddings_file = Path(
        __file__).parent / "product_attributes_embeddings_miniLM.json"
    attribute_embeddings = json.load(open(attribute_embeddings_file))[
        attribute_type]

    # Find matches
    matched_exact_attributes, matched_semantic_attributes = find_matches(
        attribute_embeddings,  [attribute_request], attribute_type, n_matches)
    # Format the output to satisfy frontend constraints
    exact_output_list = []
    for attribute_name, sim in matched_exact_attributes.items():
        exact_output_list.append({"value": attribute_name, "similarity": sim})

    semantic_output_list = []
    for attribute_name, sim in matched_semantic_attributes.items():
        semantic_output_list.append(
            {"value": attribute_name, "similarity": sim})

    return exact_output_list, semantic_output_list


def find_product_matches(
    unformatted_exact_attribute_matches: Dict[str, List[Dict]],
    unformatted_semantic_attribute_matches: Dict[str, List[Dict]],
    keywords: Dict[str, List[Dict]],
    n_matches: int
) -> List[Dict[str, str]]:
    """
    Finds product matches based on attribute matches.

    Parameters
    ----------
    unformatted_attribute_matches : dict[str, list[dict]]
        A dictionary of attribute matches where:
        - Keys are attribute types.
        - Values are lists of dictionaries containing:
            - "value": The matched attribute name as a string.
            - "similarity": The similarity score as a float.
    n_matches : int
        The maximum number of product matches to return.

    Returns
    -------
    list[dict[str, str]]
        An ordered list of dictionaries where each entry corresponds to a product match, containing:
        - "id": The product ID as a string.
        - "description": The product's description.
        - "link": A URL link to the product.
        - and more
    """

    # Load product attributes file
    attribute_per_product_file = Path(
        __file__).parent / "attributes_per_product.json"
    attributes_per_product = json.load(
        open(attribute_per_product_file, encoding="utf-8"))

    # Transform unformatted input to satisfy backend constraints
    formatted_exact_attribute_matches = {}
    for attribute_type, match_list in unformatted_exact_attribute_matches.items():
        formatted_exact_attribute_matches[attribute_type] = {}
        for match_dict in match_list:
            formatted_exact_attribute_matches[attribute_type][match_dict["value"]
                                                              ] = match_dict["similarity"]

    formatted_semantic_attribute_matches = {}
    for attribute_type, match_list in unformatted_semantic_attribute_matches.items():
        formatted_semantic_attribute_matches[attribute_type] = {}
        for match_dict in match_list:
            formatted_semantic_attribute_matches[attribute_type][match_dict["value"]
                                                                 ] = match_dict["similarity"]

    # Perform product matching
    sorted_product_matches = match_products(
        formatted_exact_attribute_matches, formatted_semantic_attribute_matches, keywords, n_matches)
    ID_list = sorted_product_matches.keys()

    # Format the output to satisfy frontend constraints
    output_list = []
    for product_id in ID_list:
        output_list.append({
            "id": product_id,
            "description":  attributes_per_product[product_id]["description"],
            "link": attributes_per_product[product_id]["product_url"],
            "Type": [attributes_per_product[product_id]["product_type"]],
            "Range": [attributes_per_product[product_id]["product_range"]],
            "image": attributes_per_product[product_id]["image_url"],
            "Colors": attributes_per_product[product_id]["available_colors"],
            "Industry name": attributes_per_product[product_id]["industry_name"],
            "Certifications": attributes_per_product[product_id]["certification"],
            "Features": attributes_per_product[product_id]["features"],
            "Customer segment": attributes_per_product[product_id]["customer_segment"],
            "Materials": [attributes_per_product[product_id]["materials"]],
            "Quality number": [attributes_per_product[product_id]["quality_number"]],
        })

    return output_list


def generate_reply_email(
    original_request: str,
    unformatted_product_matches: List[Dict[str, str]],
    overwriting_prompt: Optional[str] = None,
) -> Generator[str, None, None]:
    """
    Generates a reply email based on the original request and product matches.

    Parameters
    ----------
    original_request : str
        The original user request or query to be addressed in the email.
    unformatted_product_matches : list[dict[str, str]]
        A list of dictionaries representing product matches.
        Each dictionary must at least contain the "id" field, representing the product ID.
    overwriting_prompt : str, optional
        A user-defined prompt template with placeholders for the `original_request` and `matching_result`.
        If `None`, the default prompt template is used.
        Defaults to None.

    Yields
    -------
    str
       A reply to the user answering their query.
    """

    # Parse product ids from input
    product_ids = [match["id"] for match in unformatted_product_matches]

    # Build the GPT prompt
    # Load product attributes file
    attribute_per_product_file = Path(
        __file__).parent / "attributes_per_product.json"
    attributes_per_product = json.load(open(attribute_per_product_file))

    # Format product matches to include the product's description, url, and relevant attributes
    formatted_product_matches = []
    for i, product_id in enumerate(product_ids):
        formatted_product_matches.append({
            "match_rank": i+1,
            "description":  attributes_per_product[product_id]["description"],
            "link": attributes_per_product[product_id]["product_url"],
            **{attribute_type: attributes_per_product[product_id][attribute_type] for attribute_type in ATTRIBUTES_TO_MATCH}
        })

    # Format the default base prompt if the user did not change it
    if overwriting_prompt is None:
        base_prompt = load_prompt("recommendation", "answer_request")
    else:
        base_prompt = overwriting_prompt

    history = [
        {"role": "system", "content": base_prompt},
        {"role": "user", "content": f"Here is the customer's request:\n\n{original_request}"},
        {"role": "user", "content": f"Here are the selected products and their information:\n\n{formatted_product_matches}"},

    ]
    yield from send_chat_completion_stream(history)


def translate_message(message: str, base_prompt: str) -> str:
    """
    Translates the user query from danish to english.

    Parameters
    ----------
    message : str
        The user query to translate.
    prompt : str
        The prompt to use.

    Returns
    -------
    str
        The user request translated to english.
    """

    if len(base_prompt)==0:
        base_prompt = load_prompt("recommendation", "translation")

    history = [
        {
            "role": "system",
            "content": base_prompt
        },
        {
            "role": "user",
            "content": message
        },
    ]

    translation = send_chat_completion_basic(history)
    return translation
