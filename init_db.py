# wines.py の内容から、データベース（wines.db）を作る
# wines.py を書き換えたら、もう一度実行すると反映される
import os
import sqlite3
from wines import wines

# このファイルと同じ場所に wines.db を作る
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wines.db")
db = sqlite3.connect(DB_PATH)

# 1. 古い表を消して、新しく作る
db.execute("DROP TABLE IF EXISTS wines")
db.execute("""
    CREATE TABLE wines (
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
        dry          INTEGER,               -- 甘辛（赤は空）
        tannin       INTEGER NOT NULL,      -- 渋み
        acidity      INTEGER NOT NULL,      -- 酸味
        body         INTEGER NOT NULL,      -- 重さ
        feature      TEXT NOT NULL,         -- 特徴
        food         TEXT NOT NULL          -- 合う料理（なければ空）
    )
""")

# 2. 1本ずつ入れる（"food" を書いていないワインは空にする）
for w in wines:
    db.execute("""
        INSERT INTO wines (name, type, country, region, region_guess,
                           lat, lng, grape, price,
                           dry, tannin, acidity, body, feature, food)
        VALUES (:name, :type, :country, :region, :region_guess,
                :lat, :lng, :grape, :price,
                :dry, :tannin, :acidity, :body, :feature, :food)
    """, {"food": "", **w})

# 3. 保存を確定する
db.commit()
db.close()
print(f"{len(wines)}本入れました")
