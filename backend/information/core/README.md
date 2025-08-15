# Product Information Tool

# 1. Overview
The **Product Information Tool** provides an interactive interface to help users find specific information about a given product from the Mascot database based on a natural-language request. Users chat with and AI agent about a specific product they want to gt more information on, and the system automatically finds the requested product, extracts relevant pieces of informations, and answers the user request with a friendly message. Users can also use this tool to look up multiple product as once. The system will fetch all of the requested products' information and answer the user request appropriately. 


# 2. File structure

The `core` folder of the Product Information tool includes:
- This `README.md`
- Database-related files:
   - `raw_database.xlsx`: Excel file containing all information about every product
   - `reformat_database.py`: Python script to transform the raw database Excel file into a tractable json format
   - `product_database.json`: The database of products in json format, usable by our algorithm
- Request-processing Python scripts:
   - `router.py`: Handles cases where the request is not a product information request
   - `product_information_functions.py`: Compiles all the request-processing functions
   - `frontend_interface.py`: Bundles all previous scripts in functions callable by the frontend
   

# 3. The database

The current database that we use is stored in the Excel file `raw_database.xlsx` and contains 40130 products, with 96 attribute columns. We only use a subset of the 96 columns to balance runtime performance and output quality.

The Python script `reformat_database.py` converts the raw database into json files that are usable by downstream algorithms. In practice, it:
- Loads the raw database
- Groups the products by their Product Number and Product-Quality Number.
- Stores selected information from products into nested dictionaries: {Product Number: {Product-Quality Number: {attribute: value(s)}}}
- Saves the database under `product_database.json`


The retained fields of the .json database are:
- Product Type: The actual type of product described (e.g., pants, shirts, shoes).
- Colors: The product's colour.
- Dimensions: The product's dimensions. Contains all dimensions of the product.
- Product Range: A classification defined by Mascot (always written in all caps).
- Range Subname: A complement to both product type and product range.
- Composition: What the product is made of.
- Features: Unique or notable features of the product.
- Certifications: The product's certification codes (related to safety, physical properties, etc.).
- Price (EUR): The product's price in euros.
- Designed for: For who the product is designed (age, gender, profession).
- Industries: The intended workplace environment for the product.
- Logo: Information about the logo type, size, placement...
- Washing instructions: How to properly wash the product without degrading it.
- Description: A complement to all prevous information, compiling various items.
- Product URL: A web link to find the product's catalog page.
- Variant Woman-Man: If it exists, the ID of a similar product for the opposite gender.
- Related products: Product IDs that may interest the user.
- Alternative products: Product IDs for similar products.
- Product Accessories: Product IDs for accessories, complements, ...


# 4. Request processing steps

The Product Information Tool is a chatbot. As such, the typical workflow is to ask questions in plain language about a specific product, then refine the question, etc. On the backend side, the user request is processed in several steps, as follows:

1. Check if the request is indeed a request for product information. If not, guide the user accordingly.
2. From the user request, extract the product ID(s) that are mentioned. The user can refer to products previously processed and the system should be able to recognize the product ID(s) that are reffered to. If no product IDs are found, the system asks for clarification.
3. Once product IDs are found, their format is checked. A full product ID is of the form xxxxx-yyy-zz(zzz). The user can search for only the Product Number (xxxxx), Product-Quality Number (xxxxx-yyy) or Product-Quality-Colour Number (xxxxx-yyy-zz(zzz)), with the last section being 2 to 5 characters long. Only digits and dashes are accepted, except for the first character that can be a F for footwear products. If one of the IDs is not properly formatted, the system asks the use to check the ID they gave, explaining the accepted formats.
4. For each product ID, the system looks in the database to find the corresponding product, and extract the associated dictionary of information. If a product ID is not in the database, the system informs the user and asks for next steps.
5. Based on the extracted product information and the user request, the system produces a natural language answer that is shown to the user.


# 5. How to maintain

This tool can easily be maintained, by regularly updating the `raw_database.xlsx` file and running the `reformat_database.py` Python script. You can always add more fields to the .json database by updating the `reformat_database.py` script with your custm logic.
