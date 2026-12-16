#!/usr/bin/env bash
set -eu
skip() { printf 'textlint未実行(%s)\n' "$1" >&2; exit 2; }
[ "$#" -eq 2 ] || skip '記事パスとja/enを指定'
case "$2" in ja|en) ;; *) skip '言語指定エラー' ;; esac
case "$1" in *.md|*.markdown|*.txt) ;; *) skip '未対応の形式' ;; esac
command -v node >/dev/null || skip '環境なし'
file="$1"
case "$file" in /*) ;; *) file="$PWD/$file" ;; esac
cd "$(dirname "$0")/../lint" || skip '設定なし'
[ -f node_modules/textlint/package.json ] || skip '環境なし'
node --input-type=module - "$file" "$2" <<'NODE' || skip '依存関係・設定・入力または実行エラー'
import fs from "node:fs";
import path from "node:path";
import { parse } from "@textlint/markdown-to-ast";
import { createLinter, loadTextlintrc } from "textlint";
import { checkStyle } from "./check-style.mjs";

const [file, lang] = process.argv.slice(2);
const source = fs.readFileSync(file, "utf8").replace(/\r\n?/g, "\n");
if (/^\s*<(?:!doctype|html|style|body|article|div|p|h[1-6])\b/im.test(source))
  throw Error("Unsupported markup");
const descriptor = await loadTextlintrc({configFilePath: ".textlintrc." + lang + ".json"});
if (lang === "en") {
  const opts = descriptor.args.rules.find(r => r.ruleId === "terminology").options;
  opts.terms = path.resolve(opts.terms);
}
const linter = createLinter({descriptor});
const spans = [];
// Only prose leaves, excluding code, link destinations, tables and quotations.
function collect(node) {
  if (["BlockQuote","CodeBlock","Table","HtmlBlock","Definition","ReferenceDef"].includes(node.type)) return;
  if (node.type === "Paragraph" || node.type === "Header") {
    const parts = [];
    function visit(n) {
      if (n.type === "Str") parts.push(n);
      else if (["Paragraph","Header","Strong","Emphasis","Link","LinkReference","Delete"].includes(n.type))
        n.children?.forEach(visit);
    }
    visit(node);
    spans.push({node, parts});
  } else node.children?.forEach(collect);
}
collect(parse(source));
const skipLine = /^\s*(?:(?:\$|>)\s+|(?:aws|kubectl|terraform|curl|git|npm|docker|python3?|node|bash|sh|echo|export|sudo)\s+|(?:公式引用|公式ドキュメントからの引用|Official quote)[：:])/;
const tokens = /(?:https?|s3):\/\/[^\s<>「」]+|\barn:[\w-]+:[^\s、。「」]+|\b(?:i|vol|vpc|sg|subnet|eni|ami|snap|rtb|igw|nat)-[a-f\d]{8,17}\b|\b\d{12}\b|\b[\w]+(?:[-_/.][\w]+){2,}\b|\b(?:aws|kubectl|terraform|curl|docker)\s+[a-z-]+\s+[^。\n]+/g;
const results = [];
for (const {node, parts} of spans) {
  const [start, end] = node.range;
  const buf = source.slice(start,end).replace(/[^\n]/g," ").split("");
  for (const part of parts) {
    const [a,b] = part.range;
    for (let i=a;i<b;i++) buf[i-start] = source[i];
  }
  const lines = buf.join("").split("\n");
  let text = "", map = [], pos = start;
  for (const line of lines) {
    const clean = skipLine.test(line) ? "" : line.replace(tokens, m => "◆" + " ".repeat(m.length - 1));
    for (let j=0;j<clean.length;j++) {
      if (/\s/.test(clean[j]) && (!text || text.endsWith(" "))) continue;
      text += /\s/.test(clean[j]) ? " " : clean[j];
      map.push(pos+j);
    }
    if (text && !text.endsWith(" ")) {text+=" "; map.push(pos+line.length);}
    pos += line.length+1;
  }
  text = text.trimEnd();
  if (!text.replace(/[◆\s]/g,"")) continue;
  const {messages} = await linter.lintText(text, "prose.txt");
  if (messages.some(m=>m.fatal)) throw Error("Lint failed");
  const findings = messages
    .filter(m => node.type !== "Header" || !m.ruleId.endsWith("/ja-no-mixed-period"))
    .map(m=>({ruleId:m.ruleId,message:m.message,level:"warning",offset:m.index ?? m.column-1}));
  if (node.type === "Paragraph") {
    let plain = "", offsets = [];
    for (let i=0;i<text.length;i++) {
      if (text[i] === "◆" || (text[i] === " " && (!plain || plain.endsWith(" ")))) continue;
      offsets.push(i);
      plain += text[i];
    }
    for (const f of checkStyle(plain,lang)) findings.push({...f,offset:offsets[f.offset]});
  }
  for (const {offset,...issue} of findings) {
    const ix = map[offset] ?? end;
    const line = source.slice(0,ix).split("\n").length;
    results.push({...issue,line,column:ix-source.lastIndexOf("\n",ix-1)});
  }
}
console.log(JSON.stringify({lang,findings:[...new Map(results.map(r=>[JSON.stringify(r),r])).values()]}));
NODE
