import json
from pathlib import Path
from typing import Optional, Dict, List

from .attribute_matching import match_attributes


def rank_products(
    exact_matches: Dict[str, Dict[str, float]],
    semantic_matches: Dict[str, Dict[str, float]],
    attributes_per_product: Dict,
) -> Dict[int, List[str]]:
    """
    Ranks every product by their number of exactly matched attributes (accounting for priority weights).
    Also discards products that don't match any of the exact or semantic attributes.

    Parameters
    ----------
    exact_matches : dict[str, dict[str, float]]
        A nested dictionary where keys are attribute types, and values are dictionaries
        of exactly matched attributes, with their priority scores.
    semantic_matches : dict[str, dict[str, float]]
        A nested dictionary where keys are attribute types, and values are dictionaries
        of semantically matched attributes, with their similarity scores.
    attributes_per_product : dict
        The database of each product's attributes.

    Returns
    -------
    dict[int, list[str]]
        A dictionnary containing the priority order as keys and the list of corresponding product ids as values.
    """

    product_priority_scores = {}

    # Iterate over every product
    for product_id, product_attributes in attributes_per_product.items():

        # Initialize the priority score to 0, and a flag to exclude it if no matches are in this product (exact or semantic)
        product_priority_score = 0
        exclude_product = True

        # Iterate over every attribute type for the exact matches
        for attribute_type, exact_attributes in exact_matches.items():
            if len(exact_attributes) == 0:
                continue

            # Get the score for the exact matches for this attribute type (the formula differs from one attribute type to another)
            exact_attribute_type_score = get_attribute_type_score(
                attribute_type, exact_attributes, product_attributes[attribute_type])
            product_priority_score += exact_attribute_type_score
            if exact_attribute_type_score > 0:
                exclude_product = False

            # Get the score for the semantic matches (does not increment the priority score, this is just to see whether to exclude the product or not)
            semantic_attribute_type_score = get_attribute_type_score(
                attribute_type, semantic_matches[attribute_type], product_attributes[attribute_type])
            if semantic_attribute_type_score > 0:
                exclude_product = False

        # Store the product
        if not exclude_product:
            if product_priority_score not in product_priority_scores:
                product_priority_scores[product_priority_score] = []
            product_priority_scores[product_priority_score].append(product_id)

    return product_priority_scores


def break_ties(
    product_ids: List[str],
    semantic_matches: Dict[str, Dict[str, float]],
    attributes_per_product: Dict
) -> Dict[str, float]:
    """
    Sorts a list of products based on their semantic similarity scores.

    Parameters
    ----------
    product_ids: list[str]
        The list of products to differentiate
    semantic_matches : dict[str, dict[str, float]]
        A nested dictionary where keys are attribute types, and values are dictionaries
        of semantically matched attributes, with their similarity scores.
    attributes_per_product : dict
        The database of each product's attributes.

    Returns
    -------
    dict[str, float]
        The sorted product ids, with their similarity scores.
    """

    product_scores = {}

    # Iterate over every product
    for product_id in product_ids:

        product_score = 0
        product_attributes = attributes_per_product[product_id]

        # Iterate over every relevant attribute type
        for attribute_type, attribute_values in semantic_matches.items():
            if len(attribute_values) == 0:
                continue

            # Get the score for this attribute type (the formula differs from one attribute type to another)
            product_attribute_type_score = get_attribute_type_score(
                attribute_type, attribute_values, product_attributes[attribute_type])

            # Increment the global product score
            product_score += product_attribute_type_score

        # Store the global product score
        product_scores[product_id] = product_score

    # Sort products based on their matching score
    sorted_products = sorted(list(product_scores.keys()),
                             key=product_scores.get, reverse=True)

    # Create output dicts: One storing the global score of each product and the other storing the scores per attibute type per product
    sorted_product_scores = {product: float(
        product_scores[product]) for product in sorted_products}

    return sorted_product_scores


def get_attribute_type_score(attribute_type, attribute_scores, product_attributes):

    updating_functions = {
        "product_type": max,
        "available_colors": max,
        "features": lambda x, y: x+y,
        "certification": lambda x, y: x+y,
        "industry_name": max,
        "product_range": max,
        "customer_segment": lambda x, y: x+y,
        "quality_number": max,
        "materials": max,
    }

    attribute_type_score = 0

    # Iterate over every possible attribute value
    for attribute_value, attribute_matching_score in attribute_scores.items():

        # Check if attribute is in one of the attributes fot this product
        if (isinstance(product_attributes, list) and attribute_value in product_attributes) or \
                (isinstance(product_attributes, str) and attribute_value == product_attributes):
            # Update attribute_type score based on the attribute type
            attribute_type_score = updating_functions[attribute_type](
                attribute_type_score, attribute_matching_score
            )

    return attribute_type_score


def display_output(semantic_scores, ranks, extracted_keywords, exact_attribute_matches, semantic_attribute_matches, attributes_per_product):

    # Extracted keywords
    print("\n")
    print("\n".join([f"{k} keywords: {v}" for k,
          v in extracted_keywords.items()]))
    print("\n")

    # Top exact attributes
    msg = ""
    for attribute_type, exact_matches in exact_attribute_matches.items():
        if len(exact_matches) == 0:
            continue

        msg += f"Exact attribute matches ({attribute_type}):\n"
        for attribute in exact_matches:
            msg += f"- {attribute}\n"
        msg += "\n"
    print(msg)

    # Top semantic attributes
    msg = ""
    for attribute_type, semantic_matches in semantic_attribute_matches.items():
        if len(semantic_matches) == 0:
            continue

        i = 0
        msg += f"Top semantic attribute matches ({attribute_type}):\n"
        for attribute, attribute_score in semantic_matches.items():
            if i == 5:
                break
            msg += f"- {attribute}: {attribute_score:.3f}\n"
            i += 1
        msg += "\n"
    print(msg)

    # Best matches info
    numbers = ["Best", "2nd", "3rd", "4th", "5th"]
    best_matches = list(semantic_scores.keys())[:5]
    msg = ""
    for i, product_id in enumerate(best_matches):
        msg += f"{numbers[i]} match: {product_id}\n"
        msg += f"Priority rank: {ranks[i]}\n"
        msg += f"Semantic score: {semantic_scores[product_id]:.3f}\n"
        msg += attributes_per_product[product_id]["product_url"] + "\n\n\n"
    print(msg)


def match_products(
    exact_attribute_matches: Dict[str, Dict[str, float]],
    semantic_attribute_matches: Dict[str, Dict[str, float]],
    extracted_keywords: Optional[List[str]] = [],
    n_matches: int = -1,
    verbose: bool = False
) -> Dict[str, float]:
    """
    Matches products based on attribute matches.

    Parameters
    ----------
    exact_attribute_matches : dict[str, dict[str, float]]
        A nested dictionary where keys are attribute types, and values are dictionaries
        of exactly matched attributes, with their priority scores.
    semantic_attribute_matches : dict[str, dict[str, float]]
        A nested dictionary where keys are attribute types, and values are dictionaries
        of semantically matched attributes, with their similarity scores.
    extracted_keywords : list[str], optional
        A list of keywords extracted from the input request, for debug purposes. Defaults to [].
    n_matches : int, optional
        The number of products to return. Defaults to 10.
    verbose : bool, optional
        If `True`, additional details about the matches are displayed. Defaults to `False`.

    Returns
    -------
    dict[str, float]
        A dictionary of the top matched products and their overall similarity scores.
    """

    # Load the database of products
    attribute_per_product_file = Path(
        __file__).parent / "attributes_per_product.json"
    attributes_per_product = json.load(
        open(attribute_per_product_file, encoding="utf-8"))

    # Get the priority score of every product. That is, the number of exact matches weighed by the attribute type importance
    ranked_products = rank_products(
        exact_attribute_matches, semantic_attribute_matches, attributes_per_product)

    # Within each priority bucket, sort the products based on their semantic matching scores
    matched_product_ids = []
    matched_product_ranks = []
    matched_product_scores = {}
    ranks = sorted(list(ranked_products.keys()), reverse=True)
    for rank in ranks:
        if len(matched_product_ids) == n_matches:
            break
        sorted_bucket = break_ties(
            ranked_products[rank], semantic_attribute_matches, attributes_per_product)
        matched_product_ids.extend(sorted_bucket.keys())
        matched_product_ranks.extend([rank]*len(sorted_bucket))
        matched_product_scores = matched_product_scores | sorted_bucket

    # Only select the top product matches
    final_product_ids = matched_product_ids[:n_matches]
    final_ranks = matched_product_ranks[:n_matches]
    final_products = {product: score for product, score in matched_product_scores.items(
    ) if product in final_product_ids}

    # Display the result in the console (for debugging)
    if verbose:
        display_output(final_products, final_ranks, extracted_keywords,
                       exact_attribute_matches, semantic_attribute_matches, attributes_per_product)

    return final_products


def full_pipeline(
    request: str,
    attributes_to_match: List[str],
    n_matches: int = 10,
    verbose: bool = False
) -> Dict[str, float]:
    """
    Executes the full pipeline for matching products based on an input request.

    Parameters
    ----------
    request : str
        The input request to process for attribute matching and product matching.
    attributes_to_match : list[str]
        A list of specific attributes to match against.
    n_matches : int, optional
        The number of product matches to return. Defaults to 10.
    verbose : bool, optional
        If `True`, prints additional details about the processing steps. Defaults to `False`.

    Returns
    -------
    dict[str, float]
        A dictionary of the top matched products and their overall similarity scores.
    """

    # Attribute matching
    all_exact_matches = {}
    all_semantic_matches = {}
    extracted_keywords = {}
    for attribute_type in attributes_to_match:
        exact_matches, semantic_matches, extracted_attribute_keywords = match_attributes(
            request, attribute_type, n_matches=5)
        all_exact_matches[attribute_type] = exact_matches
        all_semantic_matches[attribute_type] = semantic_matches
        extracted_keywords[attribute_type] = extracted_attribute_keywords

    # Find the product matching the selected attributes
    match_products(all_exact_matches, all_semantic_matches,
                   extracted_keywords, n_matches, verbose)
