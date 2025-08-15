# Product Recommendation Tool

# 1. Overview
The **Product Recommendation Tool** provides an interactive interface to help users find the best-matching products from the Mascot database based on a natural-language request. Users enter a recommendation query describing what product they need, and the system automatically extracts relevant criteria, matches them against database entries, ranks results, and displays the top products. Optionally, users can refine extracted attributes and even generate a customer-response email directly within the interface.


# 2. File structure

The `core` folder of the Product Recommendation tool includes:
- This `README.md`
- Database-related files:
   - `raw_database.xlsx`: Excel file containing all information about every product
   - `reformat_database.py`: Python script to transform the raw database Excel file into a tractable json format
   - `attributes_per_product.json`: The database of products in json format, usable by our algorithm
   - `product_attributes_aggregated.json`: A json file containing every currently supported product attribute
   - `product_attributes_embedder.py`: A Python script that embeds all attributes in a semantic space
   - `product_attributes_embeddings_miniLM.json`: A json file storing every attribute embedding
- Request-processing Python scripts:
   - `router.py`: Handles cases where the request is not a product recommendation request
   - `attribute_matching.py`: Handles the logic of attribute scoring, relatively to the request
   - `attribute_matching_functions_exact.py`: Stores functions computing the priority score of every attribute 
   - `attribute_matching_functions_semantic.py`: Stores functions computing the semantic score of every attribute
   - `product_matching.py`: Handles the logic of product scoring and ranking
   - `frontend_interface.py`: Bundles all previous scripts in functions callable by the frontend
   

# 3. The database

The current database that we use is stored in the Excel file `raw_database.xlsx` and contains 40130 products, with 96 attribute columns. It does not contain duplicates, but we grouped products by their Product-Quality Number later on, to increase the efficiency of product lookup and retrieval.

The Python script `reformat_database.py` converts the raw database into json files that are usable by downstream algorithms. In practice, it:
- Loads the raw database
- Groups the products by their Product-Quality Number.
- Stores selected information from products into dictionaries {attribute: value(s)}. The selected information correspond to the search criteria of the tool:
   - Product type: The actual type of product described (e.g., pants, shirts, shoes).
   - Available colors: The product's color.
   - Product range: A classification defined by Mascot (always written in all caps).
   - Certifications: The product's certification codes (related to safety, physical properties, etc.).
   - Features: Unique or notable features of the product.
   - Industry name: The intended workplace environment for the product.
   - Customer segment: For who the product is designed (age, gender, profession).
   - Quality number: A number indicating the type of materials making this product.
   - Materials: The exact material mix in the product composition. 
- Stores the product dictionaries into a large database dictionary
- Saves the database under `attributes_per_product.json`
- Then, it looks again in the raw database, to find all possible values for a given attribute
- Every unique value is stored in a dictionary {attribute: list of unique values}
- Saves all these unique values under `product_attributes_aggregated.json`

Once the database has been reformated, the attribute values must be embedded to be later used by the semantic matching process. To do so, we used the MiniLM embedder, in `product_attributes_embedder.py`. The result is `product_attributes_embeddings_miniLM.json`, a json file containing the embeddings of all products found in `product_attributes_aggregated.json`, in the same order.


# 4. Request processing
## 4.1. General informations

When the user submits a query, it is processed via a number of elementary steps, to produce adequate product recommendations.
First, the request is parsed by a GPT call to figure out whether it is indeed a recommendation request. Then, another GPT call aims to understand what the user wants. Then, for each attribute requested by the user, the database attributes are compared, first as an "exact" matching step, then a "semantic" matching step. Finally, the database products that include the most relevant attributes are selected and shown to the user.

As a reminder, the current version of the Product Recommendation Tool can parse the following **attribute types** from the user request:
   - Product type: The actual type of product described (e.g., pants, shirts, shoes).
   - Available colors: The product's color.
   - Product range: A classification defined by Mascot (always written in all caps).
   - Certifications: The product's certification codes (related to safety, physical properties, etc.).
   - Features: Unique or notable features of the product.
   - Industry name: The intended workplace environment for the product.
   - Customer segment: For who the product is designed (age, gender, profession).
   - Quality number: A number indicating the type of materials making this product.
   - Materials: The exact material mix in the product composition. 

## 4.2. Request translation and routing

The first processing step of the pipeline is to translate the request from Danish to English, if it applies.

Then, a GPT call is made to ensure that the request is a product recommendation request. If not, the router may redirect the user to the **Product Information Tool** or fall back to a default system.

> The translation prompt and router prompt can be found under under `backend/shared/GPT prompts/recommendation/translation.md` and `backend/shared/GPT prompts/recommendation/is_information_request.md`


## 4.3. Keyword extraction

For each attribute type, a GPT call is made to select which (if any) words in the request correspond to this attribute type.

Example: The user asks to find "green waterproof jackets for plumber women with EN343, made of 90% elastane and 10% polyester". The keyword extraction step will yield the following results:
   - Product type keywords: ["jacket"]
   - Available colors keywords: ["green"]
   - Product range keywords: None
   - Certifications keywords: ["EN343"]
   - Features keywords: ["Waterproof", "Women"]
   - Industry name keywords: ["Craftsmen and light building"]
   - Customer segment keywords: ["plumber", "women"]
   - Quality number keywords: None.
   - Materials keyword: ["90% elastane/10% polyester"]. 

> All the keyword extraction prompts can be found under `backend/shared/GPT prompts/recommendation/<attribute_type>.md`


## 4.4. Attribute matching

The next step is to rank every database attribute in relation with the user request to later return the most relevant products. This is done in two parallel processing steps:
- An "exact" matching step, where only the database attribues that match very closely the request attributes are selected. This is a binary operation, meaning that each attribute is either selected or discarded, with no in-between. Apart from true exact matches, semantically-identical attributes (e.g. "Ladies fit" / "For Women"), inclusions (e.g. a "winter acket" is a specific type of "jacket") or results of shortcutting attributes in the request (e.g. "EN343" instead of "EN ISO 343") will be included. See the dedicated paragraph for details.
- A "semantic" matching step, where each database attribute is scored on a continuous scale based on their semantic similarity with the request attributes. See the dedicated paragraph for details.

As a result, each attribute is either selected by the exact matching step or not (we say that it has a **priority score** of 0 or 1), and has a continuous semantic similarity score (higher than 0, but the upper bound varies between attribute types).


### 4.4.1. Exact matching

Depending on the attribute type, the logic behind the exact matching step varies.

- Product type: Every database product type containing one of the requested product types will be selected. E.g.: "winter jacket" will be selected if "jacket" is in the query.
- Available colors: Every database color(s) containing one of the requested colors will be selected. E.g.: "navy/light grey"" will be selected if "grey" is in the query.
- Product range: Every database product range containing one of the requested product ranges will be selected. E.g.: "ACCELERATE SAFE" will be selected if "ACCELERATE" is in the query.
- Certifications: The query (e.g. "EN ISO20471") is split in words and groups of letters/digits (in this case the split is "EN", "ISO", and "20471"). Then we select the database attributes that contain the request, in a large sense to make it intuitive. For instance, "EN ISO 20471 - class 3" would be selected if any of these were in the request: "EN 20471", "ISO 20471", "20471 - 3", etc.
- Features: Apart from exact matches, some duplicates in the database have been grouped (for women's wear, waterproof clothes, windproof, and water-repellent). E.g.: "Ladies fit" will be selected if "women" is in the query.
- Industry name: Only exact matches are selected here, since there are only 8 industry names and GPT can extract it in the previous step.
- Customer segment: Apart from exact matches, some customer segments have been explicited ("man" -> "Men", "lady" -> "Women", "child" -> "Children" and "plumber" -> "Plumber"/"Plumber (outdoors)"). If there are contradictory keywords (e.g. "men" and "women"), then they cancel each other.
- Quality number: Only exact matches are selected here.
- Materials: Selects all database attributes that contain at least the requested materials. If percentages are specified, then it only selects database attributes that feature the exact requested percentage.

Each selected attribute receives a **priority score** of 1. The others stay at 0.


### 4.4.2. Semantic matching

Depending on the attribute type, the logic behind the semantic matching step varies.

- Product type: 
   1. Compute the cosine similarity between the database and request embeddings
   2. Slightly penalize the database attributes that have more/less words than the requested attribute (to make "jacket" match "jacket" more than "winter jacket" for instance)
   3. Rescale all scores between 0 and 10.
   4. Return only attributes with a score higher than 5.
- Available colors:
   1. Compute the cosine similarity between the database and request embeddings
   2. Rescale all scores between 0 and 1.
   3. Return only attributes with a score higher than 0.5.
- Product range:
   Since product range names are inherently exact and have no similarity with each other that is not captured by the previous step, we decided to use this semantic matching to capture typos in the request: 
   1. Compute the Levenshtein distance (editing distance) between each request and database attributes.
   2. Return only attributes with a distance lower or equal to a 3, with a unique score of 5 (no ranking).
   E.g.: "ACCELERATE" would be selected here with a score of 5 if "AXCELERAT" is in the request (Levenshtein distance = 2).
- Certifications:
   0. If some certifications have been selected in the exact matching step, avoid the semantic matching and return nothing.
   1. Compute the Levenshtein distance (editing distance) between each request and database attributes.
   2. Compute a score with this formula: score = 1 - (distance/5)
   3. Return only attributes with a score higher than zero.
- Features:
   1. Compute the cosine similarity between the database and request embeddings
   2. Rescale all scores between 0 and 3.
   3. Return only attributes with a score higher than 1.5.
- Industry name:
   1. Compute the cosine similarity between the database and request embeddings
   2. Rescale all scores between 0 and 1.
   3. Return only attributes with a score higher than 0.5.
- Customer segment:
   1. Compute the cosine similarity between the database and request embeddings
   2. Rescale all scores between 0 and 1.
   3. Return only attributes with a score higher than 0.5.
- Quality number:
   0. If a quality number has been selected in the exact matching step, avoid the semantic matching and return nothing.
   1. Compute the Levenshtein distance (editing distance) between each request and database attributes.
   2. Return only attributes with a Levenshtein distance equal to 1 (1 typo away from the requested number).
- Materials:
   1. For a pair of requested materials and database materials (for which we want to compute the similarity), build triplets of the form (material, requested percentage, database percentage). Requested/database percentage can be None (no quantity specified) or a number between 0 and 100 (often 0, for materials not in the database/requested mix).
   2. The requested/database attributes can be an arbitrary mix of materials with or without percentages associated. First we compute the percentage associated to a material with no specified percentage (e.g. "elastane/60% polyester" -> The "None percentage" is 40%. "elastane/polyamide/30% polyester" -> The "None percentage" is 35%).
   3. For each triplet, compute a dissimiarity score:
      - If both percentages are None, dissimilarity is 0.
      - If both percentages are specified, dissimilarity is the absolute difference of percentages.
      - If one of the percentage is None and not the other, dissimilarity is the absolute difference between the specified quantity and the "None percentage" computed just before.
   4. The similarity score for the pair is computed as 100 - dissimilarity
   5. Return each database material mix that has a similarity score with at least one pair higher than 50.

> N.B.: The upper bounds for rescaling, and the threshold for selection can be tweaked in the header of the script `attribute_matching_functions_semantic.py`

> N.B.: Manual attribute additions on the user interface can be performed after this step, and will be included as "exact matches" for the product matching step below.

## 4.5. Product matching

Once each attribute has been given a priority score and a semantic score, we can start scoring and ranking the products.

### 4.5.1. Product scores per attribute type

The attribute types are not all equivalent, as a single physical product only has one product type, one color, one product range, and one industy name; but can have multiple features, certifications, or customer segments. This must be taken into account when scoring products.

Therefore, the first step of scoring a product is to compute the priority and semantic scores of each attribute type, separately. For each Product-Quality (PQ) group, we compute:
- Product type, Product range, Industy name, Quality number, and Materials priority and semantic scores: the value of the PQ's attribute (1 product type / product range / industry name... per PQ means there is no real "computation" to do here).
- Available colors: There are multiple colors per PQ, but ultimately a physical product only has one color. The PQ priority/semantic scores for Available colors are computed as the maximum priority/semantic scores of the PQ's available colors.
- Certfications, Features, Customer segment: Each physical product has multiple of these attributes, so we compute the PQ's priority/semantic scores for these attribute types as the sum of priority/semantic scores of each attribute in the attribute type.

Example: A jacket has 3 certifications and 4 available colors. The certification attributes' semantic scores are 0.2, 0.6 and 0.8. The color attributes' semantic scores are 0.78, 0.56, 0.94 and 0.61. The jacket's certifications semantic score will be 0.2+0.6+0.8=1.6, and the jacket's colors semantic score will be max(0.78, 0.56, 0.94 and 0.61) = 0.94.


### 4.5.2. Total product scores

Once the priority and semantic scores have been computed for a product for each attribute type separately, we can compute the total priority/semantic scores of the product, as the sum over each attribute type.

Example: A polo shirt with priority scores of 100 (Product type), 1 (Available colors), 0 (Product range), 2 (Certifications), 9 (Features), 0 (Industry name), 6 (Customer segment), 100 (Quality Number) and 0 (Materials) will have a total priority score of 100+1+0+2+9+0+6+100+0=218.


### 4.5.3. Product ranking

After computing the priority and semantic scores for every product, we have to rank them. This is done in two steps:

1. Sort products into "priority buckets" based on their priority score, which roughly orders them by relevance to the request. This is pertinent because the priority scores are discrete integers, simply summing the exact match scores per attribute.
2. Within each priority bucket, sort the products based on their semantic scores. This tie-breaking step ensures a smooth ranking of every product.

This process ensures that the top products are the ones featuring the most "exact attribute matches", and are most pertinent based on semantic matches.


## 4.6. Email generation

Finally, an option is given to the user to generate a reply email to the original query via a GPT call, while including the top products found by the algorithm.

> The prompt for email generation can be found under under `backend/shared/GPT prompts/recommendation/answer_request.md`


# 5. How to maintain and expand

This tool can easily be maintained, by regularly updating the `raw_database.xlsx` file and running the `reformat_database.py` and `product_attributes_embedder.py` Python scripts.

Technically, it is possible to expand it by adding new attribute types to refine the search, but this includes more work. At the very least, the following changes must be made:
- Adding the new attribute type to global variables in every Python script. 
- Extracting it from the raw database into `attributes_per_product.json`, `product_attributes_aggregated.json` and `product_attributes_embeddings_miniLM.json`.
- Writing a GPT prompt for keyword extraction.
- Adding relevant functions in `attribute_matching_functions_exact.py` and `attribute_matching_functions_semantic.py`.
- Adding the product scores computation method for this attribute type.
- Updating all the frontend (not addressed here).