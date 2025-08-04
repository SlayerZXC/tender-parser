import argparse
import csv
from fetch import fetch_tenders

def save_to_csv(tenders, filename):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["number", "goods", "link", "buyer", "category", "publish_date", "end_date", "details"])
        writer.writeheader()
        writer.writerows(tenders)

def main():
    parser = argparse.ArgumentParser(description="Fetch tenders from B2B-Center")
    parser.add_argument("--max", type=int, default=100, help="Maximum number of tenders to fetch")
    parser.add_argument("--output", type=str, default="tenders.csv", help="Output CSV file")
    args = parser.parse_args()

    tenders = fetch_tenders(args.max)
    if tenders:
        save_to_csv(tenders, args.output)
        print(f"Saved {len(tenders)} tenders to {args.output}")
    else:
        print("No tenders found.")

if __name__ == "__main__":
    main()