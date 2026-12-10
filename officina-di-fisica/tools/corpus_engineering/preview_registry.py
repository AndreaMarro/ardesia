"""Verify the complete browser input registry before a terminal preview is reused."""
import argparse
import json
from pathlib import Path
import subprocess

APP = Path(__file__).resolve().parents[2]


def verify_registries(producer, candidate):
    # Every package, ID, edition and ordering is a browser input. The ledger
    # pointer is consumed only by the scientific acceptance audit after rendering.
    for registry in (producer, candidate):
        if not isinstance(registry, dict) or not isinstance(registry.get('batches'), list):
            raise ValueError('Invalid browser input registry')
    browser_inputs = lambda registry: {k: v for k, v in registry.items() if k != 'acceptanceWithdrawals'}
    if browser_inputs(producer) != browser_inputs(candidate):
        raise ValueError('Producer and candidate browser registries differ')
    if 'acceptanceWithdrawals' in producer and 'acceptanceWithdrawals' not in candidate:
        raise ValueError('Candidate dropped its scientific acceptance ledger')


def verify_producer(producer_sha):
    if len(producer_sha) != 40 or any(c not in '0123456789abcdef' for c in producer_sha):
        raise ValueError('Expected the immutable producer commit')
    path = 'editorial/batches/registry.json'
    prior = subprocess.check_output(['git', 'show', producer_sha + ':officina-di-fisica/' + path], cwd=APP)
    current = (APP / path).read_bytes()
    verify_registries(json.loads(prior), json.loads(current))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('producer_sha')
    verify_producer(parser.parse_args().producer_sha)
