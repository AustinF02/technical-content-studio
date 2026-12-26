"""Offline author preferences. No implicit persistence or source-content execution."""
import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile

SCHEMAS = Path(__file__).resolve().parents[1] / 'schemas'
CATEGORIES = frozenset({'stable_preference', 'language_preference', 'platform_preference',
    'project_preference', 'document_correction', 'factual_correction', 'temporary_exception',
    'product_improvement', 'sensitive_information', 'ambiguous_correction'})
PREFERENCE_CATEGORIES = frozenset({'stable_preference', 'language_preference',
                                  'platform_preference', 'project_preference'})
MAX_BYTES = 1024 * 1024


class ConfigurationError(ValueError):
    """Safe error message; never contains imported values or paths."""


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def parse_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ConfigurationError('Duplicate JSON property.')
            result[key] = value
        return result
    try:
        if len(text.encode('utf-8')) > MAX_BYTES:
            raise ConfigurationError('Input exceeds size limit.')
        return json.loads(text, object_pairs_hook=pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(ConfigurationError('Nonfinite number.')))
    except (ValueError, UnicodeError, RecursionError) as error:
        raise ConfigurationError('Invalid JSON input.') from error


def read_json(path):
    try:
        with Path(path).open('rb') as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ConfigurationError('Input exceeds size limit.')
        return parse_json(data.decode('utf-8'))
    except (UnicodeError, ValueError) as error:
        raise ConfigurationError('Invalid JSON input.') from error


def _validate(value, schema, root, depth=0):
    """Validate the documented schema subset used by the bundled contracts."""
    if depth > 40:
        raise ConfigurationError('Configuration nesting limit exceeded.')
    if '$ref' in schema:
        reference = schema['$ref']
        if not reference.startswith('#/'):
            filename, reference = reference.split('#', 1)
            if filename != 'author-profile.schema.json':
                raise ConfigurationError('Unsupported bundled schema reference.')
            root = read_json(SCHEMAS / filename)
            reference = '#' + reference
        target = root
        for part in reference.removeprefix('#/').split('/'):
            target = target[part]
        return _validate(value, target, root, depth + 1)
    for constraint in schema.get('allOf', []):
        _validate(value, constraint, root, depth + 1)
    if 'if' in schema:
        try:
            _validate(value, schema['if'], root, depth + 1)
        except ConfigurationError:
            pass
        else:
            _validate(value, schema.get('then', {}), root, depth + 1)
    types = {'object': dict, 'array': list, 'string': str, 'integer': int,
             'number': (int, float), 'boolean': bool}
    kind = schema.get('type')
    if kind and (not isinstance(value, types[kind]) or kind in ('integer', 'number') and isinstance(value, bool)):
        raise ConfigurationError('Incorrect configuration type.')
    if 'const' in schema and value != schema['const']:
        raise ConfigurationError('Unsupported schema version.')
    if 'enum' in schema and value not in schema['enum']:
        raise ConfigurationError('Unsupported configuration choice.')
    if isinstance(value, dict):
        if any(key not in value for key in schema.get('required', [])):
            raise ConfigurationError('Required configuration property missing.')
        properties = schema.get('properties', {})
        for key, item in value.items():
            if not isinstance(key, str) or len(key) > 128 or not key.strip():
                raise ConfigurationError('Invalid configuration key.')
            child = properties.get(key, schema.get('additionalProperties', True))
            if child is False:
                raise ConfigurationError('Unknown configuration property.')
            if isinstance(child, dict):
                _validate(item, child, root, depth + 1)
    if isinstance(value, list):
        if len(value) > schema.get('maxItems', 1000):
            raise ConfigurationError('Too many configuration items.')
        if schema.get('uniqueItems') and len({canonical(x) for x in value}) != len(value):
            raise ConfigurationError('Duplicate configuration item.')
        for item in value:
            _validate(item, schema.get('items', {}), root, depth + 1)
    if isinstance(value, str):
        if not schema.get('minLength', 0) <= len(value) <= schema.get('maxLength', 4096):
            raise ConfigurationError('Invalid configuration string length.')
        if '\x00' in value:
            raise ConfigurationError('Invalid configuration string.')
    if kind in ('integer', 'number'):
        if not schema.get('minimum', float('-inf')) <= value <= schema.get('maximum', float('inf')):
            raise ConfigurationError('Configuration number outside limits.')


def validate(value, name):
    schema = read_json(SCHEMAS / (name + '.schema.json'))
    _validate(value, schema, schema)
    return copy.deepcopy(value)


def validate_preferences(value):
    schema = read_json(SCHEMAS / 'author-profile.schema.json')
    _validate(value, schema['$defs']['preferences'], schema)
    return copy.deepcopy(value)


def validate_profile(value):
    result = validate(value, 'author-profile')
    scopes = [result.get('defaults', {})]
    for layer in ('languages', 'platforms', 'projects'):
        scopes.extend(result.get(layer, {}).values())
    for preferences in scopes:
        settings = preferences.get('memory', {})
        if settings.get('candidate_threshold', 2) > settings.get('approval_prompt_threshold', 3):
            raise ConfigurationError('Invalid memory thresholds.')
    return result


def validate_memory(value):
    validate(value, 'editorial-memory')
    ids = set()
    for entry in value['entries']:
        if entry['id'] in ids:
            raise ConfigurationError('Duplicate memory entry.')
        ids.add(entry['id'])
        validate_preferences({entry['key']: entry['value']})
        category, scope = entry['category'], entry['scope']
        required = {'language_preference': 'language', 'platform_preference': 'platform',
                    'project_preference': 'project'}.get(category)
        if category not in PREFERENCE_CATEGORIES or (required and required not in scope):
            raise ConfigurationError('Invalid preference scope.')
        if len(scope) != (1 if required else 0):
            raise ConfigurationError('Ambiguous preference scope.')
    settings = value['settings']
    if settings['candidate_threshold'] > settings['approval_prompt_threshold']:
        raise ConfigurationError('Invalid memory thresholds.')
    return copy.deepcopy(value)


def new_memory(candidate_threshold=2, approval_prompt_threshold=3):
    result = {'schema_version': 1, 'entries': [], 'settings': {
        'candidate_threshold': candidate_threshold, 'approval_prompt_threshold': approval_prompt_threshold}}
    return validate_memory(result)


def record_feedback(memory, *, category, key, value, event_id, scope=None, allow_candidates=False):
    result = validate_memory(memory)
    if category not in CATEGORIES:
        raise ConfigurationError('Unknown feedback category.')
    if allow_candidates is not True or category not in PREFERENCE_CATEGORIES:
        return result
    validate_preferences({key: value})
    if not isinstance(event_id, str) or not 1 <= len(event_id) <= 128:
        raise ConfigurationError('Invalid occurrence identifier.')
    scope = {} if scope is None else scope
    identity = hashlib.sha256(canonical([category, scope, key, value]).encode()).hexdigest()
    occurrence = hashlib.sha256(event_id.encode()).hexdigest()
    entry = next((x for x in result['entries'] if x['id'] == identity), None)
    if entry is None:
        entry = {'id': identity, 'category': category, 'scope': scope, 'key': key, 'value': value,
                 'state': 'observed', 'occurrence_ids': [], 'suggestion_due': False}
        result['entries'].append(entry)
    if entry['state'] in ('rejected', 'removed') or occurrence in entry['occurrence_ids']:
        return result
    entry['occurrence_ids'].append(occurrence)
    count = len(entry['occurrence_ids'])
    if entry['state'] != 'approved':
        entry['state'] = 'candidate' if count >= result['settings']['candidate_threshold'] else 'observed'
        entry['suggestion_due'] = count >= result['settings']['approval_prompt_threshold']
    return validate_memory(result)


def update_memory(memory, identity, operation, *, authorized=False, value=None):
    result = validate_memory(memory)
    if authorized is not True:
        raise ConfigurationError('Explicit preference-change authorization required.')
    entry = next((x for x in result['entries'] if x['id'] == identity), None)
    if entry is None or operation not in ('approve', 'reject', 'edit', 'remove'):
        raise ConfigurationError('Invalid memory operation.')
    if operation == 'edit':
        validate_preferences({entry['key']: value})
        # Keep the original as a tombstone so the rejected original cannot resurface.
        original = copy.deepcopy(entry)
        entry['state'] = 'removed'
        original['value'] = value
        original['id'] = hashlib.sha256(canonical([original['category'], original['scope'],
                                                   original['key'], value]).encode()).hexdigest()
        if original['id'] == entry['id']:
            raise ConfigurationError('Edit must change the preference.')
        original['state'] = 'candidate'
        original['occurrence_ids'] = []
        original['suggestion_due'] = False
        result['entries'].append(original)
    else:
        entry['state'] = {'approve': 'approved', 'reject': 'rejected', 'remove': 'removed'}[operation]
        entry['suggestion_due'] = False
    return validate_memory(result)


def resolve_preferences(profile=None, *, memory=None, current=None, document=None,
                        language=None, platform=None, project=None, skill_defaults=None):
    profile = validate_profile(profile) if profile is not None else {'schema_version': 1}
    memory = validate_memory(memory) if memory is not None else new_memory()
    resolved, sources, warnings = {}, {}, []

    def overlay(target, values, layer, prefix=''):
        for key, value in values.items():
            path = prefix + key
            if isinstance(value, dict):
                target.setdefault(key, {})
                overlay(target[key], value, layer, path + '.')
            else:
                target[key] = copy.deepcopy(value)
                sources[path] = layer

    def merge_approved(target, values):
        for key, value in values.items():
            if isinstance(value, dict):
                target.setdefault(key, {})
                merge_approved(target[key], value)
            elif key in target and target[key] != value:
                raise ConfigurationError('Conflicting approved memory preferences.')
            else:
                target[key] = copy.deepcopy(value)

    def leaves(values, prefix=''):
        result = {}
        for key, value in values.items():
            path = prefix + key
            if isinstance(value, dict):
                result.update(leaves(value, path + '.'))
            else:
                result[path] = value
        return result

    overlay(resolved, validate_preferences({} if skill_defaults is None else skill_defaults), 'skill_default')
    for layer, selector, selected in [('global', None, profile.get('defaults', {})),
        ('language', language, profile.get('languages', {}).get(language, {})),
        ('platform', platform, profile.get('platforms', {}).get(platform, {})),
        ('project', project, profile.get('projects', {}).get(project, {}))]:
        category = {'global': 'stable_preference', 'language': 'language_preference',
                    'platform': 'platform_preference', 'project': 'project_preference'}[layer]
        matched = {}
        for entry in memory['entries']:
            if entry['state'] != 'approved' or entry['category'] != category:
                continue
            if layer != 'global' and (selector is None or entry['scope'].get(layer) != selector):
                continue
            merge_approved(matched, {entry['key']: entry['value']})
        memory_leaves, profile_leaves = leaves(matched), leaves(selected)
        for path in memory_leaves.keys() & profile_leaves.keys():
            if memory_leaves[path] != profile_leaves[path]:
                warnings.append('Profile retained over conflicting approved memory at ' + layer
                                + ' layer (' + path + ').')
        overlay(resolved, matched, layer)
        overlay(resolved, selected, layer)
    overlay(resolved, validate_preferences({} if document is None else document), 'document')
    overlay(resolved, validate_preferences({} if current is None else current), 'current')
    return {'schema_version': 1, 'status': 'WARN' if warnings else 'PASS', 'resolved': resolved,
            'sources': sources, 'warnings': sorted(set(warnings))}


def default_profile_path(environ=None, platform_name=None):
    env = os.environ if environ is None else environ
    platform_name = os.name if platform_name is None else platform_name
    if platform_name == 'nt':
        base = Path(env.get('APPDATA', str(Path.home() / 'AppData/Roaming')))
    else:
        base = Path(env.get('XDG_CONFIG_HOME', str(Path.home() / '.config')))
    return base / 'technical-content-studio/author-profile.json'


def save_private_json(path, value, *, authorized=False, replace=False, expected_digest=None, kind='author-profile'):
    if authorized is not True:
        raise ConfigurationError('Explicit private-storage authorization required.')
    if kind not in ('author-profile', 'editorial-memory'):
        raise ConfigurationError('Unsupported private state kind.')
    (validate_memory if kind == 'editorial-memory' else validate_profile)(value)
    path = Path(path).expanduser().absolute()
    for parent in (path, *path.parents):
        if parent.is_symlink() or (parent.is_dir() and (parent / '.git').exists()):
            raise ConfigurationError('Unsafe private-storage location.')
    if not path.parent.is_dir():
        raise ConfigurationError('Private storage directory must already exist.')
    if os.name != 'nt' and path.parent.stat().st_mode & 0o022:
        raise ConfigurationError('Private storage directory must not be writable by other users.')
    existing = path.exists()
    if existing:
        if not replace or expected_digest is None:
            raise ConfigurationError('Explicit replacement and current digest required.')
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected_digest:
            raise ConfigurationError('Private storage changed; reload before replacing.')
    data = (canonical(value) + '\n').encode('utf-8')
    descriptor, temporary = tempfile.mkstemp(prefix='.tcs-', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            if os.name != 'nt':
                os.fchmod(stream.fileno(), 0o600)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if existing:
            if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != expected_digest:
                raise ConfigurationError('Private storage changed; reload before replacing.')
            os.replace(temporary, path)
        else:
            # Atomic create without overwriting a concurrently created profile.
            os.link(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
