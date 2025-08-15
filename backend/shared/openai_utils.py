from openai import AzureOpenAI
from pydantic import BaseModel, Field, create_model
from enum import Enum
from typing import List, Dict, Generator, Any, get_type_hints
from pathlib import Path
from decouple import config
import json

# Define OpenAI parameters
AZURE_ENDPOINT = config("AZURE_ENDPOINT")
AZURE_API_VERSION = config("AZURE_API_VERSION")
GPT_COMPLETION_MODEL = config("GPT_COMPLETION_MODEL")


# Set up OpenAI client
CHI_azure_key = config("AZURE_OPENAI_KEY")
client = AzureOpenAI(
    azure_endpoint=AZURE_ENDPOINT,
    api_version=AZURE_API_VERSION,
    api_key=CHI_azure_key
)


def send_chat_completion_basic(history: List[Dict[str, Any]], model: str = GPT_COMPLETION_MODEL, temp: float = 0.3) -> str:
    """
    Sends a chat request to an OpenAI model and retrieves the response.

    Parameters
    ----------
    history : List[Dict[str, Any]]
        The history to send to the OpenAI model for completion.
    model : str, optional
        The model to use for generating the response.
    temp : float, optional
        Controls the randomness of the response. Defaults to 0.3.

    Returns
    -------
    str
        The content of the generated response from the OpenAI model.

    Raises
    ------
    RuntimeError
        If the response does not contain valid choices or there is an error
        communicating with the OpenAI service.
    """

    # Send request to OpenAI
    response = client.chat.completions.create(
        model=model,
        messages=history,
        temperature=temp,
        timeout=15,
        n=1,
    )

    # Extract request
    if response.choices:
        return response.choices[0].message.content
    else:
        raise RuntimeError("An error has occurred with OpenAI communication")


def send_chat_completion_structured(history: List[Dict[str, Any]], structure: object, model: str = GPT_COMPLETION_MODEL, temp: float = 0.3) -> object:
    """
    Sends a chat request to an OpenAI model and retrieves the response.

    Parameters
    ----------
    history : List[Dict[str, Any]]
        The history to send to the OpenAI model for completion.
    structure : object
        The structure to use for parsing the response.
    model : str, optional
        The model to use for generating the response.
    temp : float, optional
        Controls the randomness of the response. Defaults to 0.3.

    Returns
    -------
    str
        The content of the generated response from the OpenAI model.
    """
    response = client.beta.chat.completions.parse(
        model=model,
        messages=history,
        temperature=temp,
        n=1,
        response_format=structure
    )
    res = response.choices[0].message.parsed
    return res


def send_chat_completion_stream(history: List[Dict[str, Any]], model: str = GPT_COMPLETION_MODEL) -> Generator[str, None, None]:
    """ 
    Sends a chat request to an OpenAI model and retrieves the response in a streaming manner.

    The function returns a generator that yields pieces of the response as they are received from the OpenAI API.

    Parameters
    ----------
    history : List[Dict[str, Any]]
        The list of successive messages in the current conversation, with the appropriate base prompt for the required task as the "system" message.
    model : str, optional
        The model to use for generating the response.

    Yields
    -------
    Generator[str, None, None]
        A generator that yields each chunk of the response text as it is streamed from the OpenAI service.
    """

    # Send request to OpenAI
    response = client.chat.completions.create(
        model=model,
        messages=history,
        temperature=0.3,
        timeout=15,
        stream=True
    )

    # Extract response
    for chunk in response:
        if chunk.choices != [] and chunk.choices[0].delta.content is not None:
            yield (chunk.choices[0].delta.content)


def send_chat_completion_search_stream(history: List[Dict[str, Any]], model: str = "gpt-4o-search-preview") -> Generator[str, None, None]:
    """ 
    Sends a chat request to an OpenAI model and retrieves the response in a streaming manner.

    The function returns a generator that yields pieces of the response as they are received from the OpenAI API.

    Parameters
    ----------
    history : List[Dict[str, Any]]
        The list of successive messages in the current conversation, with the appropriate base prompt for the required task as the "system" message.
    model : str, optional
        The model to use for generating the response.

    Yields
    -------
    Generator[str, None, None]
        A generator that yields each chunk of the response text as it is streamed from the OpenAI service.
    """
    # Example usage of the client with gpt-4o-search-preview model
    response = client.chat.completions.create(
        model=model,
        messages=history,
        stream=True,
        temperature=0.3,
        timeout=15
    )

    # Extract response
    for chunk in response:
        if chunk.choices != [] and chunk.choices[0].delta.content is not None:
            yield (chunk.choices[0].delta.content)


# Enum for types of requests
class request_type(str, Enum):
    unrelated = "unrelated"
    information = "information"
    recommendation = "recommendation"

class ExtractedKeywords(BaseModel):
    keywords: List[str] = Field(
        default=[],
        description="A list of extracted keywords from the request. Leave empty if no keywords are found."
    )

# OpenAI schema for the product information router


class ReroutingToRecommendation(BaseModel):
    type: request_type = Field(
        description="The identified request type",
        default=request_type.unrelated
    )
    rerouting_message: str = Field(
        default="Something went wrong, please precise a product ID in your request.",
        description="The message to show to the user. Leave empty if the request type is \"information\"."
    )

# OpenAI schema for the product recommendation router


class ReroutingToInformation(BaseModel):
    type: request_type = Field(
        default=request_type.unrelated,
        description="The identified request type"
    )
    rerouting_message: str = Field(
        default="Something went wrong, please precise a product recommendation in your request.",
        description="The message to show to the user. Leave empty if the request type is \"recommendation\"."
    )

# OpenAI schema for product ID extraction


class ExtractedIds(BaseModel):
    ids: List[str] = Field(
        default=[],
        description="A list of extracted product IDs from the request. Leave empty if no IDs are found."
    )

# Helper function to load GPT base prompts


def load_prompt(dir, name):
    prompt_dir = Path(__file__).parent / "GPT prompts" / dir
    with open(prompt_dir / f"{name}.md", encoding="utf-8") as f:
        return f.read()

def load_structures():
    structures_dir = Path(__file__).parent
    with open(structures_dir / "openai_structures.json", encoding="utf-8") as f:
        return json.load(f)

def make_model_with_custom_description(base_model: type[BaseModel], field_descriptions: dict[str, str]) -> type[BaseModel]:
    fields = {}
    type_hints = get_type_hints(base_model)
    
    for field_name, field_type in type_hints.items():
        orig_field = base_model.model_fields[field_name]
        description = field_descriptions.get(field_name, orig_field.description)
        fields[field_name] = (field_type, Field(default=orig_field.default, description=description))

    return create_model(f"Dynamic{base_model.__name__}", **fields)