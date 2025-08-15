import numpy as np
import Levenshtein
import regex
from typing import Dict, List
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

EMBEDDING_MODEL = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

SEMANTIC_ATTRIBUTE_TYPE_WEIGHTS = {
    "product_type": 100,
    "product_range": 5,
    "features": 3,
    "available_colors": 1,
    "certification": 1,
    "industry_name": 1,
    "customer_segment": 3,
    "quality_number": 100,
    "materials": 100,
}

SEMANTIC_SCORE_THRESHOLDS = {
    "product_type": 0.5,
    "product_range": 3,
    "features": 0.7,
    "available_colors": 0.5,
    "certification": 5,
    "industry_name": 0.5,
    "customer_segment": 0.5,
    "quality_number": 1,
    "materials": 0.5,
}

COMPLEXITY_PENALTY = 0.02


def semantic_product_type_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database product types.
    This score is the maximal cosine similarity (computed with every requested product type).

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested product types.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database product type embeddings.

    Returns
    -------
    dict[str, float]
        The product types in the database that semantically match one of the requested product types, and their associated score.
    """

    # Embed request attributes
    request_attributes_embeddings = EMBEDDING_MODEL.encode(request_attributes)

    # Compute cosine similarity and, for each database attribute, store the max score among the similarities with the request attributes
    similarity_matrix = cosine_similarity(
        list(database_attributes_embeddings.values()),
        request_attributes_embeddings
    )

    # Apply a complexity penalty to have similar number of words between the requested and database attributes
    # Then, store the max score among the similarities with the requested attributes
    penalized_scores = {}
    for i, database_attribute in enumerate(database_attributes_embeddings.keys()):
        max_score = 0
        for j, request_attribute in enumerate(request_attributes):
            raw_score = similarity_matrix[i, j]
            complexity_difference = database_attribute.count(
                " ") - request_attribute.count(" ")
            penalized_score = raw_score - \
                COMPLEXITY_PENALTY * abs(complexity_difference)
            max_score = max(max_score, penalized_score)
        penalized_scores[database_attribute] = max_score

    # Normalize the penalized scores to span the full [0, 1] range
    max_score = max(penalized_scores.values())
    min_score = min(penalized_scores.values())
    normalized_scores = {
        attribute: (score - min_score) / (max_score - min_score)
        for attribute, score in penalized_scores.items()
    }

    # Remove all attributes having a low score
    selected_attributes = {
        attribute: score for attribute, score in normalized_scores.items()
        if score >= SEMANTIC_SCORE_THRESHOLDS["product_type"]
    }

    return selected_attributes


def semantic_product_range_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database product ranges.
    This score is binary (1 if less than a certain number of typos away from one of the requested product range, else 0).

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested product ranges.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database product range embeddings.

    Returns
    -------
    dict[str, float]
        The product ranges in the database that semantically match one of the requested product types, and their associated score.
    """

    # Iterate over every database and requested attributes
    scores = {}
    for database_attribute in database_attributes_embeddings.keys():
        min_distance = np.inf
        for request_attribute in request_attributes:
            # Compute the edit distance between requested and database attribute (i.e. number of typos) and store the best match
            distance = Levenshtein.distance(
                database_attribute.lower(), request_attribute.lower())
            min_distance = min(min_distance, distance)
        # Accept the attribute if there are less than 3 typos in it
        if min_distance <= SEMANTIC_SCORE_THRESHOLDS["product_range"]:
            scores[database_attribute] = 1

    return scores


def semantic_features_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database features.
    This score is the maximal cosine similarity (computed with every requested feature).

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested features.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database feature embeddings.

    Returns
    -------
    dict[str, float]
        The features in the database that semantically match one of the requested features, and their associated score.
    """

    # Embed request attributes
    request_attributes_embeddings = EMBEDDING_MODEL.encode(request_attributes)

    # Compute cosine similarity and, for each database attribute, store the max score among the similarities with the request attributes
    similarity_matrix = cosine_similarity(
        list(database_attributes_embeddings.values()),
        request_attributes_embeddings
    )

    # For each databse attribute, store the max score among the similarities with the requested attributes
    best_scores = np.max(similarity_matrix, axis=1)
    raw_scores = dict(zip(database_attributes_embeddings.keys(), best_scores))

    # Normalize the raw scores to span the full [0, 1] range
    max_score = max(raw_scores.values())
    min_score = min(raw_scores.values())
    normalized_scores = {
        attribute: (score - min_score) / (max_score - min_score)
        for attribute, score in raw_scores.items()
    }

    # Remove all attributes having a low score
    selected_attributes = {
        attribute: score for attribute, score in normalized_scores.items()
        if score >= SEMANTIC_SCORE_THRESHOLDS["features"]
    }

    return selected_attributes


def semantic_color_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database color combinations.
    This score is the maximal cosine similarity (computed with every requested color combination).

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested color combinations.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database color combination embeddings.

    Returns
    -------
    dict[str, float]
        The color combinations in the database that semantically match one of the requested color combination, and their associated score.
    """

    # Embed request attributes
    request_attributes_embeddings = EMBEDDING_MODEL.encode(request_attributes)

    # Compute cosine similarity and, for each database attribute, store the max score among the similarities with the request attributes
    similarity_matrix = cosine_similarity(
        list(database_attributes_embeddings.values()),
        request_attributes_embeddings
    )

    # For each databse attribute, store the max score among the similarities with the requested attributes
    best_scores = np.max(similarity_matrix, axis=1)
    raw_scores = dict(zip(database_attributes_embeddings.keys(), best_scores))

    # Normalize the raw scores to span the full [0, 1] range
    max_score = max(raw_scores.values())
    min_score = min(raw_scores.values())
    normalized_scores = {
        attribute: (score - min_score) / (max_score - min_score)
        for attribute, score in raw_scores.items()
    }

    # Remove all attributes having a low score
    selected_attributes = {
        attribute: score for attribute, score in normalized_scores.items()
        if score >= SEMANTIC_SCORE_THRESHOLDS["available_colors"]
    }

    return selected_attributes


def semantic_certification_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database certifications, relatively to the requested certifications.
    This score is maximal for strictly equal strings, then gradually decreases with the edition distance between the two strings.

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested certifications.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database certification embeddings.

    Returns
    -------
    dict[str, float]
        The certifications in the database that semantically match one of the requested certification, and their associated score.
    """

    # Iterate over every database and requested attributes
    scores = {}
    for database_attribute in database_attributes_embeddings.keys():
        min_distance = np.inf
        for request_attribute in request_attributes:
            # Compute the edit distance between requested and database attribute (i.e. number of typos) and store the best match
            distance = Levenshtein.distance(
                database_attribute.lower(), request_attribute.lower(), weights=(1, 0, 1))
            min_distance = min(min_distance, distance)
        # Compute the score by an affine transformation so the threshold is at 0 and perfect match is at 1
        if min_distance <= SEMANTIC_SCORE_THRESHOLDS["certification"]:
            score = 1 - min_distance / \
                (SEMANTIC_SCORE_THRESHOLDS["certification"] + 1)
            scores[database_attribute] = score

    # Last processing step specific to certifications: remove every non-exact match if an exact macth is present
    if len(scores) > 0 and max(scores.values()) == 1:
        scores = {k: v for k, v in scores.items() if v == 1}

    return scores


def semantic_industry_name_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database industry names.
    This score is the maximal cosine similarity (computed with every requested industry name).

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested industry names.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database industry name embeddings.

    Returns
    -------
    dict[str, float]
        The industry names in the database that semantically match one of the requested industry names, and their associated score.
    """

    # Embed request attributes
    request_attributes_embeddings = EMBEDDING_MODEL.encode(request_attributes)

    # Compute cosine similarity and, for each database attribute, store the max score among the similarities with the request attributes
    similarity_matrix = cosine_similarity(
        list(database_attributes_embeddings.values()),
        request_attributes_embeddings
    )

    # For each databse attribute, store the max score among the similarities with the requested attributes
    best_scores = np.max(similarity_matrix, axis=1)
    raw_scores = dict(zip(database_attributes_embeddings.keys(), best_scores))

    # Normalize the raw scores to span the full [0, 1] range
    max_score = max(raw_scores.values())
    min_score = min(raw_scores.values())
    normalized_scores = {
        attribute: (score - min_score) / (max_score - min_score)
        for attribute, score in raw_scores.items()
    }

    # Remove all attributes having a low score
    selected_attributes = {
        attribute: score for attribute, score in normalized_scores.items()
        if score >= SEMANTIC_SCORE_THRESHOLDS["industry_name"]
    }

    return selected_attributes


def semantic_customer_segment_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database population segments.
    This score is the maximal cosine similarity (computed with every requested population segment).

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested population segments.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database population segment embeddings.

    Returns
    -------
    dict[str, float]
        The population segments in the database that semantically match one of the requested population segments, and their associated score.
    """

    # Embed request attributes
    request_attributes_embeddings = EMBEDDING_MODEL.encode(request_attributes)

    # Compute cosine similarity and, for each database attribute, store the max score among the similarities with the request attributes
    similarity_matrix = cosine_similarity(
        list(database_attributes_embeddings.values()),
        request_attributes_embeddings
    )

    # For each databse attribute, store the max score among the similarities with the requested attributes
    best_scores = np.max(similarity_matrix, axis=1)
    raw_scores = dict(zip(database_attributes_embeddings.keys(), best_scores))

    # Normalize the raw scores to span the full [0, 1] range
    max_score = max(raw_scores.values())
    min_score = min(raw_scores.values())
    normalized_scores = {
        attribute: (score - min_score) / (max_score - min_score)
        for attribute, score in raw_scores.items()
    }

    # Remove all attributes having a low score
    selected_attributes = {
        attribute: score for attribute, score in normalized_scores.items()
        if score >= SEMANTIC_SCORE_THRESHOLDS["customer_segment"]
    }

    return selected_attributes


def semantic_quality_number_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database quality numbers, relatively to the requested quality numbers.
    This score is maximal for strictly equal numbers, then gradually decreases with the edition distance between the two strings (number of typos).

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested quality numbers.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database quality numbers embeddings.

    Returns
    -------
    dict[str, float]
        The quality numbers in the database that semantically match one of the requested quality numbers, and their associated score.
    """

    # Iterate over every database and requested attributes
    scores = {}
    for database_attribute in database_attributes_embeddings.keys():
        min_distance = np.inf
        for request_attribute in request_attributes:
            # Compute the edit distance between requested and database attribute (i.e. number of typos) and store the best match
            distance = Levenshtein.distance(
                database_attribute.lower(), request_attribute.lower(), weights=(1, 0, 1))
            min_distance = min(min_distance, distance)
        # Compute the score by an affine transformation so the threshold is at 0 and perfect match is at 1
        if min_distance <= SEMANTIC_SCORE_THRESHOLDS["quality_number"]:
            score = 1 - min_distance / \
                (SEMANTIC_SCORE_THRESHOLDS["quality_number"] + 1)
            scores[database_attribute] = score

    # Last processing step specific to quality numbers: remove every non-exact match if an exact macth is present
    if len(scores) > 0 and max(scores.values()) == 1:
        scores = {k: v for k, v in scores.items() if v == 1}

    return scores


def semantic_materials_matching(request_attributes: List[str], database_attributes_embeddings: Dict[str, List[List[float]]]) -> Dict[str, float]:
    """
    Computes a semantic score for each of the database materials, relatively to the requested materials.
    

    Parameters
    ----------
    request_attributes : list[str]
        The list of requested materials.
    database_attributes_embeddings: dict[str, list[list[float]]]
        The list of database materials embeddings.

    Returns
    -------
    dict[str, float]
        The materials in the database that semantically match one of the requested materials, and their associated score.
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
    
    scores = {}
    for database_attribute in database_attributes_embeddings:
        
        attribute_score = 0
        database_material_dict = material_strings_to_dict(database_attribute)
        
        for request_material_dict in request_material_dicts:
            
            difference = 0
            
            material_comparison = {}
            
            for rm, rp in request_material_dict.items():
                material_comparison[rm] = [rp, 0]
            
            for dm, dp in database_material_dict.items():
                if dm in material_comparison:
                    material_comparison[dm][1] = dp
                else:
                    for material in material_comparison:
                        if material.lower() in dm.lower():
                            if dp is None or material_comparison[material][1] is None:
                                material_comparison[material][1] = None
                            else:
                                material_comparison[material][1] += dp
                            break
                    else:
                        material_comparison[dm] = [0, dp]
                        
            none_count_r = 0
            none_count_d = 0
            not_none_percentage_total_r = 0
            not_none_percentage_total_d = 0
            for rp, dp in material_comparison.values():
                if rp is None:
                    none_count_r += 1
                else:
                    not_none_percentage_total_r += rp
                if dp is None:
                    none_count_d += 1
                else:
                    not_none_percentage_total_d += dp
            if none_count_r > 0:
                none_percentage_r = (100 - min(100, not_none_percentage_total_r)) / none_count_r
            else:
                none_percentage_r = None
            if none_count_d > 0:
                none_percentage_d = (100 - min(100, not_none_percentage_total_d)) / none_count_d
            else:
                none_percentage_d = None
            
            for material, (rp, dp) in material_comparison.items():
                if rp is None:
                    if dp is not None and dp == 0: 
                        difference += none_percentage_r
                elif dp is None:
                    if rp is not None and rp == 0: 
                        difference += none_percentage_d
                        
                else:
                    difference += abs(rp - dp)
            
            attribute_score = max(attribute_score, 1 - difference/100)
        
        if attribute_score >= SEMANTIC_SCORE_THRESHOLDS["materials"]:
            scores[database_attribute] = attribute_score
    
    return scores


def semantic_attribute_matching(
    request_attributes: Dict[str, List[str]],
    database_attributes_embeddings: Dict[str, Dict[str, List[List[float]]]]
) -> Dict[str, Dict[str, float]]:

    # Define the functions for each attribute type here
    semantic_matching_functions = {
        "product_type": semantic_product_type_matching,
        "product_range": semantic_product_range_matching,
        "features": semantic_features_matching,
        "available_colors": semantic_color_matching,
        "certification": semantic_certification_matching,
        "industry_name": semantic_industry_name_matching,
        "customer_segment": semantic_customer_segment_matching,
        "quality_number": semantic_quality_number_matching,
        "materials": semantic_materials_matching,
    }

    # Iterate over every attribute type
    semantic_attribute_scores = {}
    for attribute_type in database_attributes_embeddings.keys():
        if attribute_type in request_attributes:

            # Find which attributes in the database semantically match the requested attributes
            attributes_scores = semantic_matching_functions[attribute_type](
                request_attributes[attribute_type],
                database_attributes_embeddings[attribute_type]
            )

            # Apply attribute type score modifier and store the result
            multiplied_scores = {
                a: score * SEMANTIC_ATTRIBUTE_TYPE_WEIGHTS[attribute_type]
                for a, score in attributes_scores.items()
            }
            semantic_attribute_scores[attribute_type] = multiplied_scores

        else:
            # If the attribute type is not specified in the request, store an empty dictionnary
            semantic_attribute_scores[attribute_type] = {}

    return semantic_attribute_scores
