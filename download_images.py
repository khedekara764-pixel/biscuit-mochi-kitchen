
import json
import os
import re
import time
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
OUTPUT_DIR = "assets"

SEARCHES = [
    "Dr Dwarkanath Kotnis",
    "Dwarkanath Kotnis China",
    "Indian Medical Mission China 1938",
    "Second Sino Japanese War 1938",
    "China hospital 1930s",
    "India 1930s medical college",
    "wartime medical team China",
    "1930s medical hospital India"
]

ALLOWED_LICENSES = (
    "CC BY",
    "CC BY-SA",
    "CC0",
    "Public domain"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)
credits = []
downloaded = set()
count = 0


def api_request(params):
    params["format"] = "json"
    url = API + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "HistoricalDocumentaryBot/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read())


for search in SEARCHES:
    if count >= 20:
        break

    print("Searching:", search)

    try:
        results = api_request({
            "action": "query",
            "generator": "search",
            "gsrsearch": search,
            "gsrnamespace": 6,
            "gsrlimit": 10,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata",
            "iiurlwidth": 1920
        })

        pages = results.get("query", {}).get("pages", {})

        for page in pages.values():
            if count >= 20:
                break

            info = page.get("imageinfo", [{}])[0]
            metadata = info.get("extmetadata", {})

            license_name = metadata.get("LicenseShortName", {}).get("value", "")
            if not any(x.lower() in license_name.lower()
                       for x in ALLOWED_LICENSES):
                continue

            image_url = info.get("thumburl") or info.get("url")
            if not image_url or image_url in downloaded:
                continue

            filename = re.sub(
                r"[^a-zA-Z0-9_-]", "_", page["title"]
            )[:90] + ".jpg"

            filepath = os.path.join(OUTPUT_DIR, filename)

            request = urllib.request.Request(
                image_url,
                headers={"User-Agent": "HistoricalDocumentaryBot/1.0"}
            )

            with urllib.request.urlopen(request, timeout=45) as response:
                image_data = response.read()

            if len(image_data) < 5000:
                continue

            with open(filepath, "wb") as file:
                file.write(image_data)

            credits.append({
                "filename": filename,
                "title": page["title"],
                "artist": metadata.get("Artist", {}).get("value", "Unknown"),
                "license": license_name,
                "license_url": metadata.get("LicenseUrl", {}).get("value", ""),
                "source": info.get("descriptionurl", ""),
                "search_term": search
            })

            downloaded.add(image_url)
            count += 1
            print("Downloaded:", filename)

        time.sleep(1)

    except Exception as error:
        print("Search failed:", search, error)


with open("image_credits.json", "w", encoding="utf-8") as file:
    json.dump(credits, file, indent=2, ensure_ascii=False)

print("Finished. Images downloaded:", count)
print("Attribution saved in image_credits.json")
