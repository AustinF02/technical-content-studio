# AWS Technical Content Studio

AWS技術記事の「公式調査・執筆・校閲・ファクトチェック」を支援するスキルセットです。
An AI skill set for researching, writing, proofreading and fact-checking AWS technical articles.

- [日本語](#日本語)
- [English](#english)

---

## 日本語

### 概要

2つのスキルを含みます。

| スキル | 役割 |
|---|---|
| `aws-technical-content-studio` | AWS公式情報での調査、執筆、校閲、出力形式の整形(はてな HTML+CSS、Qiita Markdown、Medium 英語 Markdown)。依頼があればスライド構成や3分LT原稿にも変換します。 |
| `technical-blog-editor` | 既存の技術記事の全文校閲、SEO、修正ポイントとメタ説明の作成。単独でも、Studio と組み合わせても使えます。 |

主なルール:

- 重要な技術的主張に、`DOCUMENTED` / `TESTED` / `INFERRED` / `UNVERIFIED` の証拠ラベルを内部で付けます。公式の仕様と、自分の環境での実測を、別の文で書きます。
- 根拠のない「問題なく動作しました」などを書かせません。
- レビューの指摘に P0〜P3 の重大度を付けます。公開をブロックするのは P0 と P1 だけです。修正とレビューの往復は最大2回です。
- 記事の長さは元の ±10% 以内。コードの意味は、頼まれない限り変えません。
- 公開前に、認証情報、AWSアカウントID、社内情報が含まれていないか確認します。
- 公開は、明示的な依頼があるときだけ行います。

### 記事の出力（0.1.15）

初稿が完成してから技術レビュー、校閲・修正、最終確認・機密チェックの順に進みます。通常はチャットに本文、校閲結果、半角スペース区切りのタグ5個、推薦理由を各1文添えたタイトル3案を順に返します。Google Docs・Word・PDF は明示指定時のみ作成します。

はてなは HTML で冒頭の aws-box と長いコード用の aws-code-details を使います。挨拶には公開可能な会社名・部署名・氏名を指定してください。Qiita と Medium は Markdown です。[媒体別の書式](skills/aws-technical-content-studio/references/platforms.md)と[執筆・校閲の方針](skills/aws-technical-content-studio/references/editorial-preferences.md)を参照してください。

記事は全体像から具体的な検証に進み、冒頭の問いに戻ります。Medium の構成例は内容に合わせて選びます。はてなと Medium の全文出力には、本文とは別に120〜150文字の説明文を添えます。

### PowerPoint 資料

[スライドのデザイン](skills/aws-technical-content-studio/references/presentations.md#powerpoint-design)はモランディ配色を使用します。数値を大きく示す結果スライドと、編集可能な表で仕組みを説明するスライドを使い分けます。

依頼例「この検証メモから、結果と具体例を示す PowerPoint 資料を2枚作ってください」

### 構成

```
skills/
  aws-technical-content-studio/   SKILL.md、references/、assets/、scripts/
  technical-blog-editor/          SKILL.md、lint/(textlint設定)、scripts/
plugin.json, .codex-plugin/       プラグインとして配布するときの設定
scripts/check.sh                  コミット前の検査(秘密情報、禁止語)
```

2つのスキルは、互いのファイルを `../` で参照します。**必ず同じ階層に並べて入れてください。**

### セットアップ

このリポジトリは private です。クローンできるよう、GitHub で招待を受けてください。
リポジトリのURLは次のとおりです: https://github.com/AustinF02/tech-blog

#### Codex(CLI / IDE / ChatGPT デスクトップアプリ内の Codex)

Codex にそのまま貼ります。

```
https://github.com/AustinF02/tech-blog を一時ディレクトリにクローンし、skills/ の中の aws-technical-content-studio と technical-blog-editor の2つのフォルダを、$HOME/.agents/skills/ にコピーしてください。
- 2つは同じ階層に並べてください(互いに ../ で参照します)。
- 同名のフォルダがすでにある場合は、上書きせず、私に確認してください。
- 認証情報や個人情報を、ファイルに書かないでください。
- コピー後に、2つのスキルが使える状態か確認してください。確認できなければ「未確認」と報告し、Codex の再起動を案内してください。
```

#### Claude Code

Claude Code にそのまま貼ります。

```
https://github.com/AustinF02/tech-blog を一時ディレクトリにクローンし、skills/ の中の aws-technical-content-studio と technical-blog-editor の2つのフォルダを、~/.claude/skills/ にコピーしてください。
- 2つは同じ階層に並べてください(互いに ../ で参照します)。
- 同名のフォルダがすでにある場合は、上書きせず、私に確認してください。
- コピー後に /reload-skills を実行して、2つのスキルが一覧に出るか確認してください。出なければ「未確認」と報告してください。
```

#### ChatGPT

ChatGPT のスキルは、Codex と同じ形式(`SKILL.md` を含むフォルダ)です。スキルの追加方法は、お使いのプランと画面によって異なります。OpenAI の公式ドキュメントで、現在の手順を確認してください。このリポジトリでは、ChatGPT への取り込みは未検証です。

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

This repository contains two skills.

| Skill | Role |
|---|---|
| `aws-technical-content-studio` | Research with official AWS sources, write, proofread and format articles (Hatena HTML+CSS, Qiita Markdown, Medium American English Markdown). On request, it also converts them into slide outlines or timed 3-minute lightning-talk scripts. |
| `technical-blog-editor` | Full-article proofreading for existing technical posts, with SEO, key changes and a meta description. It works standalone or together with the Studio skill. |

Key rules:

- Each material technical claim gets an internal evidence label: `DOCUMENTED`, `TESTED`, `INFERRED` or `UNVERIFIED`. Official specifications and observed results are kept in separate sentences.
- Claims such as "it worked without problems" need user-provided evidence.
- Review findings get a severity from P0 to P3. Only P0 and P1 block publication. Revision and review cycles are capped at two.
- Articles stay within ±10% of their original length. Code semantics are not changed unless requested.
- Before publication, the skill checks for credentials, AWS account IDs and confidential information.
- Publishing happens only on an explicit request.

### Article delivery (0.1.15)

Technical review starts after the draft is complete. Editing follows review, then final verification and confidentiality checks. Chat output separates the body, review notes, five space-separated tags and three title options with one reason each. Google Docs, Word and PDF require an explicit request. See [platform formats](skills/aws-technical-content-studio/references/platforms.md).

Move from overview to evidence and back to the opening question. Adapt the Medium outline to the material. Full Hatena and Medium output includes a separate 120–150 character description.

### PowerPoint slides

[Presentation design](skills/aws-technical-content-studio/references/presentations.md#powerpoint-design) uses a Morandi palette. Ask for an editable deck to show a key finding and a worked example. Outline and script requests keep their existing formats.

### Layout

```
skills/
  aws-technical-content-studio/   SKILL.md, references/, assets/, scripts/
  technical-blog-editor/          SKILL.md, lint/ (textlint config), scripts/
plugin.json, .codex-plugin/       Plugin manifests for distribution
scripts/check.sh                  Pre-commit check (secrets, blocked words)
```

The two skills reference each other's files through `../`. **Install them side by side in the same directory.**

### Setup

This repository is private. Ask for a GitHub invitation so you can clone it.
Repository URL: https://github.com/AustinF02/tech-blog

#### Codex (CLI, IDE, or Codex in the ChatGPT desktop app)

Paste this into Codex.

```
Clone https://github.com/AustinF02/tech-blog into a temporary directory. Copy the two folders aws-technical-content-studio and technical-blog-editor from skills/ into $HOME/.agents/skills/.
- Keep the two folders side by side (they reference each other through ../).
- If a folder with the same name already exists, do not overwrite it. Ask me first.
- Do not write credentials or personal information into any file.
- After copying, check that both skills are available. If you cannot confirm it, report it as "unverified" and tell me to restart Codex.
```

#### Claude Code

Paste this into Claude Code.

```
Clone https://github.com/AustinF02/tech-blog into a temporary directory. Copy the two folders aws-technical-content-studio and technical-blog-editor from skills/ into ~/.claude/skills/.
- Keep the two folders side by side (they reference each other through ../).
- If a folder with the same name already exists, do not overwrite it. Ask me first.
- After copying, run /reload-skills and check that both skills are listed. If they are not, report it as "unverified".
```

#### ChatGPT

ChatGPT skills use the same format as Codex (a folder containing `SKILL.md`). How to add a skill depends on your plan and screen. Check OpenAI's current documentation. Importing into ChatGPT is untested in this repository.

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
