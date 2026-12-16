技術ブログの Markdown 原稿と画像を管理します。
`git add` の後に `scripts/check.sh` を実行する。
任意のフック設定はリポジトリのルートで `ln -s ../../scripts/check.sh .git/hooks/pre-commit` を実行する。
