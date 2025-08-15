import pandas as pd
from tqdm import tqdm
import json
import numpy as np
from pathlib import Path

DATABASE_FILE = Path(__file__).parent / "raw_database.xlsx"
SAVE_FILE = Path(__file__).parent / "product_database.json"


df = pd.read_excel(DATABASE_FILE).replace(np.nan, "")

d = {}

cols_maybe_empty = ["Variant Woman-Man", "Related products", "Alternative products", "Product Accessories"]

dimension_cols = {
    "EU size": "EU Size",
    "UK size": "UK size",
    "FR size": "FR size",
    "US size": "US size",
    "Hip size": "Hip size",
    "Leg length": "Leg length",
    "Waist size": "Waist size",
    "Chest size": "Chest size",
    "Collar size": "Collar size",
    "Head size": "Head size",
    "Weight (Kg)": "Weight",
    "Volume (L)": "Volume",
    "Dimension length (mm)": "Dimension length (mm)",
    "Dimension width (mm)": "Dimension width (mm)",
    "Dimension height (mm)": "Dimension height (mm)", 
}

for i, line in tqdm(df.iterrows()):
    
    assert len(line["Segments"]) == 0 or line["Segments"].endswith("; "), i
    
    PQC = line["Product-Quality-Colour number"]
    splits = PQC.split("-")
    P = splits[0]
    PQ = "-".join(splits[:2])
    
    if P not in d:
        d[P] = {}
        
    if PQ not in d[P]:    
        d[P][PQ] = {
            "Colors": {},
            "Dimensions": {},
            "Product Type": line["Product Type"],
            "Product Range": line["Range"],
            "Range Subname": line["Range Subnames"],
            "Composition": line["Quality"] + "; " + line["Quality remark"] + "; " + line["Quality weight"],
            "Features": line["Product type attributes"].split(", "),
            "Certifications": line["Certification"].split("; "),
            "Price (EUR)": line["Price"],
            "Designed for": (line["Person name"] + "; " + line["Segments"]).split("; ")[:-1],
            "Industries": line["Industry name"].split("; "),
            "Logo": line["Logo placement"] + ". " + line["Logo remark"] + line["Hi-vis logo area"],
            "Washing Instructions": line["Washing Symbol Name"],
            "Description": line["USP text"],
            "Product URL": line["Product URL"]
        }
        
        for col_maybe_empty in cols_maybe_empty:
            txt = line[col_maybe_empty]
            if len(txt) > 0:
                d[P][PQ][col_maybe_empty] = txt


    if PQC not in d[P][PQ]["Colors"]:
        d[P][PQ]["Colors"][PQC] = line["Colour"]
    
    
    if PQC not in d[P][PQ]["Dimensions"]:
        d[P][PQ]["Dimensions"][PQC] = []
    
    dimensions = {}
    for dimension_col_dest, dimension_col_origin in dimension_cols.items():
        txt = line[dimension_col_origin]
        if len(txt) > 0:
            dimensions[dimension_col_dest] = txt
    
    d[P][PQ]["Dimensions"][PQC].append(dimensions)
    

with open(SAVE_FILE, "w") as f:
    json.dump(d, f)