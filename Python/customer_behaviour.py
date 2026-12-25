
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Read CSV
df = pd.read_csv('customer_shopping_behavior.csv')

# Data Cleaning
df['Review Rating'] = df.groupby('Category')['Review Rating'].transform(
    lambda x: x.fillna(x.median())
)

df.columns = df.columns.str.lower()
df.columns = df.columns.str.replace(' ', '_')

df = df.rename(columns={
    'purchase_amount_(usd)': 'purchase_amount'
})

# Age Group
labels = ['Young_adult', 'Adult', 'Middle_age', 'Senior']

df['age_group'] = pd.qcut(
    df['age'],
    q=4,
    labels=labels
)

# Purchase Frequency Mapping
frequency_mapping = {
    'Fortnightly': 14,
    'Annually': 365,
    'Monthly': 30,
    'Weekly': 7,
    'Bi-Weekly': 14,
    'Quarterly': 90,
    'Every 3 Months': 90
}

df['days_of_purchase'] = df['frequency_of_purchases'].map(
    frequency_mapping
)

# Remove Unnecessary Column
df = df.drop('promo_code_used', axis=1)

# SQL Server Connection
connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=Customer_Behaviour;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

connection_url = URL.create(
    "mssql+pyodbc",
    query={"odbc_connect": connection_string}
)

engine = create_engine(
    connection_url,
    fast_executemany=True
)

# Upload DataFrame to SQL Server
df.to_sql(
    name='customer',
    schema='dbo',
    con=engine,
    if_exists='replace',
    index=False
)

print("Data uploaded successfully to SQL Server!")

# Read Data from SQL Server
query = "SELECT TOP (5) * FROM dbo.customer;"

with engine.connect() as conn:
    result = pd.read_sql(query, conn)

print(result)

engine.dispose()
