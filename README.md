# 野球部タレントマネジメントシステム

高校野球部の選手情報や測定記録を管理するWebアプリです。

FlaskとSQLiteを使用して、選手の登録・ログイン・プロフィール管理・測定記録の確認などを行えるようにしています。

## 概要

野球部の選手情報や50m走などの測定記録をWeb上で管理することを目的として開発しました。

## 主な機能

- 選手ログイン
- ログアウト
- 選手登録
- 選手一覧表示
- 選手プロフィール表示
- プロフィール編集
- 50m走の記録登録
- 測定履歴の表示
- 自己ベストの表示
- SQLiteによるデータ管理
- Flask Sessionによるログイン状態の管理

## 使用技術

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Git
- GitHub

## ディレクトリ構成

```text
baseball-manager/
├── app.py
├── database.py
├── static/
│   └── style.css
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── measurement_history.html
│   ├── player.html
│   ├── player_detail.html
│   ├── player_register.html
│   ├── players.html
│   ├── profile.html
│   └── profile_edit.html
└── .gitignore
