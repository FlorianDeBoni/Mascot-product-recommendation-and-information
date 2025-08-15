from typing import List, Dict, Any, Tuple

from shared.openai_utils import ReroutingToInformation, send_chat_completion_structured, load_prompt, load_structures, make_model_with_custom_description


def is_information_request(formatted_history: List[Dict[str, Any]], base_prompt: str, structures: List[str]) -> Tuple[bool, str]:
    """
    Identifies whether the last user request was a product information query.

    Parameters
    ----------
    formatted_history : List[Dict[str, Any]]
        The list of successive messages in the current conversation,
        with a placeholder base prompt as the "system" message.

    base_prompt : str
        The base prompt used for the request type.
        
    structures : List[str]
        The list of structures fields descriptions

    Returns
    -------
    Tuple[bool, str]
        A tuple containing:
        - A boolean indicating whether the last user request was a product information query.
        - A GPT-generated message inviting the user to use the appropriate tool.

    Raises
    ------
    RuntimeError
        If an error occurs during communication with the OpenAI service.
    """

    if len(base_prompt)==0:
        base_prompt = load_prompt("recommendation", "is_information_request")
    
    structures_description = {
        "type": structures[0],
        "rerouting_message": structures[1],
    } 
    
    structure_base = load_structures()["recommendation"]["rerouting"]
    i = 0
    for structure in structures_description:
        if len(structures_description[structure])==0:
            structures_description[structure] = structure_base[i]["value"]
        i += 1

    # Insert the "Is recommendation" base prompt at the beginning
    formatted_history[0] = {"role": "system",
                            "content": base_prompt}

    DynamicReroutingToInformation = make_model_with_custom_description(ReroutingToInformation, structures_description)

    # Send the request to the GPT model
    response = send_chat_completion_structured(
        formatted_history, DynamicReroutingToInformation)
    return response.type, response.rerouting_message
