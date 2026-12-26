#!/usr/bin/env python3
"""Read-only, offline Markdown revision checks. See ../references/quality-gate.md."""
import argparse
from collections import Counter
import html
import json
import math
from pathlib import Path
import re
import sys

MAX_BYTES = 1_000_000
MAX_LINE = 16_000
ORDER = ('code', 'links', 'length', 'tags', 'phrases', 'patterns', 'textlint')


class InputError(Exception):
    """Deliberately contains no input-derived diagnostic text."""


def schema_check(value, schema):
    """Validate the bounded subset used by the bundled config schema, without dependencies."""
    types = {'object': dict, 'array': list, 'string': str, 'boolean': bool,
             'integer': int, 'number': (int, float), 'null': type(None)}
    expected = schema.get('type')
    if isinstance(expected, list):
        if not any(isinstance(value, types[t]) and not (t in ('integer', 'number') and isinstance(value, bool)) for t in expected):
            raise InputError()
    elif expected and (not isinstance(value, types[expected]) or
                       (expected in ('integer', 'number') and isinstance(value, bool))):
        raise InputError()
    if 'enum' in schema and value not in schema['enum']:
        raise InputError()
    if 'const' in schema and (value != schema['const'] or type(value) is not type(schema['const'])):
        raise InputError()
    if isinstance(value, dict):
        props = schema.get('properties', {})
        if any(k not in value for k in schema.get('required', [])):
            raise InputError()
        if schema.get('additionalProperties') is False and any(k not in props for k in value):
            raise InputError()
        for key, item in value.items():
            if key in props:
                schema_check(item, props[key])
    if isinstance(value, list):
        if len(value) > schema.get('maxItems', 1000):
            raise InputError()
        for item in value:
            schema_check(item, schema.get('items', {}))
    if isinstance(value, str) and not schema.get('minLength', 0) <= len(value) <= schema.get('maxLength', MAX_BYTES):
        raise InputError()
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if not math.isfinite(value) or not schema.get('minimum', -math.inf) <= value <= schema.get('maximum', math.inf):
            raise InputError()


def loads(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise InputError()
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(InputError()))


def bounded_read(stream, limit=MAX_BYTES):
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise InputError()
    return data.decode('utf-8', errors='strict')


def issue(rule, explanation, recovery, severity='error', line=None, block=None, source='revised'):
    location = {'source': source}
    if line is not None:
        location['line'] = line
    if block is not None:
        location['block_index'] = block
    return {'rule_id': rule, 'severity': severity, 'location': location,
            'explanation': explanation, 'recovery': recovery}


def normalize(text):
    if not isinstance(text, str) or len(text.encode('utf-8')) > MAX_BYTES or '\x00' in text:
        raise InputError()
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    if any(len(line) > MAX_LINE for line in text.split('\n')):
        raise InputError()
    return text


def inline(text, mask_display=False):
    """Remove inline code, retaining display text separately. No interpretation or execution."""
    prose, display, bad = [], [], False
    i = 0
    while i < len(text):
        if text[i] == '\\' and i + 1 < len(text):
            prose.append(text[i:i+2]); display.append('X' if mask_display and not text[i+1].isspace() else text[i+1]); i += 2
        elif text[i] == '`':
            j = i
            while j < len(text) and text[j] == '`':
                j += 1
            marker = text[i:j]
            end = j
            while True:
                end = text.find(marker, end)
                if end < 0 or ((end == 0 or text[end-1] != '`') and
                               (end + len(marker) == len(text) or text[end+len(marker)] != '`')):
                    break
                end += len(marker)
            if end < 0:
                bad = True
                prose.append(' ' * (len(text)-i)); display.append(text[i:]); break
            content = text[j:end].replace('\n', ' ')
            if '\n' in text[j:end]:
                bad = True
            if content.startswith(' ') and content.endswith(' ') and content.strip():
                content = content[1:-1]
            prose.append(''.join('\n' if c == '\n' else ' ' for c in text[i:end+len(marker)]))
            display.append(''.join(' ' if c.isspace() else 'X' for c in content) if mask_display else content)
            i = end + len(marker)
        else:
            prose.append(text[i]); display.append(text[i]); i += 1
    return ''.join(prose), ''.join(display), bad


def destination(text, start):
    """Parse one inline destination with bounded balanced parentheses (no custom regex)."""
    i = start
    while i < len(text) and text[i] in ' \t':
        i += 1
    if i < len(text) and text[i] == '<':
        end = text.find('>', i+1)
        if end < 0:
            return None
        url, i = text[i+1:end], end+1
    else:
        begin, depth = i, 0
        while i < len(text):
            char = text[i]
            if char == '\\' and i+1 < len(text):
                i += 2; continue
            if char == '(':
                depth += 1
                if depth > 32:
                    return None
            elif char == ')':
                if depth == 0:
                    break
                depth -= 1
            elif char.isspace() and depth == 0:
                break
            i += 1
        url = text[begin:i]
    rest = text[i:]
    # Optional title in one line; other syntax is explicitly unsupported.
    title = re.match(r'''^[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\))[ \t]*\)''', rest)
    if title:
        return url, i + title.end()
    whitespace = len(rest)-len(rest.lstrip(' \t'))
    if rest[whitespace:].startswith(')'):
        return url, i+whitespace+1
    return None


def link_parts(text, definitions, preserve_escapes=False):
    urls, output, bad = [], [], False
    i = 0
    while i < len(text):
        if text[i] == '\\' and i+1 < len(text):
            output.append(text[i:i+2] if preserve_escapes else text[i+1]); i += 2; continue
        if text[i] == '[' or text[i:i+2] == '![':
            begin = i + (2 if text[i] == '!' else 1)
            end = text.find(']', begin)
            if end < 0:
                bad = True; output.append(text[i:]); break
            label = text[begin:end]
            if '[' in label or '\\' in label:
                bad = True
            after = end+1
            if after < len(text) and text[after] == '(':
                parsed = destination(text, after+1)
                if parsed is None:
                    bad = True; output.append(label); i = after+1; continue
                url, i = parsed
                urls.append(html.unescape(url)); output.append(label); continue
            if after < len(text) and text[after] == '[':
                close = text.find(']', after+1)
                if close < 0:
                    bad = True; output.append(label); i = after+1; continue
                key = text[after+1:close] or label
                i = close+1
            else:
                key, i = label, after
                if ' '.join(key.split()).casefold() not in definitions:
                    output.append('['+label+']'); continue
            url = definitions.get(' '.join(key.split()).casefold())
            if url is None:
                bad = True
            else:
                urls.append(url)
            output.append(label); continue
        auto = re.match(r'<(https?://[^<>\s]+)>', text[i:]) if text[i] == '<' else None
        if auto:
            urls.append(html.unescape(auto[1])); output.append(auto[1]); i += auto.end(); continue
        output.append(text[i]); i += 1
    return urls, ''.join(output), bad


def parse(text):
    """Conservative flat Markdown: ambiguous unsupported constructs cannot produce PASS."""
    lines, blocks, prose_lines, visible_lines, problems = text.splitlines(keepends=True), [], [], [], []
    code_visible = []
    fence, content, definitions, body = None, [], {}, []
    reference_section, previous_quote = False, False
    list_indent = None
    for number, line in enumerate(lines, 1):
        if fence:
            match = re.fullmatch(r' {0,3}(' + re.escape(fence['char']) + r'{'+str(fence['size'])+r',})[ \t]*\n?', line)
            if match:
                blocks.append({'line': fence['line'], 'info': fence['info'], 'content': ''.join(content)})
                if not reference_section:
                    code_visible.extend(content)
                fence, content = None, []
            else:
                content.append(line)
            body.append((number, '', reference_section)); continue
        list_marker = re.match(r' {0,3}(?:[-+*]|\d+[.)])[ \t]+', line)
        indentation = len(line)-len(line.lstrip(' '))
        if list_marker:
            list_indent = list_marker.end()
        elif line.strip() and list_indent is not None and indentation < list_indent:
            list_indent = None
        match = re.match(r' {0,3}(`{3,}|~{3,})([^\n]*)\n?$', line)
        if match:
            # A flat-looking opener may still belong to the preceding list item.
            # Blank lines do not end a list container; a dedented block does.
            if list_indent is not None and indentation >= list_indent:
                problems.append(number)
            info = match[2].strip()
            if match[1][0] == '`' and '`' in info:
                problems.append(number)
            fence = {'char': match[1][0], 'size': len(match[1]), 'info': info, 'line': number}
            body.append((number, '', reference_section)); continue
        # Container fences, indentation, raw HTML, footnotes, math and frontmatter need a separate parser.
        if (re.match(r'(?: {4,}|\t)\S', line) or
                re.match(r'\s*(?:>|[-+*] |\d+[.)] ).*(?:`{3}|~{3})', line) or
                re.search(r'</?[A-Za-z!][^>]*>', re.sub(r'<https?://[^>]+>', '', line)) or
                re.match(r'\s*(?:\[\^|\$\$|---\s*$)', line) and number == 1):
            problems.append(number)
        if previous_quote and line.strip() and not line.lstrip().startswith('>'):
            problems.append(number)
        previous_quote = line.lstrip().startswith('>')
        heading = re.match(r' {0,3}(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if heading and heading[2].strip().casefold() in ('references', '参考資料'):
            reference_section = True
        definition = re.match(r' {0,3}\[([^\]\n]+)\]:[ \t]*(\S+)(?:[ \t]+["\(\x27].*)?\s*$', line)
        if definition:
            key = ' '.join(definition[1].split()).casefold()
            if key in definitions:
                problems.append(number)
            definitions[key] = html.unescape(definition[2].strip('<>'))
            body.append((number, '', reference_section)); continue
        if re.match(r' {0,3}\[[^\]]+\]:', line):
            problems.append(number)
        body.append((number, line, reference_section))
    if fence:
        problems.append(fence['line'])
    urls = []
    # Inline spans can cross lines; preserve offsets for prose phrase diagnostics.
    raw = ''.join(line if line.endswith('\n') else line+'\n' for _, line, _ in body)
    clean, _, malformed = inline(raw)
    if malformed:
        problems.append(1)
    clean_lines = clean.splitlines(keepends=True)
    for (number, line, excluded), clean_line in zip(body, clean_lines):
        links, prose, bad = link_parts(clean_line, definitions, preserve_escapes=True)
        urls.extend(links)
        if bad:
            problems.append(number)
        _, displayed, _ = inline(line, mask_display=True)
        _, displayed, bad_display = link_parts(displayed, definitions)
        if bad_display:
            problems.append(number)
        if not excluded:
            visible_lines.append(displayed)
            prose_lines.append((number, prose))
    # Definitions are protected even if currently unreferenced.
    urls.extend(definitions.values())
    unquoted, quote_problems = exclude_quotes(prose_lines)
    decoded_prose = [(number, re.sub(r'\\(.)', r'\1', line)) for number, line in prose_lines]
    return {'blocks': blocks, 'urls': urls, 'prose': decoded_prose, 'unquoted': unquoted,
            'quote_problems': quote_problems, 'visible': visible_lines, 'code_visible': code_visible,
            'problems': sorted(set(problems))}


def visible(text):
    text = html.unescape(text)
    text = re.sub(r'(?m)^( {0,3}#{1,6}\s+.*?)\s+#+\s*$', r'\1', text)
    text = re.sub(r'(?m)^ {0,3}(?:#{1,6}\s+|>\s?|[-+*]\s+|\d+[.)]\s+)', '', text)
    text = re.sub(r'(?m)^\s*(?:[-*_]\s*){3,}$|^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$', '', text)
    # Intraword underscores and literal punctuation are visible, not blanket-stripped.
    text = re.sub(r'(\*\*|__|~~)([^\n]+?)\1', r'\2', text)
    text = re.sub(r'(?<!\w)([*_])([^\n]+?)\1(?!\w)', r'\2', text)
    return '\n'.join(line.strip().strip('|').replace('|', '')
                     if line.strip().startswith('|') and line.strip().endswith('|') else line
                     for line in text.split('\n'))


def exclude_quotes(lines):
    """Exclude balanced quote spans across lines without losing original line locations."""
    pairs = {'「': '」', '『': '』', '“': '”', '"': '"'}
    stack, result, problems = [], [], []
    for number, line in lines:
        if line.lstrip().startswith('>'):
            result.append((number, '')); continue
        output, index = [], 0
        while index < len(line):
            char = line[index]
            if char == '\\' and index+1 < len(line):
                output.append(' ' if stack else line[index+1])
                index += 2
                continue
            if stack and char == stack[-1][0]:
                stack.pop()
                output.append(' ')
            elif char in pairs:
                stack.append((pairs[char], number))
                output.append(' ')
            elif char in ('」', '』', '”'):
                problems.append(number)
                output.append(' ' if stack else char)
            else:
                output.append('\n' if char == '\n' else ' ' if stack else char)
            index += 1
        result.append((number, ''.join(output)))
    problems.extend(number for _, number in stack)
    return result, sorted(set(problems))


def scoped(document, scope):
    lines = document['unquoted']
    if scope == 'headings':
        lines = [(n, line) for n, line in lines if re.match(r' {0,3}#{1,6}\s', line)]
    elif scope == 'body':
        lines = [(n, line) for n, line in lines if not re.match(r' {0,3}#{1,6}\s', line)]
    return lines


def check_result(rule, issues, unavailable=False, metrics=None):
    status = 'UNVERIFIED' if unavailable else ('FAIL' if any(i['severity'] == 'error' for i in issues)
                                             else 'WARN' if issues else 'PASS')
    result = {'rule_id': rule, 'status': status, 'issues': issues}
    if metrics is not None:
        result['metrics'] = metrics
    return result


def validate(original, revised, config):
    if isinstance(config, dict) and config.get('input_format', 'markdown') != 'markdown':
        raise InputError('Only Markdown input format is supported; HTML validation is deferred.')
    schema = loads((Path(__file__).resolve().parent.parent / 'schemas/revision-config.schema.json').read_text(encoding='utf-8'))
    schema_check(config, schema)
    original, revised = normalize(original), normalize(revised)
    before, after = parse(original), parse(revised)
    checks, disabled, required_unavailable = [], [], False
    for rule in ORDER:
        cfg = config.get(rule, {})
        default = rule in ('code', 'links', 'length') or rule == 'tags' and 'tags' in config or rule == 'phrases' and bool(cfg.get('rules'))
        if not cfg.get('enabled', default):
            disabled.append({'rule_id': rule, 'reason': 'Explicitly disabled.' if cfg.get('enabled') is False else 'Not configured.'})
            continue
        required = cfg.get('required', rule in ('code', 'links', 'length', 'tags', 'phrases'))
        issues, metrics, unavailable = [], None, False
        if rule in ('code', 'links', 'length', 'phrases', 'patterns') and (before['problems'] or after['problems']):
            unavailable = True
            for source, doc in [('original', before), ('revised', after)]:
                if doc['problems']:
                    issues.append(issue(rule, 'Unsupported or malformed Markdown prevents reliable verification.',
                                        'Use the documented Markdown subset or obtain manual verification.',
                                        'warning', doc['problems'][0], source=source))
        elif rule in ('phrases', 'patterns') and after['quote_problems']:
            unavailable = True
            issues.append(issue(rule, 'Unbalanced quotation delimiters prevent reliable prose-scope verification.',
                                'Balance or escape the intended quote delimiters, or obtain manual verification.',
                                'warning', after['quote_problems'][0]))
        elif rule == 'code':
            old, new = before['blocks'], after['blocks']
            edits = cfg.get('authorized_changes', [])
            oi, ni = set(), set()
            for edit in edits:
                a, b = edit['original_index'], edit['revised_index']
                if a is None and b is None or a is not None and (a in oi or a > len(old)) or b is not None and (b in ni or b > len(new)):
                    raise InputError()
                if a is not None: oi.add(a)
                if b is not None: ni.add(b)
            old = [(i, b) for i, b in enumerate(old, 1) if i not in oi]
            new = [(i, b) for i, b in enumerate(new, 1) if i not in ni]
            for index in range(max(len(old), len(new))):
                a = old[index] if index < len(old) else None
                b = new[index] if index < len(new) else None
                if a is None or b is None or (a[1]['info'], a[1]['content']) != (b[1]['info'], b[1]['content']):
                    item = b or a
                    issues.append(issue(rule, 'Protected block changed, removed, added or reordered.',
                                        'Restore the block and order or explicitly authorize this block edit.',
                                        line=item[1]['line'], block=item[0], source='revised' if b else 'original'))
        elif rule == 'links':
            replacements = {item['from']: item['to'] for item in cfg.get('replacements', [])}
            if len(replacements) != len(cfg.get('replacements', [])):
                raise InputError()
            protected = cfg.get('required_urls', sorted(set(before['urls'])))
            for index, url in enumerate(protected, 1):
                if replacements.get(url, url) not in after['urls']:
                    issues.append(issue(rule, 'Protected reference '+str(index)+' is missing or changed.',
                                        'Restore the exact destination or configure an authorized replacement.'))
        elif rule == 'length':
            measure = cfg.get('measure', 'visible_codepoints')
            def count(doc):
                if measure == 'visible_codepoints':
                    # Preserve literal code characters, including punctuation and Markdown-like tokens.
                    prose_count = sum(not c.isspace() for c in visible(''.join(doc['visible'])))
                    raw_code = ''.join(doc['code_visible'])
                    return prose_count + sum(not c.isspace() for c in raw_code)
                prose = visible(''.join(line for _, line in doc['prose']))
                if measure == 'prose_codepoints':
                    return sum(not c.isspace() for c in prose)
                return len(re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", prose))
            a, b = count(before), count(after)
            delta = None if a == 0 else round((b-a)*100/a, 6)
            metrics = {'measure': measure, 'original': a, 'revised': b, 'percentage_change': delta}
            if a == 0:
                unavailable = True
                issues.append(issue(rule, 'Original measured length is zero; percentage comparison is undefined.',
                                    'Supply a nonempty baseline or explicitly disable the revision length comparison.', 'warning'))
            else:
                low = cfg.get('min_ratio', 1-cfg.get('tolerance', .1))
                high = cfg.get('max_ratio', 1+cfg.get('tolerance', .1))
                if low > high:
                    raise InputError()
                if ('min_ratio' in cfg or 'max_ratio' in cfg or cfg.get('tolerance', .1) != .1 or measure != 'visible_codepoints') and not cfg.get('authorized', False):
                    raise InputError()
                if not a*low-1e-9 <= b <= a*high+1e-9:
                    issues.append(issue(rule, 'Measured revision length exceeds the configured inclusive bounds.',
                                        'Preserve the content within bounds or record an explicitly authorized length transformation.'))
        elif rule == 'tags':
            if 'values' not in cfg:
                raise InputError()
            values = cfg['values']
            if isinstance(values, str):
                separator = cfg.get('separator', ' ')
                values = values.split(separator)
            if ('count' in cfg and len(values) != cfg['count'] or any(not v.strip() or v != v.strip() for v in values) or
                    len({v.casefold() for v in values}) != len(values) or
                    any(any(c.isspace() or c in ',#' for c in v) for v in values)):
                issues.append(issue(rule, 'Configured tags violate count, uniqueness, nonempty or separator constraints.',
                                    'Supply distinct nonempty tags using the configured separator.'))
        elif rule == 'phrases':
            for index, phrase in enumerate(cfg.get('rules', []), 1):
                lines = scoped(after, phrase.get('scope', 'all'))
                needle = phrase['text']
                def contains(line):
                    if phrase.get('match', 'literal') == 'word':
                        return re.search(r'(?<!\w)'+re.escape(needle)+r'(?!\w)', line) is not None
                    return needle in line
                found = [n for n, line in lines if contains(line)]
                if (phrase['kind'] == 'required' and not found or phrase['kind'] == 'excluded' and found):
                    issues.append(issue(rule, 'Configured expression '+str(index)+' violates its scoped presence rule.',
                                        'Review the configured expression and applicable prose; preserve quotations and code.',
                                        phrase.get('severity', 'error'), found[0] if found else None))
        elif rule == 'patterns':
            prose = '\n'.join(line for _, line in scoped(after, 'all'))
            for index, pattern in enumerate(cfg.get('expressions', []), 1):
                candidates = [prose]
                if pattern.get('scope') == 'sentence_start':
                    candidates = [s.lstrip() for s in re.split(r'[。！？!?\n]|\.(?:\s|$)', prose)]
                elif pattern.get('scope') == 'article_start':
                    candidates = ['\n'.join(line for _, line in scoped(after, 'body')).lstrip()]
                occurrences = (sum(s.startswith(pattern['text']) for s in candidates)
                               if pattern.get('scope', 'all') != 'all' else prose.count(pattern['text']))
                if occurrences >= pattern.get('threshold', cfg.get('threshold', 3)):
                    issues.append(issue(rule, 'Configured repetition candidate '+str(index)+' reached its threshold.',
                                        'Review repetition in context; this is an optional editorial warning.', 'warning'))
            if cfg.get('repeated_headings', False):
                headings = [visible(line).strip().casefold() for _, line in scoped(after, 'headings')]
                if any(n >= cfg.get('threshold', 3) for n in Counter(headings).values()):
                    issues.append(issue(rule, 'Repeated headings reached the configured threshold.',
                                        'Review whether the repeated heading serves the article.', 'warning'))
            if cfg.get('sentence_endings', False):
                streak, last = 0, None
                for sentence in re.split(r'[。！？!?\n]+', prose):
                    match = re.search(r'(ありませんでした|しました|でした|ません|します|あります|できます|ます|です|である|する|だ)$', sentence.strip())
                    ending = match[1] if match else None
                    streak = streak+1 if ending and ending == last else 1 if ending else 0
                    last = ending
                    if streak == cfg.get('threshold', 3):
                        issues.append(issue(rule, 'Repeated sentence endings reached the configured threshold.',
                                            'Review sentence rhythm without automatically rewriting it.', 'warning'))
                        break
        elif rule == 'textlint':
            unavailable = True
            issues.append(issue(rule, 'External language tooling was not executed by this offline validator.',
                                'Run the existing textlint entrypoint separately in an approved prepared environment.', 'warning'))
        required_unavailable |= unavailable and required
        checks.append(check_result(rule, issues, unavailable, metrics))
    status = ('FAIL' if any(c['status'] == 'FAIL' for c in checks) else
              'UNVERIFIED' if any(c['status'] == 'UNVERIFIED' for c in checks) else
              'WARN' if any(c['status'] == 'WARN' for c in checks) else 'PASS')
    return {'schema_version': 1, 'status': status, 'checks': checks, 'disabled_checks': disabled}, (1 if status == 'FAIL' else 3 if required_unavailable else 0)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InputError()


def main(argv=None):
    output_format = 'json'
    try:
        parser = Parser(description=__doc__)
        parser.add_argument('--original')
        parser.add_argument('--revised')
        parser.add_argument('--config')
        parser.add_argument('--stdin', action='store_true')
        parser.add_argument('--format', choices=['json', 'text'], default='json')
        args = parser.parse_args(argv)
        output_format = args.format
        if args.stdin:
            if any((args.original, args.revised, args.config)):
                raise InputError()
            request = loads(bounded_read(sys.stdin.buffer, 4*MAX_BYTES))
            if not isinstance(request, dict) or set(request) != {'original', 'revised', 'config'}:
                raise InputError()
        else:
            if not all((args.original, args.revised, args.config)):
                raise InputError()
            request = {}
            for key in ('original', 'revised', 'config'):
                path = Path(getattr(args, key))
                if not path.is_file():
                    raise InputError()
                with path.open('rb') as stream:
                    request[key] = bounded_read(stream)
            request['config'] = loads(request['config'])
        result, code = validate(**request)
    except (InputError, OSError, UnicodeError, ValueError, TypeError, RecursionError) as error:
        explanation = str(error) if isinstance(error, InputError) and error.args else 'Input, configuration, encoding or supported-format validation failed.'
        result = {'schema_version': 1, 'status': 'UNVERIFIED', 'checks': [check_result('input', [
            issue('input', explanation,
                  'Provide readable bounded UTF-8 Markdown and valid configuration using the documented schema.', 'error')], True)], 'disabled_checks': []}
        code = 2
    if output_format == 'json':
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(',', ':')))
    else:
        print(result['status'])
        for check in result['checks']:
            print(check['rule_id']+': '+check['status'])
            for finding in check['issues']:
                print('  '+finding['explanation']+' '+finding['recovery'])
        for check in result['disabled_checks']:
            print(check['rule_id']+': DISABLED ('+check['reason']+')')
    return code


if __name__ == '__main__':
    sys.exit(main())
