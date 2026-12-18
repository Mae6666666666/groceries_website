from flask import Flask, render_template, abort, jsonify, request, session, redirect, url_for
import os
import pymysql

app = Flask(__name__)
# Needed so Flask can sign the session cookie that stores the basket.
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")


def get_db():
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        cursorclass=pymysql.cursors.DictCursor, 
    )


@app.route("/")
@app.route("/homepage")
def homepage():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, price, image FROM foods")
        foods = cur.fetchall()
    conn.close()
    return render_template("homepage.html", foods=foods)


@app.route("/item/<int:item_id>")
def view_item(item_id):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, price, image FROM foods WHERE id = %s", (item_id,))
        food = cur.fetchone()
    conn.close()
    if food is None:
        abort(404)
    return render_template("view_item.html", food=food)

# The basket lives in the session as {"item_id": quantity}, e.g. {"1": 2, "4": 1}.
# (Keys are strings because the session is stored as JSON.)

@app.route("/basket/add/<int:item_id>", methods=["POST"])
def add_to_basket(item_id):
    basket = session.get("basket", {})
    key = str(item_id)
    basket[key] = basket.get(key, 0) + 1
    session["basket"] = basket  # reassign so Flask knows the session changed
    return redirect(url_for("basket"))


@app.route("/basket/remove/<int:item_id>", methods=["POST"])
def remove_from_basket(item_id):
    basket = session.get("basket", {})
    basket.pop(str(item_id), None)
    session["basket"] = basket
    return redirect(url_for("basket"))


@app.route("/basket")
def basket():
    basket = session.get("basket", {})
    items = []
    total = 0
    if basket:
        ids = [int(i) for i in basket]
        placeholders = ", ".join(["%s"] * len(ids))
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT id, name, price, image FROM foods WHERE id IN ({placeholders})",
                ids,
            )
            foods = cur.fetchall()
        conn.close()
        for food in foods:
            qty = basket[str(food["id"])]
            line_total = food["price"] * qty
            total += line_total
            items.append({**food, "quantity": qty, "line_total": line_total})
    return render_template("basket_page.html", items=items, total=total)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
