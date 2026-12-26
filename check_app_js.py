import re

with open("templates/app.js", "r", encoding="utf-8") as f:
    c = f.read()

ids = set(re.findall(r'getElementById\([\'"]([^\'"]+)[\'"]\)', c))
home_ids = {i for i in ids if any(k in i.lower() for k in ['home', 'hero', 'tile', 'stat', 'banner', 'nav', 'float', 'card', 'closing', 'scam', 'faq'])}
print("Matched IDs in app.js:", sorted(list(home_ids)))
