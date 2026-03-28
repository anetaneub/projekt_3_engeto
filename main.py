"""
main.py: třetí projekt do Engeto Online Python Akademie

author: Aneta Pípalová  
email: anetaneub@seznam.cz
"""
import sys
import csv

import requests
from bs4 import BeautifulSoup


def validate_args(args):
    if len(args) != 3:
        print("Chyba: Zadejte 2 argumenty: odkaz a název výstupního souboru.")
        sys.exit(1)
        
    url, output_file = args[1], args[2]
    
    if not url.startswith("http"):
        print("Chyba: První argument musí být platný odkaz (URL).")
        sys.exit(1)
        
    return url, output_file


def get_soup(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)

    if not response.ok:
        raise Exception("❌ Nepodařilo se načíst stránku.")

    return BeautifulSoup(response.text, "html.parser")


def parse_location(soup):
    tag = soup.find("h3")
    if not tag:
        raise Exception("❌ Nepodařilo se najít název obce.")

    return tag.text.split(":")[1].strip()


def parse_basic_data(soup):
    return {
        "code": soup.find("td", class_="cislo").text.strip(),
        "registered": soup.find("td", headers="sa2").text.replace("\xa0", ""),
        "envelopes": soup.find("td", headers="sa3").text.replace("\xa0", ""),
        "valid": soup.find("td", headers="sa6").text.replace("\xa0", ""),
    }


def parse_parties(soup):
    names = [td.text.strip() for td in soup.find_all("td", class_="overflow_name")]

    votes = [
        td.text.replace("\xa0", "")
        for td in soup.find_all(
            "td",
            class_="cislo",
            headers=lambda x: x and "t1sa2 t1sb3" in x,
        )
    ]

    result = {}

    for i, name in enumerate(names):
        result[name] = votes[i] if i < len(votes) else "0"

    return result


ef scrape_results(url):
    soup = get_soup(url)

    location = parse_location(soup)
    basic_data = parse_basic_data(soup)
    parties = parse_parties(soup)

    data = {
        "code": basic_data["code"],
        "location": location,
        "registered": basic_data["registered"],
        "envelopes": basic_data["envelopes"],
        "valid": basic_data["valid"],
        **parties,
    }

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
    
