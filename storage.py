import csv


def save_to_csv(tenders, filename):
    with open(filename, "w", newline='', encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=tenders[0].keys())
        writer.writeheader()
        writer.writerows(tenders)
