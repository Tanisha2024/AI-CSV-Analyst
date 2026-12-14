import os
import requests
import json 
import pandas as pd 
from dotenv import load_dotenv
load_dotenv()
api_key=os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("API key not found")
headers={
    "Authorization":f"Bearer {api_key}",
    "Content-Type":"application/json"
}
df = pd.read_csv("data/sales.csv")
print("\nColumn data types:")
print(df.dtypes)

print("\nUnit prices:")
print(df["Unit_Price"].unique())

print("\nQuantity values:")
print(df["Quantity"].unique())
# Calculate revenue
df["Revenue"] = df["Quantity"] * df["Unit_Price"]

# Create sales summary
product_sales = df.groupby("Product")["Revenue"].sum()
region_sales = df.groupby("Region")["Revenue"].sum()

sales_summary = {
    "total_revenue": int(df["Revenue"].sum()),
    "average_order_revenue": round(float(df["Revenue"].mean()), 2),
    "total_units_sold": int(df["Quantity"].sum()),
    "best_product": str(product_sales.idxmax()),
    "revenue_by_product": {
        str(k): float(v) for k, v in product_sales.items()
    },
    "revenue_by_region": {
        str(k): float(v) for k, v in region_sales.items()
    }
}
url = "https://api.groq.com/openai/v1/chat/completions"

payload={
    "model":"openai/gpt-oss-20b",
    "messages":[
        {
            "role":"system",
            "content":"""
            you are a professional sales data analyst
            Return only a valid JSON object with these keys:
            summary, observations, best_region, worst_region,
            top_products, recommendations.

            observations, top_products and recommendations
            must be lists of strings.
            """
        },
        {
            "role":"user",
            "content":f"""
            Analyse this sales data:
            {json.dumps(sales_summary)}
             Provide important observations, best and worst
            regions, top products and three recommendations.

            Use the exact JSON structure requested.
            """
        }
    ],
    "response_format":{
        "type":"json_object"
    }
}

try:
    response=requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )
    response.raise_for_status()
    print("request sucessful")
    print("status code:",response.status_code)
except requests.exceptions.Timeout:
    print('request timed out')
    raise SystemExit(1)
except requests.exceptions.HTTPError:
    print("HTTP error:", response.status_code)
    print("Details:", response.text[:1000])
    raise SystemExit(1)

except requests.exceptions.ConnectionError:
    print("Check your internet connection.")
    raise SystemExit(1)

except requests.exceptions.RequestException as e:
    print("API request failed:", e)
    raise SystemExit(1)
try:
    result = response.json()

except requests.exceptions.JSONDecodeError:
    print("API returned invalid JSON.")
    raise SystemExit(1)

if not isinstance(result, dict):
    raise ValueError("Unexpected API response format")

choices = result.get("choices", [])

if not isinstance(choices, list) or not choices:
    raise ValueError("AI returned no choices")

message = choices[0].get("message", {})
ai_content = message.get("content")

if not ai_content:
    raise ValueError("AI response is empty")

# STEP 6: Convert AI JSON into Python dictionary
try:
    ai_report = json.loads(ai_content)

except json.JSONDecodeError:
    print("AI returned invalid JSON.")
    raise SystemExit(1)

if not isinstance(ai_report, dict):
    raise ValueError("AI report must be a dictionary")

required_keys = [
    "summary",
    "observations",
    "best_region",
    "worst_region",
    "top_products",
    "recommendations"
]

missing_keys = [
    key for key in required_keys if key not in ai_report
]

if missing_keys:
    raise ValueError(f"Missing AI response keys: {missing_keys}")

# STEP 7: Save AI report
os.makedirs("outputs", exist_ok=True)

with open("outputs/ai_report.json", "w", encoding="utf-8") as file:
    json.dump(ai_report, file, indent=4)

print("\nAI Report saved successfully!")
print("\nSummary:")
print(ai_report["summary"])
