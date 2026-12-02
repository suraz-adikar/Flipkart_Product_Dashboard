import pandas as pd
import numpy as np
df=pd.read_csv("flipkart_other_products.csv")
# Count missing values before imputation
before = df["retail_price"].isnull().sum()
# Fill missing values using subcategory-wise median
df["retail_price"] = df["retail_price"].fillna(
    df.groupby("sub_category")["retail_price"].transform("median")
)
# Count missing values after imputation
after = df["retail_price"].isnull().sum()
# Display results
print("Handling Missing Retail_Price",end="\n")
print()

print("Missing values before imputation:", before)
print("Missing values after imputation:", after)
print("Values successfully filled:", before - after)
print()

#Count missing values before imputation
before=df["rating"].isnull().sum()
print("Handling Missing Rating")
print()

print("Missing Values before imputation",before)
df["rating"]=df["rating"].fillna(
    df.groupby("sub_category")["rating"].transform("median")
)
print("Missing Values after imputation:",after)
after=df["rating"].isnull().sum()
print("Values successfully filled",before-after)

'''Calculating Discount_amount(discount amount=retail price-discounted price)'''
#df['discount_price'] = df['discount_price'].fillna(
#    df['retail_price'] - df['discount_price']
#)
#Discounted_amount = df['discount_price']
#print(Discounted_amount)


'''Recalculating discount amount'''
columns = [
    'discount_amount',
    'discount_percentage',
    'price_difference'
]
before = df[columns].isnull().sum()
df['discount_amount'] = df['discount_amount'].fillna(
    df['retail_price'] - df['discount_price']
)


"(Discount amount / Retail price) * 100"


df['discount_percentage'] = df['discount_percentage'].fillna(
    (df['discount_amount'] / df['retail_price']) * 100
)


"Retail price - Discount price"



df['price_difference'] = df['price_difference'].fillna(
    df['retail_price'] - df['discount_price']
)
after = df[columns].isnull().sum()
print()
for col in columns:
    print(f"\nHandling Missing {col}")
    print("-" * 40)
    print(f"Missing values before : {before[col]:,}")
    print(f"Missing values after  : {after[col]:,}")
    print(f"Values successfully filled: {before[col] - after[col]:,}")












"Checking Rating Catagory"
print()
print()
print(df.groupby('rating_category')['rating'].agg(['min', 'max', 'count']))

# Handling Missing rating_category

before = df['rating_category'].isnull().sum()

conditions = [
    df['rating'].between(3.0, 3.9),
    df['rating'].between(4.0, 4.4),
    df['rating'].between(4.5, 5.0)
]

categories = ['Average', 'Good', 'Excellent']

df['rating_category'] = df['rating_category'].fillna(
    pd.Series(np.select(conditions, categories, default=None), index=df.index)
)

after = df['rating_category'].isnull().sum()

print()
print("\nHandling Missing rating_category")
print("-" * 40)
print(f"Missing values before : {before:,}")
print(f"Missing values after  : {after:,}")
print(f"Values successfully filled: {before - after:,}")
print("-" * 40)











print()
print()
print()
"Identifying and Remove Duplicate Record"
before = df.duplicated().sum()
df = df.drop_duplicates()
after = df.duplicated().sum()
print()
print("Duplicate Present",before)
print("Duplicate after",after)
print(f"Total records remaining: {len(df):,}")










print()
print()
print()
"Checking For invalid prices"
# 1. Check invalid prices
price_columns = ['retail_price', 'discount_price']
invalid_prices = df[
    (df[price_columns] <= 0).any(axis=1)
]

# 2. Check ratings outside 0-5
invalid_ratings = df[
    ~df['rating'].between(0, 5) & df['rating'].notna()
]
# 3. Check negative review counts
invalid_reviews = df[df['num_reviews'] < 0]

print(f"Invalid price records   : {len(invalid_prices):,}")
print(f"Invalid rating records  : {len(invalid_ratings):,}")
print(f"Negative review records : {len(invalid_reviews):,}")








print()
'''Verifying Discount Calculations
discount_amount	          retail_price - discount_price
discount_percentage       (discount_amount / retail_price) * 100
price_difference	      retail_price - discount_price'''

# Expected values
expected_amount = df['retail_price'] - df['discount_price']

expected_percentage = (
    df['discount_amount'] / df['retail_price']
) * 100

expected_difference = expected_amount

# Check rows with complete values
amount_data = df[['retail_price', 'discount_price', 'discount_amount']].dropna()

percentage_data = df[
    ['retail_price', 'discount_amount', 'discount_percentage']
].dropna()

difference_data = df[
    ['retail_price', 'discount_price', 'price_difference']
].dropna()

# Find calculation mismatches
invalid_amount = amount_data[
    ~np.isclose(
        amount_data['discount_amount'],
        amount_data['retail_price'] - amount_data['discount_price'],
        atol=0.01
    )
]

invalid_percentage = percentage_data[
    ~np.isclose(
        percentage_data['discount_percentage'],
        (percentage_data['discount_amount'] / percentage_data['retail_price']) * 100,
        atol=0.01
    )
]

invalid_difference = difference_data[
    ~np.isclose(
        difference_data['price_difference'],
        difference_data['retail_price'] - difference_data['discount_price'],
        atol=0.01
    )
]

# Display summary
print("\nDISCOUNT CALCULATION VALIDATION")
print("=" * 45)

print(f"Invalid discount_amount     : {len(invalid_amount):,}")
print(f"Invalid discount_percentage : {len(invalid_percentage):,}")
print(f"Invalid price_difference    : {len(invalid_difference):,}")

print("=" * 45)

'''Checking categorial inconsistencies
category
sub_category
brand
seller_name
stock_status
rating_category'''


categorical_columns = [
    'category',
    'sub_category',
    'brand',
    'seller_name',
    'stock_status',
    'rating_category'
]
print("\nCATEGORICAL DATA VALIDATION")
print("=" * 45)
for col in categorical_columns:
    values = df[col].dropna().astype('string')
# Check extra spaces
    spaces = values[values != values.str.strip()]

# Check capitalization inconsistencies
    normalized = values.str.strip().str.casefold()

    variants = (
        pd.DataFrame({'original': values, 'normalized': normalized})
        .groupby('normalized')['original']
        .unique()
    )

    variants = variants[variants.apply(len) > 1]

    print(f"\nColumn: {col}")
    print(f"Unique values       : {values.nunique()}")
    print(f"Extra spaces found  : {len(spaces)}")
    print(f"Case inconsistencies: {len(variants)}")

    if len(spaces) > 0:
        print("Values with extra spaces:", spaces.unique()[:10])

    if len(variants) > 0:
        print("Different variations:", variants.head(10).to_dict())

print("\n" + "=" * 45)











'''Validating Clean Dataset'''
# 1. VALIDATE CLEANED DATASET
print("\nFINAL DATASET VALIDATION")
print("=" * 45)

print(f"Total records       : {len(df):,}")
print(f"Total columns       : {len(df.columns)}")
print(f"Missing values      : {df.isnull().sum().sum():,}")
print(f"Duplicate records   : {df.duplicated().sum():,}")

print(f"Invalid prices      : {(df[['retail_price', 'discount_price']] <= 0).any(axis=1).sum():,}")
print(f"Invalid ratings     : {(~df['rating'].between(0, 5)).sum():,}")
print(f"Negative reviews    : {(df['num_reviews'] < 0).sum():,}")

# 2. VERIFY DISCOUNT CALCULATIONS
amount_ok = np.isclose(
    df['discount_amount'],
    df['retail_price'] - df['discount_price'],
    atol=0.01, rtol=0
).all()

percentage_ok = np.isclose(
    df['discount_percentage'],
    (df['discount_amount'] / df['retail_price']) * 100,
    atol=0.01, rtol=0
).all()

difference_ok = np.isclose(
    df['price_difference'],
    df['retail_price'] - df['discount_price'],
    atol=0.01, rtol=0
).all()

print("\nDISCOUNT VALIDATION")
print("=" * 45)
print(f"Discount amount     : {'PASS' if amount_ok else 'FAIL'}")
print(f"Discount percentage : {'PASS' if percentage_ok else 'FAIL'}")
print(f"Price difference    : {'PASS' if difference_ok else 'FAIL'}")




# Columns to convert into numeric data types
numeric_columns = [
    'retail_price',
    'discount_price',
    'discount_amount',
    'discount_percentage',
    'rating',
    'num_reviews'
]

# Convert columns into numeric
for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# Check data types after conversion
print(df[numeric_columns].dtypes)




# 3. SAVE CLEANED DATASET
df.to_csv('other_products_cleaned.csv', index=False)

print("\n" + "=" * 45)
print("Cleaned dataset saved successfully!")
print("File: other_products_cleaned.csv")
print("=" * 45)