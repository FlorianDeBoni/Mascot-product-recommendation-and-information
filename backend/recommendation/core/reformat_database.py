import pandas as pd
import numpy as np
import json
from pathlib import Path

DATABASE_FILE = Path(__file__).parent / "raw_database.xlsx"
SAVE_FILE_1 = Path(__file__).parent / "attributes_per_product.json"
SAVE_FILE_2 = Path(__file__).parent / "product_attributes_aggregated.json"

df = pd.read_excel(DATABASE_FILE).replace(np.nan, "")

df["Customer segment"] = [(line["Person name"] + "; " + line["Segments"]
                       ).split("; ")[:-1] for _, line in df.iterrows()]

attributes_per_product = {}

grouped = df.groupby("Product-Quality number")

for product_id in grouped.groups:

    product_d = {}

    product_df = grouped.get_group(product_id)

    product_types = product_df["Product Type"].unique().tolist()
    assert len(product_types) == 1
    product_ranges = product_df["Range"].unique().tolist()
    assert len(product_ranges) == 1
    quality_numbers = product_df["Quality Number"].unique().tolist()
    assert len(quality_numbers) == 1
    materials = product_df["Quality"].unique().tolist()
    assert len(materials) == 1
    technical_text = product_df["Technical text"].unique().tolist()
    assert len(technical_text) == 1
    usp_text = product_df["USP text"].unique().tolist()
    assert len(usp_text) == 1
    url = product_df["Product URL"].unique().tolist()
    assert len(url) == 1

    product_d["product_type"] = product_types[0]
    product_d["product_range"] = product_ranges[0]
    product_d["available_colors"] = product_df["Colour"].unique().tolist()
    product_d["features"] = np.unique(sum([line.strip().split(
        ", ") for line in product_df["Product type attributes"] if len(line) > 0], [])).tolist()
    product_d["certification"] = np.unique(sum([line.strip().split(
        "; ") for line in product_df["Certification"] if len(line) > 0], [])).tolist()
    product_d["industry_name"] = np.unique(sum([line.strip().split(
        "; ") for line in product_df["Industry name"] if len(line) > 0], [])).tolist()
    product_d["customer_segment"] = np.unique(
        sum(product_df["Customer segment"], [])).tolist()
    product_d["quality_number"] = quality_numbers[0]
    product_d["materials"] = materials[0]
    product_d["technical_text"] = technical_text[0]
    product_d["description"] = usp_text[0]
    product_d["product_url"] = url[0]
    url = product_df["Product Images 1000px"].unique().tolist()
    product_d["image_url"] = {}
    for i, color in enumerate(product_d["available_colors"]):
        product_d["image_url"][color] = url[i]

    attributes_per_product[product_id] = product_d

with open(SAVE_FILE_1, "w") as f:
    json.dump(attributes_per_product, f, indent=4)


product_attributes_aggregated = {}
columns_dest = ["product_type", "available_colors", "features", "certification",
                "industry_name", "product_range", "customer_segment", "quality_number", "materials"]
columns_origin = ["Product Type", "Colour", "Product type attributes", "Certification",
                  "Industry name", "Range", "Customer segment", "Quality Number", "Quality"]

for column_dest, column_origin in zip(columns_dest, columns_origin):
# "Ji t'aime très fort ! De tout mon coeur ! Encore plus que je ne suis fatiguée ! (C'est dire !)"
    if column_origin == "Product type attributes":
        product_attributes_aggregated[column_dest] = np.unique(sum([line.strip().split(
            ", ") for line in df[column_origin] if len(line) > 0], [])).tolist()
    elif column_origin == "Customer segment":
        product_attributes_aggregated[column_dest] = np.unique(
            sum(df[column_origin], [])).tolist()
    else:
        product_attributes_aggregated[column_dest] = np.unique(sum([line.strip().split(
            "; ") for line in df[column_origin] if len(line) > 0], [])).tolist()

with open(SAVE_FILE_2, "w") as f:
    json.dump(product_attributes_aggregated, f, indent=4)
