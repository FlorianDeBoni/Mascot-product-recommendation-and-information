from enum import Enum
from pydantic import create_model, Field
from typing import Any, Dict, List, Type
import re
from shared.openai_utils import send_chat_completion_structured
from shared.concurrent_utils import executor
from shared.openai_utils import load_prompt, load_structures


def create_enum(name: str, values: list[str]) -> Type[Enum]:
    def sanitize(value: str) -> str:
        value = re.sub(r'\W+', '_', value)
        value = re.sub(r'^(\d)', r'_\1', value)
        return value.upper()

    enum_dict = {}
    used_names = set()
    for v in values:
        enum_name = sanitize(v)
        suffix = 1
        original_name = enum_name
        while enum_name in used_names:
            suffix += 1
            enum_name = f"{original_name}_{suffix}"
        used_names.add(enum_name)
        enum_dict[enum_name] = v

    return Enum(name, enum_dict)


def unit_step_filter(attribute_name:str, attribute_matches:List[Dict[str, Any]], message:str, prompt:str, structure:str)->List[Dict[str, Any]]:
    """
    Perform the rag-like filtering step for a unique attribute type.

    Parameters
    ----------
        attribute_name : str
            The actual attribute type considered.
        attribute_matches : List[Dict[str, Any]]
            The list of JSON like object representing the matches found during the attribute matching step.
        message: str
            The user input containing the extracted keywords, used as a context.
        prompt : str
            The base prompt to use for the filter step
        structure : str
            The base structure description string for the structured output

    Returns:
    ---------
        List[Dict[str, Any]]
            The list of JSON like object representing the matches considered as relevant only.
    """
    keywords = [elt['value'] for elt in attribute_matches]
    keywords_string = "".join(f"- {k}\n" for k in keywords)

    if len(prompt)==0:
        PROMPT_TEMPLATE = load_prompt("recommendation", "filter_in_context")
    else:
        PROMPT_TEMPLATE = prompt
    prompt_template_parsed = (
        PROMPT_TEMPLATE
        .replace("{attribute_name}", attribute_name)
        .replace("{keywords_string}", keywords_string)
        .replace("{message}", message)
    )
    if len(keywords) > 0:
        enum_class = create_enum(f"{attribute_name}Enum", keywords)
        if len(structure)==0:
            structure = load_structures()["recommendation"]["Filter"][0]["value"]
        structure = structure.replace("{attribute_name}", attribute_name)
        model_class = create_model(
            'FilterModel',
            keywords=(List[enum_class], Field(default=[],
                                              description=structure))
        )
        filtered_enum_values = send_chat_completion_structured(
            history=[{"role": "user", "content": prompt_template_parsed}],
            structure=model_class,
        ).keywords

        filtered = [f.value if hasattr(
            f, "value") else f for f in filtered_enum_values]

    else:
        filtered = []
    return [match for match in attribute_matches if match['value'] in filtered]


def filter_step(elements: Dict[str, List[Dict[str, Any]]], message: str, prompt: str, structure: str)->Dict[str, List[Dict[str, Any]]]:
    """
    Perform the rag-like filtering step to remove unrelevant database entries obtained during the attribute matching step.

    Parameters
    ----------
        elements : Dict[str, List[Dict[str, Any]]]
            The JSON like object representing the extracted keywords sorted by attribute type
        message : str
            The user input containing the extracted keywords, used as a context
        prompt : str
            The base prompt to use for the filter step
        structure : str
            The base structure description string for the structured output

    Returns:
    ---------
        Dict[str, List[Dict[str, Any]]]
            The JSON like object given as argument filtered to leave only the relevant entries. 
    """
    inputs = [(key, value, message, prompt, structure) for key, value in elements.items()]
    futures = [executor.submit(unit_step_filter, *args)
               for args in inputs]
    results = [future.result() for future in futures]
    res = {key: value for key, value in zip(elements.keys(), results)}
    return res
