import sqlite3
from flask import Flask, render_template, request, redirect, abort

app = Flask(__name__)

# ---------- データベースの道具 ----------

def open_db():
    db = sqlite3.connect("wines.db")
    db.row_factory = sqlite3.Row  # 列の名前で取り出せるようにする
    return db

def get_wines():
    db = open_db()
    rows = db.execute("SELECT * FROM wines ORDER BY id").fetchall()
    db.close()
    return [dict(row) for row in rows]

# SQLを1つ実行して保存する
def run(sql, values):
    db = open_db()
    db.execute(sql, values)
    db.commit()
    db.close()

# 入力欄の内容を、データベースに入れる形に直す
def read_form():
    f = request.form
    wine = {}
    for key in ["name", "type", "country", "region", "grape", "feature", "food"]:
        wine[key] = f.get(key, "").strip()
    try:
        for key in ["price", "tannin", "acidity", "body"]:
            wine[key] = int(f[key])
        wine["lat"] = float(f["lat"])
        wine["lng"] = float(f["lng"])
        wine["dry"] = None if wine["type"] == "赤" else int(f["dry"])
    except ValueError:
        abort(400, "数字の欄に、数字ではないものが入っています")
    wine["in_stock"] = 1 if "in_stock" in f else 0
    wine["region_guess"] = 1 if "region_guess" in f else 0

    # おかしな値が入らないように確認する
    levels = [wine["tannin"], wine["acidity"], wine["body"], wine["dry"] or 1]
    if not wine["name"] or not wine["country"] or wine["type"] not in ["赤", "白", "泡"]:
        abort(400, "名前・種類・国を確認してください")
    if any(n < 1 or n > 5 for n in levels) or wine["price"] < 0:
        abort(400, "味は1〜5、価格は0以上にしてください")
    if not (-85 <= wine["lat"] <= 85 and -180 <= wine["lng"] <= 180):
        abort(400, "緯度と経度を確認してください")
    return wine

# ---------- お客さん用の画面 ----------

@app.get("/")
def index():
    return render_template("index.html", wines=get_wines())

# ---------- ワイン診断 ----------

# 質問の画面
@app.get("/quiz")
def quiz():
    return render_template("quiz.html")

# 好みとワインの差を計算する（小さいほど好みに近い）
def distance(wine, want):
    total = 0
    for key, level in want.items():
        total += abs(wine[key] - level)
    return total

# 結果の画面
@app.get("/quiz/result")
def quiz_result():
    a = request.args
    wine_type = a.get("type", "")
    try:
        budget = int(a["budget"])
        want = {"body": int(a["body"]), "acidity": int(a["acidity"])}
        if wine_type == "赤":
            want["tannin"] = int(a["tannin"])
        elif wine_type in ["白", "泡"]:
            want["dry"] = int(a["dry"])
    except (KeyError, ValueError):
        return redirect("/quiz")  # 答えが足りなければ最初から

    # 1. 在庫・種類・予算が合うものだけ残す
    candidates = []
    for w in get_wines():
        if w["in_stock"] and w["price"] <= budget and wine_type in ["", w["type"]]:
            candidates.append(w)

    # 2. 好みに近い順に並べて（同じなら安い順）、3本選ぶ
    candidates.sort(key=lambda w: (distance(w, want), w["price"]))
    return render_template("result.html", wines=candidates[:3])

# ---------- 管理用の画面 ----------

# 一覧
@app.get("/admin")
def admin():
    return render_template("admin.html", wines=get_wines())

# 登録：入力画面を出す
@app.get("/admin/new")
def new_wine():
    return render_template("form.html", wine=None, wines=get_wines())

# 登録：保存する（INSERT）
@app.post("/admin/new")
def create_wine():
    run("""
        INSERT INTO wines (name, type, country, region, region_guess,
                           lat, lng, grape, price, in_stock,
                           dry, tannin, acidity, body, feature, food)
        VALUES (:name, :type, :country, :region, :region_guess,
                :lat, :lng, :grape, :price, :in_stock,
                :dry, :tannin, :acidity, :body, :feature, :food)
    """, read_form())
    return redirect("/admin")

# 編集：今の内容が入った入力画面を出す
@app.get("/admin/<int:wine_id>/edit")
def edit_wine(wine_id):
    db = open_db()
    row = db.execute("SELECT * FROM wines WHERE id = ?", [wine_id]).fetchone()
    db.close()
    if row is None:
        abort(404)
    return render_template("form.html", wine=dict(row), wines=get_wines())

# 編集：保存する（UPDATE）
@app.post("/admin/<int:wine_id>/edit")
def update_wine(wine_id):
    wine = read_form()
    wine["id"] = wine_id
    run("""
        UPDATE wines
        SET name = :name, type = :type, country = :country, region = :region,
            region_guess = :region_guess, lat = :lat, lng = :lng,
            grape = :grape, price = :price, in_stock = :in_stock,
            dry = :dry, tannin = :tannin, acidity = :acidity, body = :body,
            feature = :feature, food = :food
        WHERE id = :id
    """, wine)
    return redirect("/admin")

# 在庫あり・品切れを切り替える（UPDATE）
@app.post("/admin/<int:wine_id>/stock")
def toggle_stock(wine_id):
    run("UPDATE wines SET in_stock = 1 - in_stock WHERE id = ?", [wine_id])
    return redirect("/admin")

# 削除する（DELETE）
@app.post("/admin/<int:wine_id>/delete")
def delete_wine(wine_id):
    run("DELETE FROM wines WHERE id = ?", [wine_id])
    return redirect("/admin")

if __name__ == "__main__":
    app.run(debug=True)
