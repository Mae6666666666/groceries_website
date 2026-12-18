import pandas as pd

CSV_PATH = "static/grocery_products.csv"
SQL_PATH = "db_stuff/002_add_foods.sql"


def sql_text(value):
    # Wrap text in single quotes, doubling any ' inside it (e.g. Ben's -> 'Ben''s')
    return "'" + str(value).replace("'", "''") + "'"


# Read the whole CSV into a table (a "DataFrame")
foods = pd.read_csv(CSV_PATH)

lines = []
for _, row in foods.iterrows():
    lines.append(
        "    ({id}, {name}, {category}, {unit}, {price:.2f}, {image_url}, {image_licence})".format(
            id=int(row["id"]),
            name=sql_text(row["name"]),
            category=sql_text(row["category"]),
            unit=sql_text(row["unit"]),
            price=float(row["price"]),
            image_url=sql_text(row["image_url"]),
            image_licence=sql_text(row["image_licence"]),
        )
    )

with open(SQL_PATH, "w", encoding="utf-8") as f:
    f.write("-- Made by csv_to_sql.py from static/grocery_products.csv. Don't edit by hand.\n")
    f.write("INSERT INTO foods (id, name, category, unit, price, image_url, image_licence) VALUES\n")
    f.write(",\n".join(lines))
    f.write(";\n")

print(f"Wrote {len(foods)} foods to {SQL_PATH}")