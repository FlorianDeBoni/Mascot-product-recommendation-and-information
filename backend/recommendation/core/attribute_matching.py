import json
from pathlib import Path
from typing import Tuple, Dict, List

from shared.openai_utils import send_chat_completion_structured, load_prompt, ExtractedKeywords, load_structures, make_model_with_custom_description
from .attribute_matching_functions_exact import exact_attribute_matching
from .attribute_matching_functions_semantic import semantic_attribute_matching


def extract_keywords(base_prompt: str, request: str, structure_description: str) -> List[str]:
    """
    Calls a GPT model to process the user request and extracts relevant attribute keywords from the response.

    Parameters
    ----------
    prompt : str
        The base promt guiding the GPT model.
    request : str
        The user's request.
    structure_description : str
        The description string for the structured output.

    Returns
    -------
    list[str]
        A list of extracted attribute keywords based on the request content and the base prompt.

    Raises
    ------
    RuntimeError
        If the function fails 10 times, the last exception encountered will be raised with its details.

    """
    
    # Send request to the GPT model
    history = [
        {"role": "system", "content": base_prompt},
        {"role": "user", "content": f"Here is the customer's request:\n\n{request}"},
    ]
    
    # Create a new model with the updated description
    key = load_structures()["recommendation"]["extractedKeywords"][0]["title"].lower()
    custom_description = {
        key: structure_description
    }
    dynamic_class = make_model_with_custom_description(ExtractedKeywords, custom_description)
    
    try:
        extracted_keywords = send_chat_completion_structured(history, dynamic_class)
        return extracted_keywords.keywords
    except Exception as e:
        print("Exception raised:", e)
        return []

def find_matches(database_embeddings, extracted_attribute_keywords, attribute_type, n_matches):

    # Find exact matches
    database_attribute_list = {
        attribute_type: list(database_embeddings.keys())}
    request_attributes = {attribute_type: extracted_attribute_keywords}
    exactly_matched_attributes = exact_attribute_matching(
        request_attributes, database_attribute_list
    )[attribute_type]
    
    # Find the semantic matches
    database_attribute_embeddings = {attribute_type: database_embeddings}
    semantically_matched_attributes = semantic_attribute_matching(
        request_attributes, database_attribute_embeddings
    )[attribute_type]
    
    # Sort the attributes and select the top ones
    sorted_attributes = sorted(
        list(semantically_matched_attributes.keys()),
        key=semantically_matched_attributes.get,
        reverse=True
    )
    if n_matches is not None:
        selected_semantic_attributes = sorted_attributes[:n_matches]
    else:
        selected_semantic_attributes = sorted_attributes

    # Remove the exactly matched attributes from the semantically matched ones
    selected_semantic_attributes = {
        attribute: semantically_matched_attributes[attribute]
        for attribute in selected_semantic_attributes
        if attribute not in exactly_matched_attributes
    }

    return exactly_matched_attributes, selected_semantic_attributes


def match_attributes(
    request: str,
    attribute_type: str,
    n_matches: int,
    base_prompt: str = None,
    structure_description: str = None,
) -> Tuple[Dict[str, float], Dict[str, float], List[str]]:
    """
    Finds best matching attributes from the database, and returns the extracted keywords that were used to compute those matches.

    Parameters
    ----------
    request : str
        The input request from which to extract keywords and match attributes.
    attribute_type : str
        The attribute type to match.
    n_matches : int, optional
        The number of matches to return for each attribute type. Defaults to 5.
    base_prompt : str, optional
        The base prompt to guide the GPT for attribute extraction. If None, a default prompt will be used.
    structure_description : str, optional
        The structure field description to use. If None, a default description will be used.

    Returns
    -------
    tuple[dict[str, float], dict[str, float], list[str]]
        - A dictionary containing exactly matched attributes and their priority scores.
        - A dictionary containing semantically matched attributes and their similarity scores.
        - A list containing the extracted keywords from the request.
    """

    # Load database embeddings
    attribute_embeddings_file = Path(
        __file__).parent / "product_attributes_embeddings_miniLM.json"
    database_embeddings = json.load(open(attribute_embeddings_file))[
        attribute_type]

    # Format full prompt by inserting the request in the base prompt
    if base_prompt is None:
        base_prompt = load_prompt("recommendation", attribute_type.lower())
    
    if structure_description is None:
        structure_description = load_structures()["recommendation"]["extractedKeywords"][0]["value"]

    # Extract relevant keywords from request
    extracted_attribute_keywords = extract_keywords(base_prompt, request, structure_description)

    if len(extracted_attribute_keywords) == 0:
        exact_matches, semantic_matches = {}, {}

    else:
        # Find the attributes that best match the extracted keywords
        exact_matches, semantic_matches = find_matches(
            database_embeddings, extracted_attribute_keywords, attribute_type, n_matches)

    return exact_matches, semantic_matches, extracted_attribute_keywords
