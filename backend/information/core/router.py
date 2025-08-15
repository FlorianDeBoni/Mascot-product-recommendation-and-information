from typing import List, Dict, Any, Optional, Tuple

from shared.openai_utils import ReroutingToRecommendation, send_chat_completion_structured, load_prompt, load_structures, make_model_with_custom_description


def is_recommendation_request(formatted_history: List[Dict[str, Any]], base_prompt: Optional[str] = None, structures: Optional[Dict] = None) -> Tuple[bool, str]:
    """
    Identifies whether the last user request was about a product recommendation.

    Parameters
    ----------
    formatted_history : List[Dict[str, Any]]
        The list of successive messages in the current conversation,
        with a placeholder base prompt as the "system" message.

    base_prompt : Optional[str]
        The base prompt used for extracting the latest ID from the history.
        
    structures: Optional[Dict]
        The structure descritions be used for the structure output formating

    Returns
    -------
    Tuple[bool, str]
        A tuple containing:
        - A boolean indicating whether the last user request was a product recommendation.
        - A GPT-generated message inviting the user to use the appropriate tool.

    Raises
    ------
    RuntimeError
        If an error occurs during communication with the OpenAI service.
    """

    if base_prompt is None:
        base_prompt = load_prompt("information", "is_recommendation")

    # Insert the "Is recommendation" base prompt at the beginning
    formatted_history[0] = {"role": "system",
                            "content": base_prompt}

    base_structures = load_structures()["information"]["rerouting"]
    keys = list(ReroutingToRecommendation.model_fields.keys())
    new_structures = {}
    for k in range(len(base_structures)):
        if structures[k]["value"] is None:
            new_structures[keys[k]] = base_structures[k]["value"]
        else:
            new_structures[keys[k]] = structures[k]["value"]

    dynamic_model = make_model_with_custom_description(ReroutingToRecommendation, new_structures)

    # Send the request to the GPT model
    response = send_chat_completion_structured(
        formatted_history, dynamic_model)
    return response.type, response.rerouting_message
