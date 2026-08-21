from flask import Flask, request, render_template, session, redirect
import sqlite3
from datetime import date
from database import init_db

app = Flask(__name__)
app.secret_key = "my-secret-key"




# =========================
# マネージャー画面
# =========================
@app.route("/")
def home():

    conn = sqlite3.connect("baseball.db")

    players = conn.execute(
        """
        SELECT
            p.player,
            p.grade,
            p.number,
            p.position,
            MIN(r.speed50)
        FROM players p
        LEFT JOIN records r
        ON p.player = r.player
        GROUP BY p.player
        ORDER BY p.grade ASC, p.number ASC
        """
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        players=players
    )

# =========================
# 選手画面
# =========================
@app.route("/player")
def player():

    if "player" not in session:
        return "ログインしていません"

    name = session["player"]

    conn = sqlite3.connect("baseball.db")

    # 測定履歴
    records = conn.execute(
    """
    SELECT id, player, speed50, pitching_speed, throw_distance, measurement_date
    FROM records
    WHERE player = ?
    ORDER BY measurement_date DESC
    """,
    (name,)
).fetchall()




    # 自己ベスト
    best_record = conn.execute(
        """
        SELECT speed50
        FROM records
        WHERE player = ?
        ORDER BY speed50 ASC
        LIMIT 1
        """,
        (name,)
    ).fetchone()

    # プロフィール
    profile = conn.execute(
        """
        SELECT player, grade, number, position
        FROM players
        WHERE player = ?
        """,
        (name,)
    ).fetchone()

    conn.close()

    if best_record:
        best_speed = best_record[0]
    else:
        best_speed = None

    return render_template(
        "player.html",
        player=name,
        records=records,
        best_speed=best_speed,
        profile=profile
    )


# =========================
# 選手一覧
# =========================

# =========================
# 選手一覧
# =========================
@app.route("/players")
def players():

    conn = sqlite3.connect("baseball.db")

    players = conn.execute(
        """
        SELECT
            p.player,
            p.grade,
            p.number,
            p.position,
            MIN(r.speed50)
        FROM players p
        LEFT JOIN records r
        ON p.player = r.player
        GROUP BY p.player
        ORDER BY p.grade ASC, p.number ASC
        """
    ).fetchall()

    conn.close()

    return render_template(
        "players.html",
        players=players
    )




# =========================
# 選手登録画面
# =========================
@app.route("/player/register")
def player_register():

    return render_template("player_register.html")




# =========================
# 選手詳細
# =========================
@app.route("/player/<name>")
def player_detail(name):

    conn = sqlite3.connect("baseball.db")

    profile = conn.execute(
        """
        SELECT player, grade, number, position
        FROM players
        WHERE player = ?
        """,
        (name,)
    ).fetchone()

    records = conn.execute(
        """
        SELECT id, player, speed50, pitching_speed, throw_distance, measurement_date
        FROM records
        WHERE player = ?
        ORDER BY measurement_date DESC
        """,
        (name,)
    ).fetchall()

    best_record = conn.execute(
        """
        SELECT speed50
        FROM records
        WHERE player = ?
        ORDER BY speed50 ASC
        LIMIT 1
        """,
        (name,)
    ).fetchone()

    conn.close()

    if best_record:
        best_speed = best_record[0]
    else:
        best_speed = None

    return render_template(
        "player_detail.html",
        profile=profile,
        records=records,
        best_speed=best_speed
    )




# =========================
# プロフィール編集画面
# =========================
@app.route("/player/<name>/edit", methods=["GET"])
def edit_profile(name):


    conn = sqlite3.connect("baseball.db")

    profile = conn.execute(
        """
        SELECT player, grade, number, position
        FROM players
        WHERE player = ?
        """,
        (name,)
    ).fetchone()

    conn.close()

    if profile is None:
        return "選手が見つかりません"

    return render_template(
        "profile_edit.html",
        profile=profile
    )





# =========================
# 測定結果の推移
# =========================
@app.route("/player/<name>/history")
def player_history(name):

    conn = sqlite3.connect("baseball.db")

    records = conn.execute(
        """
        SELECT measurement_date,
               speed50,
               pitching_speed,
               throw_distance
        FROM records
        WHERE player = ?
        ORDER BY measurement_date ASC
        """,
        (name,)
    ).fetchall()

    conn.close()

    return render_template(
        "measurement_history.html",
        player=name,
        records=records
    )










# =========================
# プロフィール更新
# =========================
@app.route("/player/<name>/edit", methods=["POST"])
def update_profile(name):

    data = request.json

    grade = int(data["grade"])
    number = int(data["number"])
    position = data["position"]

    conn = sqlite3.connect("baseball.db")

    conn.execute(
        """
        UPDATE players
        SET grade = ?,
            number = ?,
            position = ?
        WHERE player = ?
        """,
        (grade, number, position, name)
    )

    conn.commit()
    conn.close()

    return "プロフィールを更新しました"





   




# =========================
# ログイン画面
# =========================
@app.route("/login")
def login_page():
    return render_template("login.html")


# =========================
# 測定結果を登録
# =========================
@app.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    name = data["name"]
    speed50 = float(data["time"])

    pitching_speed = data.get("pitching_speed")
    throw_distance = data.get("throw_distance")

    # 入力されていれば数値に変換
    if pitching_speed:
        pitching_speed = float(pitching_speed)
    else:
        pitching_speed = None

    if throw_distance:
        throw_distance = float(throw_distance)
    else:
        throw_distance = None

    # =========================
    # 入力チェック
    # =========================

    # 50m走
    if speed50 < 3.00 or speed50 > 15.00:
        return "50m走は3.00秒〜15.00秒の範囲で入力してください", 400

    # 球速
    if pitching_speed is not None:
        if pitching_speed < 80 or pitching_speed > 170:
            return "球速は80〜170km/hの範囲で入力してください", 400

    # 遠投
    if throw_distance is not None:
        if throw_distance < 20 or throw_distance > 120:
            return "遠投は20〜120mの範囲で入力してください", 400

    # =========================
    # データベースに保存
    # =========================

    conn = sqlite3.connect("baseball.db")

    # 現在の自己ベスト
    best_record = conn.execute(
        """
        SELECT speed50
        FROM records
        WHERE player = ?
        ORDER BY speed50 ASC
        LIMIT 1
        """,
        (name,)
    ).fetchone()

    today = date.today().isoformat()

    # 新しい記録を保存
    conn.execute(
        """
        INSERT INTO records
        (player, speed50, pitching_speed, throw_distance, measurement_date)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            name,
            speed50,
            pitching_speed,
            throw_distance,
            today
        )
    )

    conn.commit()
    conn.close()

    # 確認用
    print("選手名:", name)
    print("50m走:", speed50)
    print("球速:", pitching_speed)
    print("遠投:", throw_distance)
    print("測定日:", today)

    # 自己ベスト更新
    if best_record is None or speed50 < best_record[0]:
        return "自己ベスト更新！"

    return "データを保存しました"
# =========================
# 測定結果を削除
# =========================

@app.route("/record/delete/<int:record_id>", methods=["POST"])
def delete_record(record_id):

    conn = sqlite3.connect("baseball.db")

    # 削除する記録の選手名を取得
    record = conn.execute(
        """
        SELECT player
        FROM records
        WHERE id = ?
        """,
        (record_id,)
    ).fetchone()

    # 測定記録を削除
    conn.execute(
        "DELETE FROM records WHERE id = ?",
        (record_id,)
    )

    conn.commit()
    conn.close()

    # 選手詳細ページへ戻る
    if record:
        return redirect("/player/" + record[0])

    return "測定記録が見つかりません"



# =========================
# プロフィール画面
# =========================
@app.route("/profile")
def profile_page():

    return render_template("profile.html")


# ======================
# プロフィール登録・編集
# ======================
@app.route("/profile", methods=["POST"])
def profile():

    data = request.json

    name = data["name"]
    position = data["position"]

    # 学年・背番号が数字かチェック
    try:
        grade = int(data["grade"])
        number = int(data["number"])
    except (ValueError, TypeError):
        return "学年と背番号には数字を入力してください", 400

    # 選手名チェック
    if not name.strip():
        return "選手名を入力してください", 400

    # 学年チェック
    if grade < 1 or grade > 3:
        return "学年は1〜3の範囲で入力してください", 400

    # 背番号チェック
    if number < 1 or number > 99:
        return "背番号は1〜99の範囲で入力してください", 400

    # ポジションチェック
    if not position.strip():
        return "ポジションを入力してください", 400

    conn = sqlite3.connect("baseball.db")

    conn.execute(
        """
        INSERT INTO players
        (player, grade, number, position)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(player)
        DO UPDATE SET
            grade = excluded.grade,
            number = excluded.number,
            position = excluded.position
        """,
        (name, grade, number, position)
    )

    conn.commit()
    conn.close()

    return "プロフィールを保存しました"


#=========================
# 選手の記録を検索
# ========================
@app.route("/records", methods=["POST"])
def records():

    data = request.json

    name = data["name"]

    conn = sqlite3.connect("baseball.db")

    record = conn.execute(
        """
        SELECT player, speed50
        FROM records
        WHERE player = ?
        """,
        (name,)
    ).fetchone()

    conn.close()

    if record:
        return {
            "player": record[0],
            "speed50": record[1]
        }

    return {
        "error": "記録が見つかりません"
    }


# =========================
# ログイン処理
# =========================
@app.route("/login", methods=["POST"])
def login():

    data = request.json

    name = data["name"]

    conn = sqlite3.connect("baseball.db")

    record = conn.execute(
        """
        SELECT player
        FROM records
        WHERE player = ?
        """,
        (name,)
    ).fetchone()

    conn.close()

    if record:

        session["player"] = name

        return {
            "success": True
        }

    return {
        "success": False
    }


# =========================
# ログアウト
# =========================
@app.route("/logout")
def logout():

    session.clear()

    return "ログアウトしました"

# =========================
# データベース初期化
# =========================
init_db()


# 佐藤を初期登録
conn = sqlite3.connect("baseball.db")

conn.execute(
    """
    INSERT OR IGNORE INTO players
    (player, grade, number, position)
    VALUES (?, ?, ?, ?)
    """,
    ("佐藤", 2, 7, "外野手")
)

conn.commit()
conn.close()


# =========================
# Flask起動
# =========================
if __name__ == "__main__":
    app.run(debug=True)