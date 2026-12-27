import requests
import json
import time
from bs4 import BeautifulSoup
from collections import Counter

BASE = "https://quotes.toscrape.com"
HEADERS = {"User-Agent": "Student-Quote-Scraper"}

def scrape():
    url = BASE + "/"
    quotes = []

    while url:
        try:
            response = requests.get(
                url, headers=HEADERS, timeout=10
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            for q in soup.select("div.quote"):
                text = q.select_one("span.text")
                author = q.select_one("small.author")

                if text and author:
                    quotes.append({
                        "text": text.get_text(strip=True),
                        "author": author.get_text(strip=True),
                        "tags": [
                            t.get_text(strip=True)
                            for t in q.select("a.tag")
                        ]
                    })

            nxt = soup.select_one("li.next a")
            url = BASE + nxt["href"] if nxt else None

            if url:
                time.sleep(1)

        except requests.RequestException as e:
            print("Error:", e)
            break

    return quotes


if __name__ == "__main__":
    data = scrape()

    # Save as JSON
    with open("quotes.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    # Save as text
    with open("quotes.txt", "w", encoding="utf-8") as f:
        for q in data:
            f.write(q["text"] + "\n")
            f.write("Author: " + q["author"] + "\n")
            f.write("Tags: " + ", ".join(q["tags"]) + "\n\n")

    authors = Counter(q["author"] for q in data)
    tags = Counter(
        tag for q in data for tag in q["tags"]
    )

    print("Total quotes saved:", len(data))

    if authors:
        print("Most quoted author:", authors.most_common(1)[0][0])

    if tags:
        print("Most common tag:", tags.most_common(1)[0][0])

    print("Quotes saved successfully!")