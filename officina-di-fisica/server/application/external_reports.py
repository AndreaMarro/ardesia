"""Authenticated intake of learner declarations, separate from native evidence."""
from datetime import datetime, timezone
import json
import re

from ..domain.catalog import in_course
from ..domain.errors import Problem, require
from ..domain.identity import need_user
from ..domain.external_reports import InvalidSignal, normalize_report

PAGE_SIZE = 12


def project(row):
    """A withdrawn declaration retains only its owner-scoped receipt."""
    meta = {'eventId': row['id'], 'course': row['course'], 'createdAt': row['created'],
            'withdrawnAt': row['withdrawn'], 'status': 'withdrawn' if row['withdrawn'] is not None else 'active'}
    return meta if row['withdrawn'] is not None else {**json.loads(row['payload']), **meta}


class ExternalReports:
    def __init__(self, repo, user, rows, course, normalize_source_url):
        need_user(user)
        require(repo.entitled(user, rows, course), 'Accesso al percorso richiesto.', 403)
        self.repo, self.user, self.course = repo, user, course
        self.normalize_source_url = normalize_source_url
        lessons = [r for r in in_course(rows, course) if r['kind'] == 'lesson']
        self.skills = [{'id': r['id'], 'title': r['title']} for r in
                       sorted(lessons, key=lambda r: (r.get('order', 0), r['id']))]
        self.allowed_skills = {course: {r['id'] for r in lessons}}

    def page(self, params):
        require(set(params) <= {'page'}, 'Filtro della segnalazione sconosciuto.')
        raw = params.get('page', '1')
        require(isinstance(raw, str) and re.fullmatch(r'[1-9][0-9]{0,4}', raw), 'Pagina non valida.')
        page = int(raw)
        rows, total = self.repo.page(self.user['id'], self.course, (page - 1) * PAGE_SIZE, PAGE_SIZE)
        return {'course': self.course, 'page': page, 'pageSize': PAGE_SIZE, 'total': total,
                'skills': self.skills, 'items': [project(row) for row in rows]}

    def submit(self, payload):
        require(isinstance(payload, dict) and payload.get('course') == self.course,
                'Il percorso della segnalazione non coincide con la richiesta.')
        try:
            report = normalize_report(payload, authenticated_user_id=self.user['id'],
                                      allowed_skills=self.allowed_skills,
                                      now=datetime.fromtimestamp(self.repo.now(), timezone.utc),
                                      normalize_source_url=self.normalize_source_url)
        except InvalidSignal as error:
            raise Problem(str(error), 400) from error
        old = self.repo.find(self.user['id'], report['eventId'])
        if old is not None:
            require(old['content_hash'] == report['contentHash'],
                    'Lo stesso identificatore è già associato a una segnalazione diversa.', 409)
            return {'report': project(old), 'duplicate': True}
        self.repo.insert(self.user['id'], report, self.repo.now())
        return {'report': project(self.repo.find(self.user['id'], report['eventId'])), 'duplicate': False}

    def withdraw(self, event_id, payload):
        require(payload == {}, 'Il ritiro non accetta altri dati.')
        require(re.fullmatch(r'[a-f0-9]{64}', event_id), 'Segnalazione non valida.')
        # Keep the canonical URL path free of colons; the logical event ID is unchanged.
        event_id = 'external:' + event_id
        old = self.repo.find(self.user['id'], event_id)
        require(old is not None and old['course'] == self.course, 'Segnalazione assente.', 404)
        self.repo.withdraw(self.user['id'], event_id, self.repo.now())
        return {'report': project(self.repo.find(self.user['id'], event_id))}
