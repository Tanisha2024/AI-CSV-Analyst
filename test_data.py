import pandas as pd
import json 
df=pd.read_csv("data/sales.csv")
print(df)
print("\n first five rows:")
print(df.head())
print("\nDatasett information:")
print(df.info())
print("\nTotal rows and columns:")
print(df.shape)
df['Revenue']=df['Quantity']*df['Unit_Price']
print("\n Sales data with Revenue:")
print(df[['Product','Quantity','Unit_Price','Revenue']])
total_revenue=df['Revenue'].sum()
print("\n Total Revenue:",total_revenue)
avg_revenue=df['Revenue'].mean()
highest_order=df['Revenue'].max()
total_quantity=df['Quantity'].sum()
print("\n Business Insights")
print("Total Revenue:",total_revenue)
print("Average Order Revenue:",avg_revenue)
print("Highest Order Revenue:",highest_order)
print("Total Quantity Sold:",total_quantity)
product_sales=df.groupby("Product")["Revenue"].sum()
product_sales=product_sales.sort_values(
    ascending=False)
print("\nRevenue by Product:")
print(product_sales)
region_sales=df.groupby("Region")['Revenue'].sum()
print("\nRevenue by Region:")
print(region_sales)
total_revenue=int(df['Revenue'].sum())
avg_revenue=round(float(df['Revenue'].mean()),2)
total_units=int(df["Quantity"].sum())
product_sales=df.groupby("Product")['Revenue'].sum()
region_sales=df.groupby("Region")['Revenue'].sum()
sales_summary={
    "total_revenue":total_revenue,
    "average_order_revenue":avg_revenue,
    "total_units_sold":total_units,
    "best_product":str(product_sales.idxmax()),
    "revenue_by_product":{
        str(k):float(v) for k, v in product_sales.items()
    },
    "revenue_by_region":{
        str(k):float(v) for k, v in region_sales.items()
    }
}
json_data=json.dumps(sales_summary,indent=4)
print(json_data)
