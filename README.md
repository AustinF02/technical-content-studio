# Technical Content Studio

[![日本語](https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-24292F?style=for-the-badge)](#日本語) [![English](https://img.shields.io/badge/English-24292F?style=for-the-badge)](#english) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 日本語

### 概要

技術の検証メモから技術記事や PowerPoint 資料を作成できます。書きかけの記事があれば、原稿の校閲から始められます。

### セットアップ

[リポジトリ](https://github.com/AustinF02/technical-content-studio)の読み取り権限を確認し、使うツールに合わせて下のプロンプトを貼り付けてください。

#### Codex (CLI / IDE / ChatGPT デスクトップアプリ内の Codex)

```
https://github.com/AustinF02/technical-content-studio を一時ディレクトリにクローンし、skills/ の中の aws-technical-content-studio と technical-blog-editor の2つのフォルダを、$HOME/.agents/skills/ にコピーしてください。
- 2つは同じ階層に並べてください(互いに ../ で参照します)。
- 同名のフォルダがすでにある場合は、上書きせず、私に確認してください。
- 認証情報や個人情報を、ファイルに書かないでください。
- コピー後に、2つのスキルが使える状態か確認してください。確認できなければ「未確認」と報告し、Codex の再起動を案内してください。
```

#### Claude Code

```
https://github.com/AustinF02/technical-content-studio を一時ディレクトリにクローンし、skills/ の中の aws-technical-content-studio と technical-blog-editor の2つのフォルダを、~/.claude/skills/ にコピーしてください。
- 2つは同じ階層に並べてください(互いに ../ で参照します)。
- 同名のフォルダがすでにある場合は、上書きせず、私に確認してください。
- コピー後に /reload-skills を実行して、2つのスキルが一覧に出るか確認してください。出なければ「未確認」と報告してください。
```

#### Kiro

```
https://github.com/AustinF02/technical-content-studio を一時ディレクトリにクローンし、skills/ の中の aws-technical-content-studio と technical-blog-editor の2つのフォルダを、~/.kiro/skills/ にコピーしてください。
- 2つは同じ階層に並べてください(互いに ../ で参照します)。
- 同名のフォルダがすでにある場合は、上書きせず、私に確認してください。
- コピー後に、2つのスキルが使える状態か確認してください。確認できなければ「未確認」と報告し、Kiro の再起動を案内してください。
```

このリポジトリでの Kiro への取り込みは未検証です。

#### ChatGPT

ChatGPT のスキルは、Codex と同じ形式(`SKILL.md` を含むフォルダ)です。スキルの追加方法は、お使いのプランと画面によって異なります。OpenAI の公式ドキュメントで、現在の手順を確認してください。このリポジトリでは、ChatGPT への取り込みは未検証です。

#### Quick (Web 版)

Quick の Web 版に2つのスキルを保存し、実際にブログ記事の作成に使いました。以下はその手順をもとにまとめたプロンプトです。すでに両方のスキルを利用できる場合は、再登録は不要です。

```
https://github.com/AustinF02/technical-content-studio の skills/ にある aws-technical-content-studio と technical-blog-editor を、私のスキルとして保存してください。
- 同名のスキルがある場合は、上書きせず、私に確認してください。
- 両方の SKILL.md と、references/・assets/ 内の全ファイルを取得し、内容が途中で切れていないか確認してください。
- 保存前に認証情報や個人情報が含まれていないか確認し、ファイルには書き込まないでください。
- Web 版では ../ に依存しないように、各スキルに必要な参照ファイルを同梱してください。相手の SKILL.md への参照は、そのスキルを名前で読み込む指示に置き換えてください。
- 保存形式に必要な見出しは追加し、参照の調整以外は元の本文を変更しないでください。
- scripts/ と textlint は取り込み対象から外してください。ほかに取り込めなかったものも含めて、何が使えないか、記事作成や校閲にどう影響するかを報告してください。
- 保存後に2つのスキルをそれぞれ読み込み、結果を報告してください。確認できないものは「未確認」としてください。
- 私が指示するまで、公開・共有はしないでください。
```

#### Quick (デスクトップアプリ・参考)

フォルダのコピーで取り込めるかどうかと、保存先は未確認です。アプリの設定でローカルのスキル用フォルダを確認できた場合に限り、`【Quick のスキル用フォルダ】` を実際のパスに置き換えてください。

```
https://github.com/AustinF02/technical-content-studio を一時ディレクトリにクローンし、skills/ の中の aws-technical-content-studio と technical-blog-editor の2つのフォルダを、【Quick のスキル用フォルダ】 にコピーしてください。
- 2つは同じ階層に並べてください(互いに ../ で参照します)。
- 同名のフォルダがすでにある場合は、上書きせず、私に確認してください。
- 認証情報や個人情報を、ファイルに書かないでください。
- コピー後に、2つのスキルが使える状態か確認してください。確認できなければ「未確認」と報告し、Quick の再起動を案内してください。
```

### 2つのスキルの使い分け

| スキル | こんなときに | 主な作業 |
|---|---|---|
| [`aws-technical-content-studio`](skills/aws-technical-content-studio/SKILL.md) | メモから記事や発表資料を作りたい | AWS 公式資料の調査、執筆、媒体別の整形、スライドや LT 原稿の作成 |
| [`technical-blog-editor`](skills/technical-blog-editor/SKILL.md) | 既存の記事を公開前に見直したい | 技術的な整合性、表記、読みやすさ、SEO の確認と修正理由の説明 |

新規記事では Studio が Editor と連携します。既存の原稿は Editor に直接渡せます。

#### ブログの執筆・校閲フロー

```mermaid
flowchart TD
    A["テーマや検証メモ"] --> B["Studio が公式資料を調査"]
    B --> C["初稿を最後まで執筆"]
    C --> D["技術レビュー"]
    E["既存の原稿"] --> D
    D --> F["Editor が校閲・修正"]
    F --> G["事実・出典・機密情報の最終確認"]
    G --> H["本文と校閲結果を分けて出力"]
```

記事は全体像から検証の詳細に進み、冒頭の問いに戻ります。全文を依頼すると、チャットに **本文、校閲結果、半角スペース区切りのタグ5個、タイトル3案** の順に出力します。各タイトルに推薦理由を1文添えます。Google Docs・Word・PDF は明示指定時のみ作成します。

| 投稿先 | 本文の形式 | 特徴 |
|---|---|---|
| はてなブログ | HTML + CSS | 冒頭の `aws-box` と長いコード用の `aws-code-details`。挨拶には公開可能な会社名・部署名・氏名を指定してください。 |
| Qiita | Markdown | 注意書きの種類を使い分け、リンクカードに対応します。 |
| Medium | 英語 Markdown | 内容に応じて構成を選びます。 |

はてなと Medium では、本文とは別に120〜150文字の説明文を添えます。[媒体別の書式](skills/aws-technical-content-studio/references/platforms.md)と[執筆・校閲の方針](skills/aws-technical-content-studio/references/editorial-preferences.md)も参照してください。

#### PowerPoint・LT の作成フロー

```mermaid
flowchart TD
    A["記事や検証メモ"] --> B["対象者・持ち時間・伝えたい結論を整理"]
    B --> C{"依頼した形式"}
    C -->|構成案| D["各スライドの要点・図・秒数"]
    C -->|LT 原稿| E["持ち時間に合わせた原稿と所要時間の目安"]
    C -->|PowerPoint| P["希望の配色を確認"]
    P --> F["結果や具体例に合う図表を選択"]
    F --> G["編集可能なスライドを作成"]
    G --> H["数値・出典・機密情報・レイアウトを確認"]
    H --> I["資料を納品"]
```

ブログを先に書く必要はありません。検証メモをそのまま使えます。[スライドのデザイン](skills/aws-technical-content-studio/references/presentations.md#powerpoint-design)は作成時に希望の配色を確認します。色やテンプレートを指定済みなら、そのまま使います。「おまかせ」も選べます。構成案や LT 原稿のみの場合、配色の確認はありません。主な結果は大きな数値で示し、具体例には編集可能な表を使います。

**LT 原稿は希望の持ち時間に合わせて作成できます。** 5分、7分、10分など、発表時間を指定してください。指定がない場合は3分を目安にします。

**スライド作成例（モランディ配色）**

![架空のビルド時間の比較。依存関係のキャッシュにより、40分から10分に短縮した例。](assets/sample-slide-ja.png)

#### 技術レビューと公開前の確認

- 重要な技術的主張に、`DOCUMENTED` / `TESTED` / `INFERRED` / `UNVERIFIED` の証拠ラベルを内部で付けます。公式の仕様と、自分の環境での実測を、別の文で書きます。
- 根拠のない「問題なく動作しました」などを書かせません。
- レビューの指摘に P0〜P3 の重大度を付けます。公開をブロックするのは P0 と P1 だけです。修正とレビューの往復は最大2回です。
- 既存記事の校閲では、原則として文字数を元の ±10% 以内に保ちます。コードの意味は、頼まれない限り変えません。
- 公開前に、認証情報、AWSアカウントID、社内情報が含まれていないか確認します。
- 公開は、明示的な依頼があるときだけ行います。

### 使い方のプロンプト

スキル名を明示すると、確実に呼び出せます(Codex は `$`、ChatGPT は `@`、Claude Code は名前の言及)。

新しい記事を書く:

```
aws-technical-content-studio を使って、「Amazon S3 のバージョニング」について、Qiita 向けの記事を書いてください。
私のメモは以下です。実行ログがあるものだけ、動作結果として書いてください。
(メモを貼る)
```

既存の記事を校閲する:

```
technical-blog-editor を使って、次の記事を校閲してください。修正後の全文、主な修正点3〜5件、約120文字のメタ説明を出してください。長さは元の ±10% 以内にしてください。
(記事を貼る)
```

文章チェックの結果も欲しいとき(textlint を入れた環境のみ):

```
technical-blog-editor で全文校閲し、textlint の結果も報告してください。
```

検証メモからスライドを作る

```
aws-technical-content-studio を使い、この検証メモから結果と具体例を示す編集可能な PowerPoint 資料を2枚作ってください。
(メモを貼る)
```

持ち時間を指定して LT 原稿を作る

```
aws-technical-content-studio を使って、この記事から初学者向けの7分間の LT 原稿を作ってください。導入と締めを含め、各パートの時間配分も示してください。
(記事を貼る)
```

### 構成

```
skills/
  aws-technical-content-studio/   SKILL.md、references/、assets/、scripts/
  technical-blog-editor/          SKILL.md、lint/(textlint設定)、scripts/
plugin.json, .codex-plugin/       プラグインとして配布するときの設定
.kiro/steering/                   Kiro 用の steering(AGENTS.md と2つのスキルを参照)
scripts/check.sh                  コミット前の検査(秘密情報、禁止語)
```

2つのスキルは、互いのファイルを `../` で参照します。ローカルにコピーする場合は、**2つのフォルダを同じ階層に置いてください。**

### textlint(任意)

日本語・英語の文章チェックです。Node.js と手動のインストールが必要です。入っていなければ「textlint未実行」と報告されるだけで、校閲は止まりません。手順は `skills/technical-blog-editor/lint/README.md` を見てください。はてな HTML は未対応です。

### 注意

- AI の出力は、公開前に必ず自分で確認してください。
- 実行できなかった検証は「未実行」と報告する設計です。AI の報告だけで、検証済みと判断しないでください。
- 個人の文体やプロフィールは、含めていません。必要なら、自分の文章サンプルや指示を、依頼に添えてください。

### 著者設定を始める・再開する

インストールや clone だけでは初期設定も保存も実行しません。チャットで
「著者設定を始めたい」「初期設定を再開」「今回はスキップ」と伝えてください。
最初の本格的な執筆では、結果に関係する未回答項目を最初は最大3問だけ確認します。
各質問は3つの候補と別の自由記述欄です。`1B 2A` の一括回答も可能です。
タグだけ・軽微な校正・十分な指示がある翻訳には設定を挟みません。
既存の回答や今回の明示指示は再質問しません。保存できない環境ではセッション内だけに適用します。

> ユーザー: 日本語の技術ブログ向けに設定したい。文体は客観的に。
> スキル: 主な読者は？ A. 初学者。B. 実務に携わるエンジニア。
> C. 経験豊富な専門家・アーキテクト。自由記述、スキップもできます。
> ユーザー: B。今回は保存せず、この会話だけで使って。

共有の[設定契約](tests/personalization/CONTRACT.md)と
[初期設定](skills/aws-technical-content-studio/references/onboarding.md)を両スキルが使います。
`schema_version: 1` の設定範囲は `defaults` / `languages` / `platforms` / `projects`。
優先順位は今回の明示指示 → 文書固有 → 承認済みプロジェクト → 媒体 → 言語 → 全般 →
既存の既定値です。安全性・機密性・事実の正確さを設定で無効にできません。

### 私的プロフィール・文例・フィードバック

ユーザーが許可した私的な保存先だけを使います。公開リポジトリへ実データを置かず、
無関係な履歴を探索せず、人格や属性を推測しません。通常は XDG_CONFIG_HOME または
ユーザー設定領域内の `technical-content-studio` にある既定プロフィール1件だけを、通常の本格的な依頼で自動読み取りします。ディレクトリ探索や呼び出し時の作成・書き込みはしません。保存先を毎回指定する必要はありません。読み取りを拒否する場合は `--session-only` でセッション内に限定できます。保存は明示同意後だけで、対応するローカルPOSIX環境では承認された設定ディレクトリを0700、ファイルを0600で扱います。無効・危険・利用不能なプロフィールは原本を保ち、UNVERIFIED として今回の明示指示へ戻ります。ホストメモリの汎用連携は未対応です。
Windows のパス計算はテスト対象、実機 ACL と書き込みは未確認です。
Python が使える場合の読み取り専用例（`PRIVATE_PROFILE_PATH` は許可済みの保存先を指定）:

```sh
python3 -B skills/aws-technical-content-studio/scripts/validate_profile.py --profile "$PRIVATE_PROFILE_PATH"
python3 -B skills/aws-technical-content-studio/scripts/resolve_preferences.py --profile "$PRIVATE_PROFILE_PATH" --language ja --platform qiita
```

この設定CLIの出力は私的なアプリデータになり得るため、公開ログへ貼り付けないでください。
「自分の文章に合わせて」と頼む場合は、公開URL・貼り付けた文面/文書・許可した既存文例の
3候補から選べます。観察・推定・承認済み・不確かを区別し、提案を確認するまで推定を保存しません。
未承認の AI 原稿、公式資料、第三者の文章は本人の文体や経歴の根拠にしません。

訂正は今回だけの修正、事実訂正、一時例外、将来の設定候補などに分類します。
独立した2回で候補、3回で承認提案が既定ですが、候補は自動承認されません。
同じ事象を重複加算せず、拒否した候補を繰り返し提案しません。
「この設定を確認・承認・拒否・編集・除去」と範囲を指定できます。
保存には明示許可と実際の成功が必要です。詳しくは[編集メモリ](skills/aws-technical-content-studio/references/editorial-memory.md)。

インポート/エクスポートは、指定した私的なコピーを検証し、内容と範囲を確認してから行います。
既存状態の置換には現在の SHA-256 と明示許可が必要です。CLI の `save-profile` / `record` /
`approve` / `reject` / `edit` / `remove`、`--authorize-change`、`--authorize-write` は契約を参照してください。
既定ではセッション内処理だけです。リセットは選択した設定だけを除去し、ファイル削除や
全データ初期化は行いません。不正な設定・旧スキーマは原本を保持し、自動移行しません。
復旧は検証した私的コピーと新しいダイジェストで許可された置換を行います。
自動バックアップはありません。保存不能なら保存済みとは言わず、セッション内に戻します。

### 最終成果物の Quality Gate

Python標準ライブラリだけで Markdown のコード、リンク、既存の長さ、指定したタグ・表現を検査します。
最後の変更後の本文を入力し、途中稿の合格を最終稿へ流用しません。元の記事を変更しません。
次の例は標準入力だけを使い、記事ファイルを作りません。

```sh
printf '%s' '{"original":"# Note\nObserved behavior.","revised":"# Note\nObserved behavior.","config":{"schema_version":1}}' | python3 -B skills/technical-blog-editor/scripts/validate_revision.py --stdin --format json
```

この例の結果は `status: PASS`、終了コード0です。結果には `checks` と `disabled_checks` が含まれます。
PASS/WARN/FAIL/UNVERIFIED と終了コード0（ブロックなし）/1（違反）/2（入力・設定エラー）/
3（必須確認不能）を区別します。無効化した検査は別表示です。
既定の ±10% は従来どおり表示コードも含む非空白文字数です。別の測り方は明示許可が必要です。
HTML、完全な CommonMark、事実の根拠、本人らしさ、機密性は自動合格を保証しません。
textlint は従来の任意の別工程です。Quality Gate 内で有効にすると UNVERIFIED となり、
実際の textlint 実行結果とは別です。Pythonなしでは手動で比較し、未完了は未確認と報告します。
[対応範囲と設定](skills/technical-blog-editor/references/quality-gate.md)・
[最終検証](skills/technical-blog-editor/references/final-verification.md)を参照してください。

### ホストの対応状況と移行

公式資料の確認日: **2026-12-26**。公式の機能説明、リポジトリの導入例、実行証拠を区別します。
上記のコピー用プロンプトはリポジトリの案内であり、全ホストでの導入成功を示しません。

| 環境 | 公式に文書化された機能・出典 | この変更で実際に検証した範囲 | 想定フォールバック・未確認/未対応 |
|---|---|---|---|
| Codex CLI / IDE / desktop | [OpenAI Build skills](https://learn.chatgpt.com/docs/build-skills): SKILL.md、補助資料、任意スクリプト、明示/自動呼び出し | このローカル Orca セッションの Python CLI・合成回帰のみ | 各製品への導入、対になった `../` 参照、3候補ネイティブUI、私的設定の永続化は UNVERIFIED。実行不可ならテキスト質問・手動検査・セッション設定 |
| Claude Code ローカル | [Claude Code Skills](https://code.claude.com/docs/en/skills): 個人/プロジェクトのスキル。Cowork・cloud はローカルの `~/.claude/skills/` を読まない | 本変更の実ホスト実行なし | 上記コピー例はローカル向け。Cowork/cloud へ同じ導入方法を適用しない。ペア参照・UI・保存は UNVERIFIED |
| Kiro IDE / CLI と Web / mobile | [Kiro Agent Skills](https://kiro.dev/docs/skills/): workspace は全4面、global は IDE/CLI のみ。クラウド設定へのアップロードは別経路 | 本変更の実ホスト実行なし | `~/.kiro/skills/` のコピー例は IDE/CLI 向け。Web/mobile の共有配置・実行・保存は UNVERIFIED |
| ChatGPT | [Build skills](https://learn.chatgpt.com/docs/build-skills)・[Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt): standalone と plugin で利用面が異なり、対象プラン・製品提供状況・管理者設定に依存 | 本変更の実ホスト実行なし | インポート可否、対の `../` 配置、3候補ネイティブUI、Python、私的プロフィール保存は UNVERIFIED。権限不足なら自動導入せず手動/セッション利用 |
| AWS Quick Web / desktop | [Skills](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html): Skills → Create → From file（.md/.zip）または From folder（SKILL.md と参照）で確認後保存 | 旧Web体験の記録は維持。本変更の取り込み/実行なし | UIインポートは手動コピーの代案。両スキルの参照解決・私的設定・3候補UIは UNVERIFIED。下記実行権限の差を確認 |
| 制限された企業環境 | 組織ポリシーと実ホストで機能を確認 | 実ホスト検証なし | Python/保存禁止なら自動検査/永続化は利用不可。許可範囲で手動検査・セッション設定 |

[Quick のセキュリティ資料](https://docs.aws.amazon.com/quick/latest/userguide/ai-and-agent-security.html)
では、Webのコードはインターネットなし・会話終了で消えるサービス管理サンドボックス、
desktop はローカルOSサンドボックスで、フォルダ権限と実行権限の制御を受けます。
desktop のパッケージ追加は非対応で、会話内の変数は実行間で残ります。
ホストのメモリ機能は、このリポジトリの承認済みプロフィール保存の実装証拠ではありません。
どのホストも導入だけでファイル作成・保存・公開を許可しません。チャット優先を維持します。

Quick の既存手動取り込みでは、新しい `schemas/` と汎用 `examples/` も必要な参照として保存し、
参照を名前で解決してください。スクリプトを省いた場合は手動検査となり、自動検査済みとは報告できません。
更新時は両フォルダを一緒に扱い、私的設定を公開側へコピーせず、既存フォルダの上書きは確認してください。
版1以外の設定は変換しません。旧ルール保持の一覧は[統合チェックリスト](tests/integration/README.md)。
復帰するときは以前のスキル版へ戻し、私的プロフィールは変更せず保管します。

### ローカル検証

```sh
python3 -B scripts/verify_offline.py
```

このコマンドは構文、相対参照、旧規則保持、基盤31件・品質45件・選択肢2件、独立回帰135件を実行します。
ラウンド1では現ホストの意味評価18件の実応答をレビュー担当モデルが記録し、暫定採点しました（各4/4）。人による評価と隔離ホスト手順は未確認で、別ホスト対話25件も UNVERIFIED です。自動テストの合格数に加えません。
通常記事の別プロセス計測は `python3 -B tests/evaluation/run_evaluation.py --post-fix-probes`。
公開CIのオフライン検証は個人の `.blocklist` を生成せず、機密検査の代替でもありません。
履歴セキュリティ方針の独立レビューが済むまで、コミット・公開ゲートは別途保留です。
ビジネス効果・本人らしさの満足度・実ホスト互換性は今後の実利用で評価します。

### 開発者向け

- コミットの前に `git add` し、`bash scripts/check.sh` を実行してください。
- `.blocklist`(Git管理外)に、氏名や会社名などを1行ずつ書くと、追跡ファイルとコミット履歴を検査できます。
- ルールは `AGENTS.md` を見てください。

### ライセンス

MIT License。`LICENSE` を見てください。

---

## English

### Overview

Turn AWS test notes into a technical article or an editable PowerPoint deck. If you already have a draft, you can start with a review.

### Setup

You need read access to this [repository](https://github.com/AustinF02/technical-content-studio). Paste the matching prompt into your tool.

#### Codex (CLI, IDE, or Codex in the ChatGPT desktop app)

```
Clone https://github.com/AustinF02/technical-content-studio into a temporary directory. Copy the two folders aws-technical-content-studio and technical-blog-editor from skills/ into $HOME/.agents/skills/.
- Keep the two folders side by side (they reference each other through ../).
- If a folder with the same name already exists, do not overwrite it. Ask me first.
- Do not write credentials or personal information into any file.
- After copying, check that both skills are available. If you cannot confirm it, report it as "unverified" and tell me to restart Codex.
```

#### Claude Code

```
Clone https://github.com/AustinF02/technical-content-studio into a temporary directory. Copy the two folders aws-technical-content-studio and technical-blog-editor from skills/ into ~/.claude/skills/.
- Keep the two folders side by side (they reference each other through ../).
- If a folder with the same name already exists, do not overwrite it. Ask me first.
- After copying, run /reload-skills and check that both skills are listed. If they are not, report it as "unverified".
```

#### Kiro

```
Clone https://github.com/AustinF02/technical-content-studio into a temporary directory. Copy the two folders aws-technical-content-studio and technical-blog-editor from skills/ into ~/.kiro/skills/.
- Keep the two folders side by side (they reference each other through ../).
- If a folder with the same name already exists, do not overwrite it. Ask me first.
- After copying, check that both skills are available. If you cannot confirm it, report it as "unverified" and tell me to restart Kiro.
```

Importing into Kiro is unverified in this repository.

#### ChatGPT

ChatGPT skills use the same format as Codex (a folder containing `SKILL.md`). How to add a skill depends on your plan and screen. Check OpenAI's current documentation. Importing into ChatGPT is untested in this repository.

#### Quick (web)

I saved both skills in the Quick web app and used them to write a blog post. This prompt summarizes the steps I took. Skip setup if both skills are already available to you.

```
Save aws-technical-content-studio and technical-blog-editor from the skills/ directory of https://github.com/AustinF02/technical-content-studio as my personal skills.
- If either name already exists, ask me before overwriting it.
- Retrieve both SKILL.md files and every file under references/ and assets/. Check that nothing was truncated.
- Check for credentials and personal information before saving. Do not write either to any file.
- Avoid relying on ../ in the web app. Bundle the reference files each skill needs with that skill. Replace links to the other SKILL.md with instructions to load that skill by name.
- Add headings if required by the storage format. Apart from the reference changes, preserve the original text.
- Exclude scripts/ and textlint. List these and any other omissions, and explain how they affect writing and review.
- After saving, load each skill and report the result. Mark anything you cannot verify as "unverified".
- Do not publish or share either skill until I ask.
```

#### Quick (desktop app, untested)

I haven't verified whether the desktop app can load skills from local folders or where it looks for them. Use this example only if you can confirm the skills directory in the app settings. Replace `<Quick skills directory>` with the actual path.

```
Clone https://github.com/AustinF02/technical-content-studio into a temporary directory. Copy the two folders aws-technical-content-studio and technical-blog-editor from skills/ into <Quick skills directory>.
- Keep the two folders side by side (they reference each other through ../).
- If a folder with the same name already exists, do not overwrite it. Ask me first.
- Do not write credentials or personal information into any file.
- After copying, check that both skills are available. If you cannot confirm it, report it as "unverified" and tell me to restart Quick.
```

### Which skill should I use?

| Skill | Use it when | What it does |
|---|---|---|
| [`aws-technical-content-studio`](skills/aws-technical-content-studio/SKILL.md) | You have a topic, notes or presentation material | Checks official AWS sources, drafts and formats posts, and creates slides or timed scripts on request. |
| [`technical-blog-editor`](skills/technical-blog-editor/SKILL.md) | You already have an article | Checks technical accuracy, terminology, readability and SEO, then explains the edits. |

Studio works with Editor on new articles. You can send an existing draft directly to Editor.

#### Blog workflow

```mermaid
flowchart TD
    A["Topic or test notes"] --> B["Studio checks official sources"]
    B --> C["Complete the first draft"]
    C --> D["Technical review"]
    E["Existing draft"] --> D
    D --> F["Editor proofreads and revises"]
    F --> G["Verify facts, sources and confidentiality"]
    G --> H["Deliver article and review separately"]
```

The article moves from the opening question to the evidence and back to what the results mean. Full articles appear in chat in this order: **article, review notes, five space-separated tags and three title options**. Each title includes a one-sentence recommendation. Google Docs, Word and PDF require an explicit request.

| Platform | Format | Details |
|---|---|---|
| Hatena Blog | HTML + CSS | An opening `aws-box` and collapsible `aws-code-details` for long code. Supply the public company, department and author names for the greeting. |
| Qiita | Markdown | Note blocks for different levels of risk and link cards. |
| Medium | American English Markdown | An outline tailored to the material. |

Hatena and Medium posts include a separate 120–150 character description. See [platform formats](skills/aws-technical-content-studio/references/platforms.md) and [editorial guidance](skills/aws-technical-content-studio/references/editorial-preferences.md).

#### PowerPoint and lightning talk workflow

```mermaid
flowchart TD
    A["Article or notes"] --> B["Define audience, time and takeaway"]
    B --> C{"Requested format"}
    C -->|Outline| D["Key points, visuals and seconds per slide"]
    C -->|Talk script| E["Script tailored to your time slot"]
    C -->|PowerPoint| P["Confirm color preference"]
    P --> F["Choose an exhibit for each finding"]
    F --> G["Build editable slides"]
    G --> H["Check figures, sources, confidentiality and layout"]
    H --> I["Deliver the deck"]
```

You can start directly from notes. For [slide design](skills/aws-technical-content-studio/references/presentations.md#powerpoint-design), Studio asks for your preferred colors before creating slides unless you already specified a palette or template. You can also let Studio choose. Outline and script requests skip this step. Studio highlights a key result with a large number or explains a worked example with an editable table.

**You can request any talk length.** Specify your time slot, such as 5, 7 or 10 minutes. Studio defaults to three minutes if you leave the duration open.

**Sample slide (Morandi palette)**

![Illustrative build times. Caching dependencies cuts build time from 40 to 10 minutes.](assets/sample-slide-en.png)

#### Technical review and publication checks

- Each material technical claim gets an internal evidence label: `DOCUMENTED`, `TESTED`, `INFERRED` or `UNVERIFIED`. Official specifications and observed results are kept in separate sentences.
- Claims such as "it worked without problems" need user-provided evidence.
- Review findings get a severity from P0 to P3. Only P0 and P1 block publication. Revision and review cycles are capped at two.
- By default, edits stay within ±10% of their original length. Code semantics are not changed unless requested.
- Before publication, the skill checks for credentials, AWS account IDs and confidential information.
- Publishing happens only on an explicit request.

### Usage prompts

Naming the skill makes the call reliable (`$` in Codex, `@` in ChatGPT, a mention by name in Claude Code).

Write a new article:

```
Use aws-technical-content-studio to write a Qiita article about Amazon S3 versioning.
My notes are below. Describe results as observed only where I provide execution logs.
(paste notes)
```

Proofread an existing article:

```
Use technical-blog-editor to proofread the article below. Return the revised full text, 3-5 key changes and a meta description of about 120 characters. Keep the length within ±10% of the original.
(paste article)
```

Include textlint results (only in an environment where it is installed):

```
Proofread with technical-blog-editor and report the textlint results as well.
```

Create a two-slide presentation

```
Use aws-technical-content-studio to create two editable PowerPoint slides from these notes. Show the main finding first, then a worked example.
(paste notes)
```

Write a timed lightning talk

```
Use aws-technical-content-studio to turn this article into a seven-minute talk for beginners. Include the opening and closing in the time budget and show the timing for each section.
(paste article)
```

### Layout

```
skills/
  aws-technical-content-studio/   SKILL.md, references/, assets/, scripts/
  technical-blog-editor/          SKILL.md, lint/ (textlint config), scripts/
plugin.json, .codex-plugin/       Plugin manifests for distribution
.kiro/steering/                   Kiro steering file (references AGENTS.md and the two skills)
scripts/check.sh                  Pre-commit check (secrets, blocked words)
```

The two skills reference each other's files through `../`. For local installs, **keep both folders in the same directory.**

### textlint (optional)

Japanese and English text checks. It needs Node.js and a manual install. If it is missing, the skill only reports "textlint not run" and proofreading continues. See `skills/technical-blog-editor/lint/README.md` (written in Japanese). Hatena HTML is not supported.

### Notes

- Always review AI output yourself before publishing.
- The skills are designed to report checks they could not run as "not run". Do not treat the AI's report alone as proof that a check was done.
- No personal writing style or profile is included. Add your own writing samples or instructions to your request.

### Start or resume author setup

Cloning and installation do not run onboarding or write preferences. Say “start author setup”,
“resume setup” or “skip setup”. A substantial task asks only consequential unanswered
questions, at most three initially. Each offers exactly three suggestions and separate free
text; grouped answers such as `1B 2A` work. Tags, small corrections and sufficiently specified
translations skip setup. Returning users and current explicit answers are respected.

> User: Set up my technical blog preferences. Keep the tone objective.
> Skill: Primary audience? A. Beginners. B. Practicing engineers.
> C. Experienced professionals and architects. You can type a custom answer or skip setup.
> User: B. Apply this to this conversation only.

Both skills share the [v1 contract](tests/personalization/CONTRACT.md) and
[onboarding](skills/aws-technical-content-studio/references/onboarding.md).
Profile scopes are `defaults`, `languages`, `platforms`, `projects`; precedence is current >
document > approved project > platform > language > global > skill defaults.
Preferences cannot waive security, confidentiality or factual integrity.

### Private profiles, samples and feedback

Use only an explicitly authorized private location outside this public repository. The host
may propose its user configuration directory / `technical-content-studio`, including XDG
configuration where available. Normal substantial requests automatically read exactly the canonical default profile, without directory searches, invocation-time creation or writes, or repeated path questions. Use bootstrap `--session-only` to revoke profile access. Saving requires explicit consent; supported local POSIX storage uses a 0700 application directory and 0600 files. Invalid, unsafe or unavailable state remains intact and UNVERIFIED, with current session instructions available. Generic host-memory integration is unsupported. Windows
path calculation is tested; native Windows writes/ACLs are unverified. Without storage,
preferences remain session-only. Do not search unrelated history or infer identity.

Read-only CLI examples (`PRIVATE_PROFILE_PATH` selects an authorized private location):

```sh
python3 -B skills/aws-technical-content-studio/scripts/validate_profile.py --profile "$PRIVATE_PROFILE_PATH"
python3 -B skills/aws-technical-content-studio/scripts/resolve_preferences.py --profile "$PRIVATE_PROFILE_PATH" --language en --platform medium
```

Resolver output may contain private application data; keep it out of public logs.
“Match my writing” offers a public URL, pasted text/document, or authorized existing samples.
Analysis separates observed, inferred, approved and uncertain characteristics. Inferences
are not saved without approval. Unapproved AI drafts, documentation and third-party writing
are not evidence of the author's voice or biography. Private samples are not uploaded to a
style service without explicit authorization.

Feedback is classified before retention: document/factual corrections and temporary exceptions
stay scoped. The defaults are two independent occurrences for a candidate and three for an
approval suggestion; neither approves automatically. Duplicate events are not counted twice,
and rejected candidates stay suppressed. Request review, approval, rejection, editing or removal
of a specific preference. See [editorial memory](skills/aws-technical-content-studio/references/editorial-memory.md).

Import/export uses a requested private copy, validation and scope review. Replacement requires
explicit authorization and the current SHA-256. The contract documents CLI operations
`save-profile`, `record`, `approve`, `reject`, `edit`, `remove`, `--authorize-change`,
`--authorize-write`, `--output`, `--replace` and `--expected-digest`. Without an output target,
operations are session-only. Reset only the selected preferences; do not delete profile files
or unrelated data. Invalid/older schemas are preserved, never silently migrated. Restore from
a validated private copy with authorization and a fresh digest; no automatic backups exist.
Storage failure must report session-only behavior rather than successful persistence.

### Quality Gate on the final output

The stdlib-only read-only Markdown validator checks protected code, references, legacy visible
length and configured metadata/expressions. Validate the exact final body after the last edit,
not an intermediate draft. This example needs no article files:

```sh
printf '%s' '{"original":"# Note\nObserved behavior.","revised":"# Note\nObserved behavior.","config":{"schema_version":1}}' | python3 -B skills/technical-blog-editor/scripts/validate_revision.py --stdin --format json
```

The example returns `status: PASS`, exit 0, with `checks` and `disabled_checks` arrays.
Statuses are PASS/WARN/FAIL/UNVERIFIED; exits are 0=no blocking violation, 1=violation,
2=invalid input/config/execution, 3=required verification unavailable. Disabled checks are separate.
The ±10% default counts displayed code and non-whitespace visible characters; alternate measures
require explicit authorization. No HTML/full CommonMark, factuality, voice or confidentiality
certification is claimed. textlint remains a separate optional workflow; enabling it inside the
Python validator reports UNVERIFIED, separately from an actual textlint run. Without Python,
compare manually and report unfinished checks as unverified. See the
[supported subset](skills/technical-blog-editor/references/quality-gate.md) and
[final verification](skills/technical-blog-editor/references/final-verification.md).

### Host evidence, updates and recovery

Official documentation checked **2026-12-26**. Product documentation, repository setup guidance
and executed evidence are separate. The existing copy prompts are repository guidance, not
proof of successful installation on every host.

| Environment | Official documented capability and source | Actually tested for this change | Expected fallback; unverified/unsupported |
|---|---|---|---|
| Codex CLI / IDE / desktop | [OpenAI Build skills](https://learn.chatgpt.com/docs/build-skills): SKILL.md, resources, optional scripts, explicit/automatic invocation | Local Python CLI and synthetic regressions in this Orca session only | Installation, paired `../` references, native three-choice controls and private persistence UNVERIFIED. Use text questions/manual review/session settings if execution is unavailable |
| Local Claude Code | [Claude Code Skills](https://code.claude.com/docs/en/skills): personal/project skills; Cowork/cloud do not read local `~/.claude/skills/` | No real-host run of this change | Copy example is local-only; do not apply it to Cowork/cloud. Paired layout, controls and persistence UNVERIFIED |
| Kiro IDE / CLI versus Web / mobile | [Kiro Agent Skills](https://kiro.dev/docs/skills/): workspace skills on all four surfaces; global skills only IDE/CLI; cloud upload is separate | No real-host run | Global-folder copy targets IDE/CLI. Shared layout, execution and persistence on Web/mobile UNVERIFIED |
| ChatGPT | [Build skills](https://learn.chatgpt.com/docs/build-skills) and [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt): standalone/plugin surfaces differ; availability depends on eligible plan, surface and administrator settings | No real-host run | Import, paired `../` layout, native three-choice UI, Python and private profile persistence UNVERIFIED. Use permitted manual/session fallback when unavailable |
| AWS Quick Web / desktop | [Skills](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html): Skills → Create → From file (.md/.zip) or From folder (SKILL.md/resources), review then save | Historical web account retained; no new integration run | UI import is an alternative to manual copying. Paired references, private profiles and native three-choice UI UNVERIFIED; check execution differences below |
| Restricted enterprise | Check organization policy and actual host | No host run | Python/storage prohibited means automated checks/persistence unavailable; use permitted manual/session fallback |

[Quick security documentation](https://docs.aws.amazon.com/quick/latest/userguide/ai-and-agent-security.html)
distinguishes the web's service-managed, no-internet, conversation-lifetime sandbox from
desktop's local OS sandbox governed by folder and execution permissions. Desktop does not
support package installation; its variable namespace persists within the conversation.
Host memory is not evidence that this repository's approved private-profile storage works.
Installation alone authorizes no file creation, persistence or publication. Chat-first delivery remains.

For the existing manual Quick import, also retain needed `schemas/` and generic `examples/`
references and resolve cross-skill references by name. Omitting scripts means manual review,
not automated PASS. Update both skill folders together; confirm overwrites and keep private
profiles separate. Non-v1 schemas have no automatic migration. See the
[preservation checklist](tests/integration/README.md). To roll back, restore the previous skill
version while retaining private profiles unchanged.

### Local verification

```sh
python3 -B scripts/verify_offline.py
```

This runs syntax/reference/rule-preservation checks, 31 foundation tests, 45 quality tests,
2 catalog tests and 135 independent regression assertions. Round-one evidence records 18 actual current-host responses provisionally scored 4/4 by the reviewer model; human ratings and the isolated-host protocol remain unverified, as do the 25 other-host cases. These are never counted as automated passes. Measure ordinary
article latency with `python3 -B tests/evaluation/run_evaluation.py --post-fix-probes`.
Public offline CI does not create a private `.blocklist` or replace security review. The
commit/publication gate remains separate pending independently reviewed history policy.
Business outcomes, genuine voice satisfaction and real-host compatibility need future user evidence.

### For contributors

- Run `git add`, then `bash scripts/check.sh` before every commit.
- Put names, company names and similar words, one per line, in `.blocklist` (not tracked by Git) to scan tracked files and commit history for them.
- See `AGENTS.md` for the rules.

### License

MIT License. See `LICENSE`.
