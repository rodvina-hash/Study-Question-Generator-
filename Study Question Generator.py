import csv

with open("store_sales.csv", newline="") as f:

    reader = csv.DictReader(f)

    for row in reader:

        print(row["item"], row["quantity"])