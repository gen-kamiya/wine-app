import os
import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

# wines.db を、このファイルと同じ場所から探す
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wines.db")

# ---------- データベース ----------

def get_wines():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row  # 列の名前で取り出せるようにする
    rows = db.execute("SELECT * FROM wines ORDER BY id").fetchall()
    db.close()
    return [dict(row) for row in rows]

# ---------- 地図の画面 ----------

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

    # 1. 種類・予算が合うものだけ残す
    candidates = []
    for w in get_wines():
        if w["price"] <= budget and wine_type in ["", w["type"]]:
            candidates.append(w)

    # 2. 好みに近い順に並べて（同じなら安い順）、3本選ぶ
    candidates.sort(key=lambda w: (distance(w, want), w["price"]))
    return render_template("result.html", wines=candidates[:3])

if __name__ == "__main__":
    app.run(debug=True)
