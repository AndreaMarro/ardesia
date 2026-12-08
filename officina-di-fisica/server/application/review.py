"""Private product-review feedback; Core owns the account and its session.

This service records what a reviewer reports. It does not create reading,
assessment, scientific-approval or publication receipts.
"""
import base64
import binascii
import hashlib
import json
import re
import secrets
import time

from ..domain.errors import Problem, require

MAX_RECORD = 256 * 1024
MAX_IMAGE = 12 * 1024 * 1024
PART = 192 * 1024
MAX_IMAGE_TOTAL = 64 * 1024 * 1024
MIMES = {'image/png', 'image/jpeg', 'image/webp'}


def now():
    return int(time.time() * 1000)


def packed(value):
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
    except (ValueError, TypeError, RecursionError):
        raise Problem('Il riscontro contiene dati non validi.') from None


def text(value, limit, label):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit
            and not any(ord(c) < 32 for c in value), label)
    return value.strip()


def new_code():
    value = base64.b32encode(secrets.token_bytes(20)).decode('ascii')
    return 'CRIC-' + '-'.join(value[i:i + 4] for i in range(0, len(value), 4))


def code_hash(value):
    # A generated 160-bit secret needs no human-password dictionary defence.
    # The code is used only in POST bodies and is never retained in plaintext.
    require(isinstance(value, str) and len(value) <= 128, 'Codice personale non valido.', 401)
    value = re.sub(r'[\s-]', '', value.upper())
    require(re.fullmatch(r'CRIC[A-Z2-7]{32}', value), 'Codice personale non valido.', 401)
    return hashlib.sha256(('cric/product-review/resume/v1:' + value).encode()).hexdigest()


def record_command(command):
    require(isinstance(command, dict), 'Riscontro non valido.')
    key = text(command.get('key'), 240, 'Identificatore del riscontro non valido.')
    require(key != '__proto__', 'Identificatore del riscontro non valido.')
    request_id = text(command.get('requestId'), 96, 'Identificatore del salvataggio non valido.')
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]*', request_id), 'Identificatore del salvataggio non valido.')
    revision = command.get('baseRevision')
    require(type(revision) is int and 0 <= revision <= 2_000_000_000, 'Revisione del riscontro non valida.')
    value = command.get('value')
    require(isinstance(value, dict), 'Il riscontro deve essere un oggetto.')
    text(value.get('type'), 80, 'Tipo del riscontro non valido.')
    for field in ('resourceId', 'sourceCommit', 'deviceId'):
        if field in value and value[field] is not None:
            text(value[field], 256, 'Contesto del riscontro non valido.')
    raw = packed(value)
    require(len(raw.encode()) <= MAX_RECORD, 'Riscontro troppo grande: massimo 256 KiB. Dividilo in più annotazioni.', 413)
    force = command.get('forceVariant', False)
    require(type(force) is bool, 'Scelta di conflitto non valida.')
    return {'key': key, 'requestId': request_id, 'baseRevision': revision,
            'value': value, 'raw': raw, 'forceVariant': force}


def blob_id(value):
    require(isinstance(value, str) and re.fullmatch(r'img-[a-f0-9]{64}', value), 'Immagine non disponibile.', 404)
    return value


class Review:
    def __init__(self, repository, user):
        self.repo = repository
        self.user = user

    def me(self):
        if not self.user or self.user['role'] != 'lettore':
            return None
        return self.repo.profile(self.user['id'])

    def require_profile(self):
        profile = self.me()
        require(profile, 'Riprendi la revisione con il tuo codice personale.', 401)
        return profile

    def join(self, data):
        name = text(data.get('name'), 80, 'Scrivi il nome o uno pseudonimo riconoscibile (massimo 80 caratteri).')
        role = text(data.get('role', 'revisore'), 80, 'Indica da quale punto di vista fai la revisione.')
        code = new_code()
        profile = self.repo.create_profile(self.user, name, role, code_hash(code), now())
        return {'profile': profile, 'resumeCode': code}

    def resume(self, data):
        profile = self.repo.find_code(code_hash(data.get('code')))
        require(profile, 'Codice personale non valido.', 401)
        return {'profile': profile}

    def rotate(self):
        profile = self.require_profile()
        code = new_code()
        self.repo.rotate_code(profile['id'], code_hash(code), now())
        return {'profile': self.repo.profile(profile['id']), 'resumeCode': code}

    def records(self, params):
        profile = self.require_profile()
        require(set(params) <= {'cursor', 'limit'}, 'Parametri della revisione non validi.')
        cursor = params.get('cursor', '')
        require(isinstance(cursor, str) and len(cursor) <= 240, 'Pagina della revisione non valida.')
        limit = params.get('limit', '12')
        require(isinstance(limit, str) and limit.isascii() and limit.isdecimal() and 1 <= int(limit) <= 12,
                'Pagina della revisione non valida.')
        return self.repo.records(profile['id'], cursor, int(limit))

    def save(self, data):
        profile = self.require_profile()
        records = data.get('records')
        require(isinstance(records, list) and 1 <= len(records) <= 8, 'Salva da uno a otto riscontri per richiesta.')
        commands = [record_command(item) for item in records]
        require(len({c['requestId'] for c in commands}) == len(commands), 'Salvataggio ripetuto nella stessa richiesta.')
        return {'results': [self.repo.save(profile['id'], command, now()) for command in commands]}

    def upload(self, data):
        profile = self.require_profile()
        phase = data.get('phase')
        key = blob_id(data.get('id'))
        if phase == 'open':
            size, sha, mime = (data.get(k) for k in ('size', 'sha256', 'mime'))
            require(type(size) is int and 0 < size <= MAX_IMAGE, 'Immagine troppo grande: massimo 12 MiB.', 413)
            require(mime in MIMES and key == 'img-' + str(sha), 'Formato dell’immagine non valido.')
            return self.repo.open_blob(profile['id'], {'id': key, 'size': size, 'sha256': sha, 'mime': mime},
                                       now(), PART, MAX_IMAGE_TOTAL)
        if phase == 'part':
            index = data.get('part')
            require(type(index) is int and 0 <= index < (MAX_IMAGE + PART - 1) // PART, 'Parte dell’immagine non valida.')
            encoded = data.get('data')
            require(isinstance(encoded, str) and len(encoded) <= (PART + 2) // 3 * 4, 'Parte dell’immagine troppo grande.', 413)
            try:
                raw = base64.b64decode(encoded, validate=True)
            except (ValueError, TypeError, binascii.Error):
                raise Problem('Parte dell’immagine non valida.') from None
            return self.repo.blob_part(profile['id'], key, index, raw, now(), PART)
        require(phase == 'complete', 'Azione sull’immagine non valida.')
        return self.repo.complete_blob(profile['id'], key, now())

    def blob(self, key, params):
        profile = self.require_profile()
        blob_id(key)
        require(set(params) <= {'part'}, 'Parametri dell’immagine non validi.')
        index = params.get('part', '0')
        require(isinstance(index, str) and index.isascii() and index.isdecimal() and len(index) <= 3,
                'Parte dell’immagine non valida.')
        return self.repo.read_blob(profile['id'], key, int(index), PART)
