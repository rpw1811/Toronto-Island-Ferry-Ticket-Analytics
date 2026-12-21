
from pathlib import Path
import pandas as pd

# Project paths
project_dir = Path(__file__).resolve().parent
data_dir = project_dir / "data" / "processed"

original_file = data_dir / "ferry_tickets_feature_engineered.csv"
compressed_file = data_dir / "ferry_tickets_feature_engineered.csv.gz"

if not original_file.exists():
    raise FileNotFoundError(f"Original dataset not found: {original_file}")

# Read the complete original dataset
df = pd.read_csv(original_file)

# Save all rows and columns using lossless GZIP compression
df.to_csv(
    compressed_file,
    index=False,
    compression="gzip"
)

# Verify the compressed file can be read
check_df = pd.read_csv(compressed_file, compression="gzip")

# Confirm that the row and column counts match
assert df.shape == check_df.shape, "Dataset shape changed!"

# Confirm that column names and order match
assert list(df.columns) == list(check_df.columns), "Columns changed!"

print("Dataset compression completed successfully.")
print(f"Original rows and columns: {df.shape}")
print(f"Compressed rows and columns: {check_df.shape}")
print(f"Original size: {original_file.stat().st_size / (1024 * 1024):.2f} MB")
print(f"Compressed size: {compressed_file.stat().st_size / (1024 * 1024):.2f} MB")
