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

### For contributors

- Run `git add`, then `bash scripts/check.sh` before every commit.
- Put names, company names and similar words, one per line, in `.blocklist` (not tracked by Git) to scan tracked files and commit history for them.
- See `AGENTS.md` for the rules.

### License

MIT License. See `LICENSE`.
