
from utils.data_loader import load_data

# Load the dataset
df = load_data()

print("=" * 45)
print("DATASET LOADED SUCCESSFULLY!")
print("=" * 45)

# Dataset dimensions
print("\nDataset Shape:")
print(df.shape)

# First 5 records
print("\nFirst 5 Records:")
print(df.head())

# Column names
print("\nColumn Names:")
print(df.columns.tolist())

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())
