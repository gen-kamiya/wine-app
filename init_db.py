# wines.py の39本を、データベース（wines.db）に入れる。最初に1回だけ実行する
import sqlite3
from wines import wines

db = sqlite3.connect("wines.db")

# 1. 表を作る（もうあれば何もしない）
db.execute("""
    CREATE TABLE IF NOT EXISTS wines (
        id           INTEGER PRIMARY KEY,   -- 番号（自動で付く）
        name         TEXT NOT NULL,         -- 名前
        type         TEXT NOT NULL,         -- 赤・白・泡
        country      TEXT NOT NULL,         -- 国
        region       TEXT NOT NULL,         -- 産地
        region_guess INTEGER NOT NULL,      -- 産地が推定なら1
        lat          REAL NOT NULL,         -- 緯度
        lng          REAL NOT NULL,         -- 経度
        grape        TEXT NOT NULL,         -- 品種
        price        INTEGER NOT NULL,      -- 税込価格
        in_stock     INTEGER NOT NULL,      -- 在庫ありなら1
        dry          INTEGER,               -- 甘辛（赤は空）
        tannin       INTEGER NOT NULL,      -- 渋み
        acidity      INTEGER NOT NULL,      -- 酸味
        body         INTEGER NOT NULL,      -- 重さ
        feature      TEXT NOT NULL,         -- 特徴
        food         TEXT NOT NULL DEFAULT ''  -- 合う料理（あとで入れる）
    )
""")

# 2. まだ空のときだけ、39本を入れる
count = db.execute("SELECT COUNT(*) FROM wines").fetchone()[0]
if count > 0:
    print(f"もう{count}本入っているので、何もしませんでした")
else:
    for w in wines:
        db.execute("""
            INSERT INTO wines (name, type, country, region, region_guess,
                               lat, lng, grape, price, in_stock,
                               dry, tannin, acidity, body, feature)
            VALUES (:name, :type, :country, :region, :region_guess,
                    :lat, :lng, :grape, :price, :in_stock,
                    :dry, :tannin, :acidity, :body, :feature)
        """, w)
    db.commit()  # ここで保存が確定する
    print(f"{len(wines)}本入れました")

db.close()
