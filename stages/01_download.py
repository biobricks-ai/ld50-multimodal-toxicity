import requests
import os
import zipfile
import io

url = "https://zenodo.org/api/records/15800696/files/LD50_multimodal_dataset.zip/content"
output_dir = "download"
zip_path = os.path.join(output_dir, "data.zip")

os.makedirs(output_dir, exist_ok=True)

print(f"Downloading from {url}...")
response = requests.get(url, stream=True)
response.raise_for_status()

with open(zip_path, "wb") as f:
    for chunk in response.iter_content(chunk_size=8192):
        f.write(chunk)

print(f"Downloaded to {zip_path}")

print("Extracting...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(output_dir)
    print(f"Extracted to {output_dir}")
    print("Files:", zip_ref.namelist())

# Remove zip to save space if needed, or keep it. DVC will track what we tell it to.
# I'll keep it simple.
