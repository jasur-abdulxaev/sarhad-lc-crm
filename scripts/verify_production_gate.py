"""Require a protected production environment before an Actions deployment."""

import argparse
import json
import os
import re
from urllib.request import HTTPRedirectHandler, Request, build_opener


class GateError(RuntimeError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def github_reader():
    repository = os.environ['GITHUB_REPOSITORY']
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repository):
        raise GateError('Unexpected GitHub repository.')
    if os.environ['GITHUB_API_URL'] != 'https://api.github.com':
        raise GateError('Unexpected GitHub API origin.')
    token = os.environ['GH_TOKEN']
    if not token:
        raise GateError('Read-only Actions token missing.')
    base = f'https://api.github.com/repos/{repository}'
    opener = build_opener(NoRedirect())

    def read(path):
        request = Request(base + path, headers={
            'Accept': 'application/vnd.github+json',
            'Authorization': 'Bearer ' + token,
        })
        try:
            with opener.open(request, timeout=15) as response:
                return json.load(response)
        except (OSError, ValueError) as exc:
            raise GateError('GitHub production protection could not be verified.') from exc

    return read


def verify(read, *, run_id=None):
    env = read('/environments/production')
    if env['name'] != 'production' or type(env['id']) is not int or env['id'] <= 0:
        raise GateError('Production environment is missing or invalid.')
    if not any(rule['type'] == 'required_reviewers' and rule.get('reviewers')
               for rule in env['protection_rules']):
        raise GateError('Production environment requires at least one reviewer.')
    policy = env['deployment_branch_policy']
    if not policy or policy['custom_branch_policies'] is not True or policy['protected_branches'] is not False:
        raise GateError('Production environment requires a custom main-only policy.')
    branches = read('/environments/production/deployment-branch-policies?per_page=100')
    rules = branches['branch_policies']
    if (branches['total_count'] != 1 or len(rules) != 1
            or rules[0]['name'] != 'main' or rules[0].get('type', 'branch') != 'branch'):
        raise GateError('Only the main branch may deploy to production.')

    if run_id is not None:
        reviews = read(f'/actions/runs/{run_id}/approvals')
        states = {review['state'] for review in reviews if any(
            item['id'] == env['id'] and item['name'] == 'production' for item in review['environments']
        )}
        if states != {'approved'}:
            raise GateError('This workflow run has no unambiguous production approval.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--require-approval', action='store_true')
    args = parser.parse_args()
    try:
        if os.environ['GITHUB_REF'] != 'refs/heads/main' or os.environ['GITHUB_RUN_ATTEMPT'] != '1':
            raise GateError('Dispatch a new production run from main.')
        run_id = os.environ['GITHUB_RUN_ID'] if args.require_approval else None
        if run_id is not None and not re.fullmatch(r'[1-9][0-9]*', run_id):
            raise GateError('Invalid workflow run ID.')
        verify(github_reader(), run_id=run_id)
    except GateError as exc:
        parser.exit(1, f'Production gate blocked: {exc}\n')
    except (KeyError, TypeError, ValueError):
        parser.exit(1, 'Production gate blocked: required GitHub data is unavailable.\n')
    print('Production gate verified.')


if __name__ == '__main__':
    main()
