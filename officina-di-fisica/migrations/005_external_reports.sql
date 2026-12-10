CREATE TABLE IF NOT EXISTS external_reports (
    user TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    id TEXT NOT NULL,
    course TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    payload TEXT,
    created INTEGER NOT NULL,
    withdrawn INTEGER,
    PRIMARY KEY (user, id)
);
CREATE INDEX IF NOT EXISTS external_reports_learner_course
ON external_reports(user, course, created DESC, id);
