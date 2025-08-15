import regex
from typing import Dict, List
import regex


EXACT_ATTRIBUTE_TYPE_WEIGHTS = {
    "product_type": 100,
    "product_range": 5,
    "features": 3,
    "available_colors": 1,
    "certification": 1,
    "industry_name": 1,
    "customer_segment": 3,
    "quality_number": 100,
    "materials": 3,
}


def exact_product_type_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the product types in the database that closely match one of the requested product types.
    Every database product type containing one of the requested product types will be selected.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested product types.
    database_attributes : list[str]
        The list of database product types.

    Returns
    -------
    list[str]
        The list of product types in the database that closely match one of the requested product types.
    """

    selected_attributes = []

    for request_attribute in request_attributes:
        for database_attribute in database_attributes:
            if request_attribute.lower() in database_attribute.lower().replace("&", "and"):
                selected_attributes.append(database_attribute)

    return selected_attributes


def exact_product_range_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the product ranges in the database that closely match one of the requested product ranges.
    Every database product range containing one of the requested product ranges will be selected.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested product ranges.
    database_attributes : list[str]
        The list of database product ranges.

    Returns
    -------
    list[str]
        The list of product ranges in the database that closely match one of the requested product ranges.
    """

    selected_attributes = []

    for request_attribute in request_attributes:
        for database_attribute in database_attributes:
            if request_attribute.lower() in database_attribute.lower():
                selected_attributes.append(database_attribute)

    return selected_attributes


def exact_features_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the features in the database that closely match one of the requested features.
    Apart from exact matches, a few exceptions can be included (e.g. "women" in the requested features will match the "Ladies fit" feature).

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested features.
    database_attributes : list[str]
        The list of database features.

    Returns
    -------
    list[str]
        The list of features in the database that closely match one of the requested features.
    """

    exceptions_matches = {
        "(wom(a|e)n|Ladies)": [
            "Ladies fit",
            "Ladies fit DIAMOND",
            "Ladies fit PEARL"
        ],
        "water([-\\s]?proof|[-\\s]repellent)": [
            "Waterproof",
            "Water-resistant in accordance with the standard",
            "wind- and waterproof",
        ],
        "water[-\\s]?repellent": [
            "Water-repellent",
            "Footwear is water-repellent (WR)",
            "Water repellent and breathable",
            "windproof and  water-repellent"
        ],
        "wind[-\\s]?proof": [
            "wind- and waterproof",
            "windproof and  water-repellent"
        ],
        "breathable": ["Water repellent and breathable"]
    }

    attribute_additions = request_attributes.copy()
    for attribute in request_attributes:
        for pattern, attributes_to_add in exceptions_matches.items():
            if regex.match(pattern, attribute, regex.IGNORECASE) is not None:
                attribute_additions.extend(attributes_to_add)

    lower_request_attributes = [a.lower() for a in attribute_additions]

    selected_attributes = [
        attribute for attribute in database_attributes
        if attribute.lower() in lower_request_attributes
    ]

    return selected_attributes


def exact_color_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the colors (and color combinations) in the database that closely match one of the requested colors (or color combinations).
    Every database color (and combination) containing one of the requested colors (or combinations) will be selected.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested colors (and combinations).
    database_attributes : list[str]
        The list of database colors (and combinations).

    Returns
    -------
    list[str]
        The list of colors (and combinations) in the database that closely match one of the requested colors (or combinations).
    """

    selected_attributes = []

    for request_attribute in request_attributes:
        for database_attribute in database_attributes:
            if request_attribute.lower() in database_attribute.lower():
                selected_attributes.append(database_attribute)

    return selected_attributes


def exact_certification_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the certifications in the database that include one of the requested certifications.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested certifications.
    database_attributes : list[str]
        The list of database certifications.

    Returns
    -------
    list[str]
        The list of certifications in the database that closely match one of the requested certifications.
    """

    def tokenize_cert(s: str):
        # Normalize: remove non-alphanum, lowercase
        s = regex.sub(r'[^A-Za-z0-9 ]', '', s).lower()
        # Split into alternating letter and digit groups
        return regex.findall(r'[a-z]+|\d+', s)

    def certification_inclusion(sub: str, main: str) -> bool:
        sub_tokens = tokenize_cert(sub)
        main_tokens = tokenize_cert(main)

        # Walk through main to find each sub token in order
        i = 0
        for token in sub_tokens:
            while i < len(main_tokens) and main_tokens[i] != token:
                i += 1
            if i == len(main_tokens):
                return False
            i += 1
        return True

    selected_attributes = []
    for database_attribute in database_attributes:
        for request_attribute in request_attributes:
            if certification_inclusion(request_attribute, database_attribute):
                selected_attributes.append(database_attribute)

    return selected_attributes


def exact_industry_name_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the industry names in the database that closely match one of the requested industry names.
    Only exact matches are selected here.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested industry names.
    database_attributes : list[str]
        The list of database industry names.

    Returns
    -------
    list[str]
        The list of industry names in the database that closely match one of the requested industry names.
    """

    lower_request_attributes = [a.lower() for a in request_attributes]

    selected_attributes = [
        attribute for attribute in database_attributes
        if attribute.lower() in lower_request_attributes
    ]

    return selected_attributes


def exact_customer_segment_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the population segments in the database that closely match one of the requested population segments.
    Apart from exact matches, a few exceptions can be included (e.g. "woman" in the requested features will match the "Women" segment from the database).
    If contradictory attributes are requested (e.g. for men and for women), then both attributes are discarded.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested population segments.
    database_attributes : list[str]
        The list of database population segments.

    Returns
    -------
    list[str]
        The list of population segments in the database that closely match one of the requested population segments.
    """

    exceptions_matches = {
        "\\bman\\b": [
            "Men"
        ],
        "\\b(woman|lady|ladies)\\b": [
            "Women"
        ],
        "\\bchild\\b": [
            "Children"
        ],
        "\\bplumbers?\\b": [
            "Plumber (outdoor)"
        ],
    }

    attribute_additions = request_attributes.copy()
    for attribute in request_attributes:
        for pattern, attributes_to_add in exceptions_matches.items():
            if regex.match(pattern, attribute, regex.IGNORECASE) is not None:
                attribute_additions.extend(attributes_to_add)

    lower_request_attributes = [a.lower() for a in attribute_additions]

    # Remove contradictory attributes
    if "adult" in lower_request_attributes and "children" in lower_request_attributes:
        lower_request_attributes.remove("adult")
        lower_request_attributes.remove("children")
    if "men" in lower_request_attributes and "women" in lower_request_attributes:
        lower_request_attributes.remove("men")
        lower_request_attributes.remove("women")

    selected_attributes = [
        attribute for attribute in database_attributes
        if attribute.lower() in lower_request_attributes
    ]

    return selected_attributes


def exact_quality_number_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the quality numbers in the database that closely match one of the requested quality numbers.
    For now, only exact matches are selected.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested quality numbers.
    database_attributes : list[str]
        The list of database quality numbers.

    Returns
    -------
    list[str]
        The list of quality numbers in the database that closely match one of the requested quality numbers.
    """

    selected_attributes = []
    for attribute in request_attributes:
        if attribute.upper() in database_attributes:
            selected_attributes.append(attribute.upper())

    return selected_attributes


def exact_materials_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the materials in the database that closely match one of the requested materials.
    

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested materials.
    database_attributes : list[str]
        The list of database materials.

    Returns
    -------
    list[str]
        The list of materials in the database that closely match one of the requested materials.
    """
    
    def material_strings_to_dict(material_strings):
        material_dict = {}
        for material_string in material_strings.split("/"):
            match = regex.match(r'^\s*((?:\d+\.\d+)|(?:\d+\.?)|(?:\.\d+))%\s*(.*)', material_string)
            if match:
                number = float(match.group(1))
                text = match.group(2)
                material_dict[text] = number
            else:
                material_dict[material_string] = None
        return material_dict
    
    request_material_dicts = [material_strings_to_dict(attribute) for attribute in request_attributes]
    
    selected_attributes = []
    for database_attribute in database_attributes:
        database_material_dict = material_strings_to_dict(database_attribute)
        
        for request_material_dict in request_material_dicts:
        
            for rm, rp in request_material_dict.items():
                
                if rp is None:
                    for dm, dp in database_material_dict.items():
                        if rm.lower() in dm.lower():
                            break
                    else:
                        break
                
                else:
                    total = 0
                    for dm, dp in database_material_dict.items():
                        if rm.lower() in dm.lower():
                            if dp is None:
                                break
                            else:
                                total += dp
                    else:
                        if total != rp:
                            break
        
            else:
                selected_attributes.append(database_attribute)
                break
    
    return selected_attributes


def exact_quality_number_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the quality numbers in the database that closely match one of the requested quality numbers.
    For now, only exact matches are selected.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested quality numbers.
    database_attributes : list[str]
        The list of database quality numbers.

    Returns
    -------
    list[str]
        The list of quality numbers in the database that closely match one of the requested quality numbers.
    """

    selected_attributes = []
    for attribute in request_attributes:
        if attribute.upper() in database_attributes:
            selected_attributes.append(attribute.upper())

    return selected_attributes


def exact_materials_matching(request_attributes: List[str], database_attributes: List[str]) -> List[str]:
    """
    Finds the materials in the database that closely match one of the requested materials.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested materials.
    database_attributes : list[str]
        The list of database materials.

    Returns
    -------
    list[str]
        The list of materials in the database that closely match one of the requested materials.
    """
    
    def material_strings_to_dict(material_strings):
        material_dict = {}
        for material_string in material_strings.split("/"):
            match = regex.match(r'^\s*((?:\d+\.\d+)|(?:\d+\.?)|(?:\.\d+))%\s*(.*)', material_string)
            if match:
                number = float(match.group(1))
                text = match.group(2)
                material_dict[text] = number
            else:
                material_dict[material_string] = None
        return material_dict
    
    request_material_dicts = [material_strings_to_dict(attribute) for attribute in request_attributes]
    
    selected_attributes = []
    for database_attribute in database_attributes:
        database_material_dict = material_strings_to_dict(database_attribute)
        
        for request_material_dict in request_material_dicts:
        
            for rm, rp in request_material_dict.items():
                
                if rp is None:
                    for dm, dp in database_material_dict.items():
                        if rm.lower() in dm.lower():
                            break
                    else:
                        break
                
                else:
                    total = 0
                    for dm, dp in database_material_dict.items():
                        if rm.lower() in dm.lower():
                            if dp is None:
                                break
                            else:
                                total += dp
                    else:
                        if total != rp:
                            break
        
            else:
                selected_attributes.append(database_attribute)
                break
    
    return selected_attributes


def exact_attribute_matching(
    request_attributes: Dict[str, List[str]],
    database_attributes: Dict[str, List[str]]
) -> Dict[str, Dict[str, float]]:

    # Define the functions for each attribute type here
    exact_matching_functions = {
        "product_type": exact_product_type_matching,
        "product_range": exact_product_range_matching,
        "features": exact_features_matching,
        "available_colors": exact_color_matching,
        "certification": exact_certification_matching,
        "industry_name": exact_industry_name_matching,
        "customer_segment": exact_customer_segment_matching,
        "quality_number": exact_quality_number_matching,
        "materials": exact_materials_matching,
    }

    # Iterate over every attribute type
    exactly_matched_attributes = {}
    for attribute_type in database_attributes.keys():
        if attribute_type in request_attributes:

            # Find which attributes in the database closely match the requested attributes
            selected_attributes = exact_matching_functions[attribute_type](
                request_attributes[attribute_type],
                database_attributes[attribute_type]
            )

            # Get the score for this specific attribute type and store it
            score = EXACT_ATTRIBUTE_TYPE_WEIGHTS[attribute_type]
            attributes_with_scores = {a: score for a in selected_attributes}
            exactly_matched_attributes[attribute_type] = attributes_with_scores
        else:
            # If the attribute type is not specified in the request, store an empty dictionnary
            exactly_matched_attributes[attribute_type] = {}

    return exactly_matched_attributes
