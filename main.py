"""
main.py: třetí projekt do Engeto Online Python Akademie

author: Aneta Pípalová  
email: anetaneub@seznam.cz
"""
import sys
import requests
from bs4 import BeautifulSoup
import csv

def validate_args(args):
    if len(args) != 3:
        print("Chyba: Zadejte 2 argumenty: odkaz a název výstupního souboru.")
        sys.exit(1)
    url, output_file = args[1], args[2]
    if not url.startswith("http"):
        print("Chyba: První argument musí být platný odkaz (URL).")
        sys.exit(1)
    return url, output_file

def scrape_results(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print("Status code:", response.status_code)
        raise Exception("❌ Nepodařilo se načíst stránku. Zkontrolujte URL.")
    
    soup = BeautifulSoup(response.text, "html.parser")

    # Získání názvu obce
    nazev_tag = soup.find("h3")
    if not nazev_tag:
        raise Exception("❌ Nepodařilo se najít název obce.")
    nazev_obce = nazev_tag.text.split(":")[1].strip()

    # Základní údaje o voličích
    code = soup.find("td", class_="cislo").text.strip()
    registered = soup.find("td", headers="sa2").text.replace("\xa0", "")
    envelopes = soup.find("td", headers="sa3").text.replace("\xa0", "")
    valid = soup.find("td", headers="sa6").text.replace("\xa0", "")

    # Názvy stran a hlasy
    strany = [td.text.strip() for td in soup.find_all("td", class_="overflow_name")]
    hlasy = [td.text.replace("\xa0", "") for td in soup.find_all("td", class_="cislo", headers=lambda x: x and "t1sa2 t1sb3" in x)]

    data = {
        "code": code,
        "location": nazev_obce,
        "registered": registered,
        "envelopes": envelopes,
        "valid": valid
    }

    for i in range(len(strany)):
        data[strany[i]] = hlasy[i] if i < len(hlasy) else "0"

    return data

def save_csv(headers, rows, output_file):
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"Výsledky uloženy do {output_file}")

def main():
    url, output_file = validate_args(sys.argv)
    headers, rows = scrape_results(url)
    save_csv(headers, rows, output_file)

if __name__ == "__main__":
    main()