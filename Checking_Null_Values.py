import pandas as pd
df=pd.read_csv("flipkart_other_products.csv")
R=(df.shape[0])
C=(df.shape[1])
print("Total_Rows",R)
print("Total_Columns",C)


#To find missing values and percentages
missing_summary=pd.DataFrame({
    "Missing_Values":df.isnull().sum(),
    "Missing_Percentages":(df.isnull().sum() / len(df)*100).round(2)

})
print("Missing Values Per Columns")
print(missing_summary.to_string())



missing_summary_r=pd.DataFrame({
    "Missing_Values":df.isnull().sum(axis=1),
    "Missing_Percentage":(df.isnull().sum(axis=1)/df.shape[1]*100).round(2)
})
missing_summary_r=missing_summary_r[missing_summary_r["Missing_Values"]>0]
print(missing_summary_r.to_string())


print("Missing Values Before Cleaning")
print(df.isnull().sum())

df_cleaned = df.copy()

missing_retail = df_cleaned[
    df_cleaned["retail_price"].isnull()
]

print(missing_retail[
    ["product_name", "retail_price", "discount_price",
     "discount_percentage", "discount_amount", "price_difference"]
].head(10).to_string(index=False))


print("Total rows with missing retail price:",
      missing_retail.shape[0])

print("Missing discount price:",
      missing_retail["discount_price"].isnull().sum())



missing_rating = df_cleaned[
    df_cleaned["rating"].isnull()
]

print(missing_rating[
    ["product_name", "rating", "num_reviews", "rating_category"]
].head(10).to_string(index=False))


print("Missing rating:", df_cleaned["rating"].isnull().sum())

print("Missing rating category:", 
      df_cleaned["rating_category"].isnull().sum())

print("Rating missing but category available:",
      df_cleaned[
          df_cleaned["rating"].isnull() &
          df_cleaned["rating_category"].notnull()
      ].shape[0])



print("DATA TYPES")
print(df_cleaned.dtypes)



print("DATASET SHAPE:", df_cleaned.shape)

print("TOTAL ROWS:", df_cleaned.shape[0])

print("TOTAL COLUMNS:", df_cleaned.shape[1])