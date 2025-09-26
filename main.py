import requests
from selectolax.lexbor import LexborHTMLParser, LexborNode


def get_html() -> LexborHTMLParser:
    response = requests.get(
        "https://www.sih.gov.in/sih2025PS", headers={"User-Agent": "curl/8.14.1"}
    )
    response.raise_for_status()
    return LexborHTMLParser(response.text)


def print_to_markdown(data: list[dict], output_file: str = "output.md"):
    if not data:
        print("No data to write to Markdown.")
        return

    headers = [
        "S.No",
        "PSID",
        "Organization",
        "Category",
        "Theme",
        "Department",
        "Description",
        "Title",
        "Submissions",
        "Deadline",
    ]
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("| " + " | ".join(headers) + " |\n")
        f.write("| " + " | ".join(["---"] * len(headers)) + " |\n")

        for item in data:
            row = [
                item["sno"],
                item["psid"],
                item["org"].replace("|", "\\|"),
                item["category"],
                item["theme"],
                item["department"],
                item["description"].replace("\n", "<br>").replace("|", "\\|"),
                item["title"].replace("|", "\\|"),
                item["submissions"],
                item["deadline"],
            ]
            f.write("| " + " | ".join(row) + " |\n")
    print(f"written: {output_file}")


def parse_tr(tr: LexborNode) -> dict | None:
    tds = tr.css("td")
    if len(tds) <= 1:
        return None
    # for idx, id in enumerate(tds):
    #     print(f"{idx}->", id.text(strip=True))
    return {
        "sno": tds[0].text(strip=True),
        "psid": tds[14].text(strip=True),
        "org": tds[1].text(strip=True),
        "category": tds[8].text(strip=True),
        "theme": tds[9].text(strip=True),
        "department": tds[7].text(strip=True),
        "description": tds[5].text().replace("\n", "_").strip().replace("_", "\n"),
        "title": tds[2].css_first("a").text(strip=True).strip("\n").split("×")[0],
        "submissions": tds[15].text(strip=True),
        "deadline": tds[17].text(strip=True),
    }


def main():
    cont = get_html().css("#dataTablePS > tbody:nth-child(2)")
    rows = cont[0].css("tr")
    data = [parse_tr(row) for row in rows]
    items = []
    for item in data:
        if item:
            items.append(item)

    print_to_markdown(items)


if __name__ == "__main__":
    main()
