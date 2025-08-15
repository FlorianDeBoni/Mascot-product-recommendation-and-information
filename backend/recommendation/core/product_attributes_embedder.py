import json
from tqdm import tqdm
import pathlib
import concurrent.futures
from typing import List
from sentence_transformers import SentenceTransformer


# Set parallelization parameters
N_THREADS = 12

# Initialize embedding model
embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')


def get_text_embeddings(text: str, bar: tqdm) -> List[float]:
    """
    Embeds the attribute value to prepare them for cosine similarity computing.

    Parameters
    ----------
    text : str
        The text to embed.
    bar : tqdm
        A progress bar that will be updated for each call to this function.

    Returns
    -------
    list[float]
        An embedding represented as 128 floating-point numbers.

    Raises
    ------
    RuntimeError
        If embedding generation fails after 10 attempts.
    """

    # Set up a fail counter, so we can assess when to stop retrying sending requests to OpenAI
    failed_count = 0

    # While True + try/except + break/raise scheme to retry requests up to 10 times
    while True:
        try:
            # Generate embedding for the text
            embedding = embedding_model.encode(text).tolist()
            break

        # If the call to the embedder has failed, try again up to 10 times
        except Exception as e:
            failed_count += 1
            if failed_count < 10:
                print(f"An error has occurred: {e}\nRetrying...")
            else:
                raise RuntimeError(
                    f"Failed too many requests. Last exception: {e}")

    # Update progress bar and return output
    bar.update()
    return embedding


def main():
    """
    Main function to generate and save embeddings for product attributes.

    Loads product attributes from a JSON file, generates embeddings for each attribute using a parallel processing approach,
    and saves the embeddings to a new JSON file.
    """

    # Load product attributes file
    product_attributes_file = pathlib.Path(
        __file__).parent / "product_attributes_aggregated.json"
    product_attributes = json.load(open(product_attributes_file))

    # Iterate over each attribute type
    attribute_embeddings = {}
    for attribute_type in tqdm(product_attributes):

        # Get all possible attribute values
        texts = product_attributes[attribute_type]

        # Parallel processing scheme to reduce processing time. Only the embedding step is parallelized
        bar = tqdm(total=len(texts), leave=False)
        with concurrent.futures.ThreadPoolExecutor(max_workers=N_THREADS) as executor:
            embeddings = executor.map(
                lambda x: get_text_embeddings(x, bar), texts)
        bar.close()

        # Store the embedding in a dict
        attribute_embeddings[attribute_type] = dict(zip(texts, embeddings))

    # Save the dict in a JSON file
    save_file = product_attributes_file.parent / \
        "product_attributes_embeddings_MiniLM.json"
    with open(save_file, "w") as f:
        json.dump(attribute_embeddings, f)


if __name__ == "__main__":
    main()
