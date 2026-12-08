import json
import pandas as pd
import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# 1. رفع المنتجات
products_df = pd.read_parquet("data/products.parquet")
batch = db.batch()
for _, row in products_df.iterrows():
    doc_ref = db.collection("products").document(str(row["id"]))
    batch.set(doc_ref, row.to_dict())
batch.commit()
print(f"✅ Uploaded {len(products_df)} products!")

# 2. رفع المراجعات (مع توحيد حالة الحروف لـ sentiment)
reviews_df = pd.read_parquet("data/reviews.parquet")
if "sentiment" in reviews_df.columns:
    reviews_df["sentiment"] = reviews_df["sentiment"].astype(str).str.strip().str.lower()

for i in range(0, len(reviews_df), 400):
    batch = db.batch()
    for _, row in reviews_df.iloc[i:i+400].iterrows():
        doc_ref = db.collection("reviews").document(str(row["id"]))
        batch.set(doc_ref, row.to_dict())
    batch.commit()
print(f"✅ Uploaded {len(reviews_df)} reviews!")

# 3. رفع نتائج الموديلات
with open("data/model_results.json", "r", encoding="utf-8") as f:
    model_results = json.load(f)
db.collection("system").document("model_results").set(model_results)
print("✅ Uploaded model_results!")