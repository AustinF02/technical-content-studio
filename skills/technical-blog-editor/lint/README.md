# 技術記事の文章チェック

日本語は ja、英語は en を指定します。媒体名ではなく本文の言語で選びます。
HTMLは未対応。第2段階で本文抽出方式(案A)を検討

## 手動セットアップ

Bash と Node.js が必要です。テスト環境は Node.js 24.24.0、npm 11.21.3 です。
手動で許可した場合のみ、skills/technical-blog-editor/ から以下を実行します。

```bash
cd lint
npm install --ignore-scripts --no-package-lock --no-audit --no-fund
cd ..
```

直接依存は package.json の7件に固定しています。ロックファイルがないため間接依存は変動します。
Markdown解析には textlint の間接依存 @textlint/markdown-to-ast を用います。テスト時は16.2.1でした。
npm は間接依存 glob 13.0.7 に非推奨・脆弱性の警告を出しました。依存関係は導入前に確認してください。

## 実行

```bash
bash scripts/run_textlint.sh article.md ja
bash scripts/run_textlint.sh article.md en
```

.md、.markdown、.txt を受け付けます。設定と辞書のパスは実行スクリプトで解決します。
標準出力は JSON で、findings にルール名・メッセージ・優先度・元原稿上の行と列を返します。
終了値0は検査完了で、警告ありも含みます。2は実行不可または検査失敗です。
原稿は読み取り専用です。警告は選別し、強い警告も公開可否の判定には使用しません。

## 判定範囲

- 日本語は技術文書プリセットを使い、重複する文長ルールを無効化。冗長表現は内蔵分だけ使用します。著者の不確かさを保つため弱い表現の指摘を無効化しています。
- Intl.Segmenter で文を分割。日本語は検査用の文を句読点込みのUnicodeコードポイントで数え、101〜150文字は warning、151文字以上は strong を1件返します。
- 同じ段落の代表的な文末（「しました」「です」「ます」など）が3文続いた時点で警告します。全活用形の網羅や意味の判定はしません。
- 英語は isWordLike の語が41語以上で警告します。スペル、用語、大文字、受動態などは英語用ルールで検出します。
- 文長と文末は段落単位で検査します。見出しは文長と文末、句点不足の対象外です。
- Markdownのコード、引用ブロック、表、画像、リンク先を除外。URL、ARN、代表的なリソース識別子とコマンドはパターンで除外します。誤認防止のためコマンドや識別子にはコード記法、公式引用には引用ブロックを使ってください。未標識の引用や独自IDは完全には識別できません。
- 除外部分や空白の正規化により、原文と検査上の文字数は異なる場合があります。記事全体の長さはEditorの既存規定で判定します。

## 用語辞書

2026-12-16 に AWS 公式ガイドの各サービス紹介ページを開き、見出しの英字表記と照合しました。
日本語と英語の辞書は以下の5語の大文字・小文字を確認します。旧称の一括変換は行いません。
追加時は公式表記と日付を確認し、両辞書とこの一覧を揃えてください。

- [AWS Lambda](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)
- [Amazon S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [Amazon DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html)
- [Amazon CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)
- [Amazon API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html)
