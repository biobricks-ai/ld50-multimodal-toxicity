import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from rdkit import Chem
import os

input_path = "download/combined_dataset.csv"
output_path = "brick/data.parquet"

os.makedirs(os.path.dirname(output_path), exist_ok=True)

print(f"Reading {input_path}...")
df = pd.read_csv(input_path)

# Normalize column names
# Expected: Code,Common Name,Trade Name,Molecular Formula,SMILES,Affinity 7E3D,Affinity 8DT2,Image Path,Acute Oral LD50,Acute Dermal LD50
# target mapping:
# Acute Oral LD50 -> ld50_oral
# Acute Dermal LD50 -> ld50_dermal

rename_map = {
    "Code": "code",
    "Common Name": "common_name",
    "Trade Name": "trade_name",
    "Molecular Formula": "molecular_formula",
    "SMILES": "smiles",
    "Affinity 7E3D": "affinity_7e3d",
    "Affinity 8DT2": "affinity_8dt2",
    "Image Path": "image_path",
    "Acute Oral LD50": "ld50_oral",
    "Acute Dermal LD50": "ld50_dermal"
}

df = df.rename(columns=rename_map)

# Keep only mapped columns + canonicalize SMILES
print("Canonicalizing SMILES...")

def canonicalize(s):
    try:
        mol = Chem.MolFromSmiles(s)
        if mol:
            return Chem.MolToSmiles(mol, canonical=True)
    except:
        pass
    return None

df["smiles"] = df["smiles"].apply(canonicalize)

# Filter invalid SMILES
initial_len = len(df)
df = df.dropna(subset=["smiles"])
print(f"Dropped {initial_len - len(df)} rows with invalid SMILES")

# Ensure numeric types
for col in ["ld50_oral", "ld50_dermal", "affinity_7e3d", "affinity_8dt2"]:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Save
print(f"Saving to {output_path}...")
table = pa.Table.from_pandas(df)
pq.write_table(table, output_path)
print("Done.")
