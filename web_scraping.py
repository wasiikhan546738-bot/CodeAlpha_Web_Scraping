# CodeAlpha Data Analytics Internship - Task 1: Web Scraping

import requests
import pandas as pd
import matplotlib.pyplot as plt
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://books.toscrape.com/"
HEADERS = {"User-Agent": "Mozilla/5.0"}
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
books = []

print("Starting web scraping...")

for page in range(1, 51):
    url = BASE_URL if page == 1 else urljoin(BASE_URL, f"catalogue/page-{page}.html")
    try:
        response = requests.get(url, headers=HEADERS, timeout=20)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        items = soup.select("article.product_pod")
        if not items:
            print(f"No items found on page {page}; stopping.")
            break

        for item in items:
            title = item.h3.a["title"]
            price_text = item.select_one(".price_color").get_text(strip=True)
            price = float(price_text.replace("£", "").replace("Â", ""))
            availability = item.select_one(".availability").get_text(" ", strip=True)
            rating_classes = item.select_one(".star-rating")["class"]
            rating_word = next(c for c in rating_classes if c != "star-rating")
            rating = RATING_MAP[rating_word]
            product_url = urljoin(url, item.h3.a["href"])
            books.append({
                "Title": title,
                "Price_GBP": price,
                "Rating": rating,
                "Availability": availability,
                "Page": page,
                "Product_URL": product_url
            })
        print(f"Page {page}/50 | Records collected: {len(books)}")
        time.sleep(0.25)
    except requests.RequestException as exc:
        print(f"Error on page {page}: {exc}")
        continue

df = pd.DataFrame(books)
if df.empty:
    raise RuntimeError("No data was scraped. Check your internet connection and try again.")

# Save raw scraped dataset
csv_name = "CodeAlpha_Web_Scraping_Dataset.csv"
df.to_csv(csv_name, index=False, encoding="utf-8-sig")
print(f"\nDataset saved: {csv_name}")
print(f"Rows collected: {len(df)}")

# Basic inspection
print("\nPreview:")
print(df.head(10).to_string(index=False))
print("\nDataset information:")
df.info()
print("\nMissing values:")
print(df.isna().sum())
print("\nDuplicate rows:")
print(df.duplicated().sum())
print("\nDescriptive statistics:")
print(df.describe().to_string())

# Analysis: rating distribution and price statistics
rating_counts = df["Rating"].value_counts().sort_index()
print("\nBooks by rating:")
print(rating_counts)
print(f"\nAverage price: £{df['Price_GBP'].mean():.2f}")
print(f"Minimum price: £{df['Price_GBP'].min():.2f}")
print(f"Maximum price: £{df['Price_GBP'].max():.2f}")

# Chart 1: ratings
plt.figure(figsize=(8, 5))
rating_counts.plot(kind="bar")
plt.title("Number of Books by Rating")
plt.xlabel("Rating (1 to 5)")
plt.ylabel("Number of Books")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("Books_by_Rating.png", dpi=150)
plt.show()

# Chart 2: price distribution
plt.figure(figsize=(8, 5))
plt.hist(df["Price_GBP"], bins=15)
plt.title("Distribution of Book Prices")
plt.xlabel("Price (£)")
plt.ylabel("Number of Books")
plt.tight_layout()
plt.savefig("Book_Price_Distribution.png", dpi=150)
plt.show()

print("\nTask 1 completed")
