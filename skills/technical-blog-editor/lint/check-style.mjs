// Input is plain prose from a single paragraph.
export function checkStyle(text, lang) {
  const issues = [];
  const sentences = new Intl.Segmenter(lang, { granularity: "sentence" });
  const words = new Intl.Segmenter("en", { granularity: "word" });
  let last = "", streak = 0;
  for (const { segment, index } of sentences.segment(text)) {
    const s = segment.trim();
    if (!s) continue;
    const offset = index + segment.length - segment.trimStart().length;
    const warn = (ruleId, message, level = "warning") =>
      issues.push({ ruleId, message, level, offset });
    if (lang === "en") {
      const n = [...words.segment(s)].filter(w => w.isWordLike).length;
      if (n > 40) warn("en-length", n + " words");
      continue;
    }
    const n = Array.from(s).length;
    if (n > 100) warn("ja-length", n + "文字", n > 150 ? "strong" : "warning");
    const ending = s.match(/(ありませんでした|しませんでした|できませんでした|できました|ありました|なりました|しました|でした|ません|します|あります|できます|ます|です|だった|である|した|する|だ)(?:[。！？!?]+[」』）”]*|$)/u)?.[1];
    streak = ending && ending === last ? streak + 1 : 1;
    if (streak === 3) warn("ja-ending", "文末「" + ending + "」が3文連続");
    last = ending;
  }
  return issues;
}
