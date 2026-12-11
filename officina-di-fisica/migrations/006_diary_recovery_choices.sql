CREATE TABLE IF NOT EXISTS diary_recovery_choices (
    user TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    run TEXT NOT NULL,
    idx INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'deferred')),
    updated INTEGER NOT NULL,
    PRIMARY KEY (user, run, idx),
    FOREIGN KEY (run, idx) REFERENCES attempts(run, idx) ON DELETE CASCADE
);
