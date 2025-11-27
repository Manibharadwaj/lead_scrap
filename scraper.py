from bs4 import BeautifulSoup
import pandas as pd

with open("dump.html", "r", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "html.parser")
cards = soup.find_all("div", class_="store-details")

data = []

for card in cards:
    try:
        name = card.find("span", class_="lng_cont_name").text.strip()
    except:
        name = "N/A"

    try:
        address = card.find("span", class_="cont_fl_addr").text.strip()
    except:
        address = "N/A"

    try:
        phone_tag = card.find("a", class_="tel")
        phone = phone_tag.text.strip() if phone_tag else "N/A"
    except:
        phone = "N/A"

    data.append({
        "Name": name,
        "Phone": phone,
        "Address": address,
        "Status": "Not Contacted"
    })

df = pd.DataFrame(data)
df.to_csv("leads.csv", index=False)
print("✅ Parsed & saved to leads.csv")