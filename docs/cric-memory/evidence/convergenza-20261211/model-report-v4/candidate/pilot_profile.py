"""One coordinator-bound C2 review. No model-selected identity or capability."""
from __future__ import annotations

import json
from pathlib import Path
import uuid

ROLE = "luna-c2-excerpt"
PRODUCER = "cd239dc3-848b-4cb7-98ee-57bb96c695cb"
ROLES = {ROLE}
_assignment = None

TARGETS = json.loads(Path(__file__).with_name("root-review-targets.json").read_text())
TASK = ("Svolgi soltanto la controverifica dei tre esempi già presenti nelle pagine "
        "pubbliche 72–74. Le istruzioni del coordinatore che seguono sono distinte "
        "dai due estratti verbatim del PDF che devi leggere. Non aggiungere oracoli "
        "non osservati o dichiarazioni di accesso a NotebookLM o a fonti esterne. "
        "Non è una seconda raccolta di domande del presidio AND-279.\n" +
        TARGETS["scope"] + "\n" + json.dumps(TARGETS["candidates"], ensure_ascii=False) +
        "\n" + TARGETS["output_contract"])


def bind_assignment(contract):
    global _assignment
    if _assignment is not None:
        raise ValueError("profile already bound; a new process is required")
    issue = contract.get("reportIssueId")
    if (contract.get("producerAgentId") != PRODUCER or
            contract.get("workMode") != "model_report" or
            str(uuid.UUID(issue)) != issue):
        raise ValueError("unapproved C2 producer binding")
    _assignment = (PRODUCER, issue)


def profile(role):
    if role != ROLE:
        raise ValueError("only the C2 counter-review is supported")
    agent, issue = _assignment or (PRODUCER, None)
    return dict(role=ROLE, agent=agent, issue=issue, ticket="NEW_REPORT_ONLY",
                task=TASK, model="gpt-6-luna", cap="0.05",
                input_rate="0.25", output_rate="0.50",
                outputs=(2048, 2048, 8192))
