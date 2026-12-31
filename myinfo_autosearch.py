# Put this next to myinfo-remover.html, then run: python myinfo_autosearch.py  (Mac: python3 myinfo_autosearch.py)
import json, re, urllib.request

key = input("Tavily API key: ").strip()
name, email, phone = (input(x).strip() for x in ("Full name: ", "Email: ", "Phone: "))
sites = open("myinfo-remover.html", encoding="utf-8").read().split("new Set(`")[1].split("`")[0].split()
digits = re.sub(r"\D", "", phone)[-10:]
found, failed = {}, 0

def search(query, domains=None):
    global failed
    body = {"query": query, "max_results": 20}
    if domains: body["include_domains"] = domains
    req = urllib.request.Request("https://api.tavily.com/search", json.dumps(body).encode(),
        {"Content-Type": "application/json", "Authorization": "Bearer " + key})
    try:
        results = json.load(urllib.request.urlopen(req, timeout=60))["results"]
    except Exception as err:
        failed += 1
        print("Search failed:", err)
        return
    for r in results:
        text = f"{r.get('title','')} {r.get('content','')} {r['url']}".lower()
        hits = []
        if name and name.lower() in text: hits.append("name")
        if email and email.lower() in text: hits.append("email")
        if len(digits) == 10 and digits in re.sub(r"[\s().-]", "", text): hits.append("phone")
        if hits: found[r["url"]] = hits

for term in filter(None, (name, email, phone)):
    print("Searching for", term)
    search(f'"{term}"')
    for i in range(0, len(sites), 20):
        search(f'"{term}"', sites[i:i+20])

with open("myinfo-report.txt", "w", encoding="utf-8") as f:
    f.write(f"Possible matches: {len(found)}. Failed searches: {failed}.\nCheck each link is really you.\n\n")
    for url, hits in found.items():
        f.write(f"{url}\nMatched: {', '.join(hits)}\nRemoval request: Please delete my personal information at {url}, stop selling or sharing it, and confirm in writing. {name}\n\n")
print("Done. Open myinfo-report.txt")
