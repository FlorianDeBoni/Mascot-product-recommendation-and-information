import json
import copy
from pathlib import Path
from typing import List, Dict, Optional, Generator, Any

from shared.openai_utils import ExtractedIds, send_chat_completion_stream, send_chat_completion_structured, load_prompt, load_structures, make_model_with_custom_description


# Load the database of products
DATABASE_FILE = Path(__file__).parent / "product_database.json"
database = json.load(open(DATABASE_FILE))


def identify_product_id(formatted_history: List[Dict[str, Any]], base_prompt: Optional[str] = None, structure: Optional[str] = None) -> List[str]:
    """
    Identifies the product ID(s) for which the user requested information.

    Parameters
    ----------
    message_history : List[Dict[str, Any]]
        The list of successive messages in the current conversation,
        with a placeholder base prompt as the "system" message.

    base_prompt : Optional[str]
        The base prompt for extracting the latest id from the history.
        
    base_prompt : Optional[str]
        The structure description string for the output.

    Returns
    -------
    list[str]
        The product ID(s) for which the user requested information.
        If no relevant product ID is found, the list is empty.

    Raises
    ------
    RuntimeError
        If an error occurs during communication with the OpenAI service.
    """

    if base_prompt is None:
        base_prompt = load_prompt("information", "id_extraction")

    base_structure = load_structures()["information"]["extractingID"][0]
    if structure is None:
        structure = base_structure["value"]

    custom_description = {
        base_structure["title"].lower(): structure
    }
    dynamic_class = make_model_with_custom_description(ExtractedIds, custom_description)

    # Insert the "ID extraction" base prompt at the beginning
    formatted_history[0] = {"role": "system",
                            "content": base_prompt}
 
    # Send the request to the GPT model
    response = send_chat_completion_structured(formatted_history, dynamic_class)
    return response.ids


def reply_from_no_product_id(formatted_history: List[Dict[str, Any]]) -> Generator[str, None, None]:
    """
    Generates a reply to the user if no product IDs were mentionned.

    Parameters
    ----------
    message_history : List[Dict[str, Any]]
        The list of successive messages in the current conversation,
        with a placeholder base prompt as the "system" message.

    Yields
    -------
    str
       An answer to the user asking for clarification on which product they request information on. 

    Raises
    ------
    RuntimeError
        If an error occurs during communication with the OpenAI service.
    """

    # Insert the "no ID" base prompt at the beginning
    base_prompt = load_prompt("information", "no_id")
    formatted_history[0] = {"role": "system", "content": base_prompt}

    # Send the request to the GPT model
    yield from send_chat_completion_stream(formatted_history)


def check_id_format(requested_product_id: str) -> bool:
    """
    Checks if the product id requested by the user is valid.

    Parameters
    ----------
    requested_product_id : str
        The product id requested by the user.

    Returns
    -------
    bool
       Whether the extracted product id is valid or not.
    """

    # Handle edge cases
    if len(requested_product_id) < 2:
        return False

    # First character is either a number or a F (for footwear products)
    first_character_correct = requested_product_id[0].isdigit(
    ) or requested_product_id[0] == "F"

    # Subsequent characters are either numbers or dashes
    subsequent_characters_correct = all(
        c.isdigit() or c == '-' for c in requested_product_id[1:])

    # Stop here if some characters are invalid
    if not (first_character_correct and subsequent_characters_correct):
        return False

    # Check number of splits (between 1 and 3) and split lengths (5 then 3 then between 2 and 5)
    splits = requested_product_id.split("-")

    # First split
    if len(splits[0]) != 5:
        return False
    elif len(splits) == 1:
        return True

    # Second split
    if len(splits[1]) != 3:
        return False
    elif len(splits) == 2:
        return True

    # Third split
    if len(splits[2]) not in [2, 3, 4, 5]:
        return False
    elif len(splits) == 3:
        return True

    # Too many splits
    return False


def reply_from_invalid_product_id(formatted_history: List[Dict[str, Any]]) -> Generator[str, None, None]:
    """
    Generates a reply to the user if the extracted product ID is not in the correct format.

    Parameters
    ----------
    message_history : List[Dict[str, Any]]
        The list of successive messages in the current conversation,
        with a placeholder base prompt as the "system" message.

    Yields
    -------
    str
       An answer to the user informing the product ID is not in the correct format.

    Raises
    ------
    RuntimeError
        If an error occurs during communication with the OpenAI service.
    """

    # Insert the "invalid ID" base prompt at the beginning
    base_prompt = load_prompt("information", "invalid_id")
    formatted_history[0] = {"role": "system", "content": base_prompt}

    # Send the request to the GPT model
    yield from send_chat_completion_stream(formatted_history)


def get_product_info(product_id: str) -> Dict[str, Any]:
    """
    Fetches all information regarding the product(s) requested by the user.

    Parameters
    ----------
    product_id : str
        The product id requested by the user.

    Returns
    -------
    dict[str, any]
       The relevant information for the requested product(s).
    """

    # The number of splits corresponds to the level of granularity of the user request
    splits = product_id.split("-")

    # Fetch the first level of granularity (multiple products) and return an empty dict if nothing is found
    P_id = splits[0]
    if P_id not in database:
        return {}
    P_info = copy.deepcopy(database)[splits[0]]

    # If the user requested the first level of granularity, return the whole range of products
    if len(splits) == 1:
        return {P_id: P_info}

    # Fetch the second level of granularity (one product, all colors) and return an empty dict if nothing is found
    PQ_id = "-".join(splits[:2])
    if PQ_id not in P_info:
        return {}
    PQ_info = P_info[PQ_id]

    # If the user requested the second level of granularity, return the product information
    if len(splits) == 2:
        return {PQ_id: PQ_info}

    # Fetch the third and last level of granularity (one product, one color, all sizes) and return an empty dict if nothing is found
    colors = PQ_info["Colors"]
    dimensions = PQ_info["Dimensions"]
    if product_id not in colors:
        return {}

    # Reformat the output to keep only the information relevant to this specific color and return it
    PQ_info["Colors"] = colors[product_id]
    PQ_info["Dimensions"] = dimensions[product_id]

    return {product_id: PQ_info}


def reply_from_product_id_not_found(formatted_history: List[Dict[str, Any]]) -> Generator[str, None, None]:
    """
    Generates a reply to the user if the extracted product ID is not in the database.

    Parameters
    ----------
    message_history : List[Dict[str, Any]]
        The list of successive messages in the current conversation,
        with a placeholder base prompt as the "system" message.

    Yields
    -------
    str
       An answer to the user informing the product was not found.

    Raises
    ------
    RuntimeError
        If an error occurs during communication with the OpenAI service.
    """

    # Insert the "ID not found" base prompt at the beginning
    base_prompt = load_prompt("information", "id_not_found")
    formatted_history[0] = {"role": "system", "content": base_prompt}

    # Send the request to the GPT model
    yield from send_chat_completion_stream(formatted_history)


def answer_user_query(formatted_history: List[Dict[str, Any]], products_information: Dict[str, Any], base_prompt: Optional[str] = None) -> Generator[str, None, None]:
    """
    Generates a reply to the user based on their query and the product info.

    Parameters
    ----------
    message_history : List[Dict[str, Any]]
        The list of successive messages in the current conversation,
        with a placeholder base prompt as the "system" message.
    product_info : Dict[str, Any]
        The informations related to the queried product(s). Extracted from the database.
    base_prompt : Optional[str]
        The base prompt for extracting the latest id from the history.

    Yields
    -------
    str
       A reply to the user answering their query.

    Raises
    ------
    RuntimeError
        If an error occurs during communication with the OpenAI service.
    """

    if base_prompt is None:
        base_prompt = load_prompt("information", "answer_request")

    # Insert the "ID not found" base prompt at the beginning
    formatted_history[0] = {"role": "system", "content": base_prompt}

    # Convert the product info to a string and insert it as the first message in the conversation
    products_info_str = f"```json\n{json.dumps(products_information, indent=2)}\n```"
    formatted_history.append({"role": "user", "content": f"Here are the products informations:\n{products_info_str}\nThe user may have misentered the IDs in the question they asked. The IDS in the above informations may have been corrected, therefore ALWAYS assume those new IDS as the corrected ones AND in the same order."})
    # Send the request to the GPT model
    yield from send_chat_completion_stream(formatted_history)
