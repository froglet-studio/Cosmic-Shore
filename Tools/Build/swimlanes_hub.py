#!/usr/bin/env python3
"""swimlanes_hub: what people did on the Froglet Hub's Swim lanes, written into the repo.

    python3 Tools/Build/swimlanes_hub.py collect --atlas URL     # .github/workflows/swim-lanes.yml, every hour
    python3 Tools/Build/swimlanes_hub.py --self-test

The Hub's Changes page (froglet-tools hub/test/app/lanes.js) keeps a claim, a hand-off, a test answer or an approval on
the Atlas server the moment it is pressed. `collect` asks the server what waits, turns it into the files /swimlanes and
/approve read (Tools/Build/handoff.py import, the same rules as a sync by hand), pushes them to the branch
`swimlanes-inbox`, then tells the server what was written and what was refused. The server marks nothing until the push
went through, and an id is made from what was done and when, so a run that dies half way is simply done again.

`swimlanes-inbox` holds only Docs/Handoffs and Docs/Approvals files, never merges and never has to: both tools read
every branch pushed in the last 60 days. `collect` renews its date once a month so its answers never fall out of that.
The server lets in this workflow alone, by the token GitHub signs for the run (OIDC); no secret is stored.
"""
import argparse, datetime, json, os, shutil, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
INBOX = 'swimlanes-inbox'
FOLDERS = ('Docs/Handoffs', 'Docs/Approvals')
RENEW_DAYS = 30
AGENT = {'User-Agent': 'froglet-swim-lanes'}      # Cloudflare refuses Python's own


def git(*a, cwd=ROOT, check=True):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if check and r.returncode:
        raise SystemExit(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[-400:]}')
    return r.stdout


def ask(url, token, body=None):
    req = urllib.request.Request(url, headers={**AGENT, 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'},
                                 data=None if body is None else json.dumps(body).encode('utf-8'))
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def run_token():
    """The token GitHub signs for this one run, for the Atlas server only."""
    url, tok = os.environ.get('ACTIONS_ID_TOKEN_REQUEST_URL'), os.environ.get('ACTIONS_ID_TOKEN_REQUEST_TOKEN')
    if not url or not tok:
        raise SystemExit('no run token: this runs in .github/workflows/swim-lanes.yml, which has id-token: write')
    return ask(url + '&audience=froglet-atlas', tok)['value']


def new_files(root):
    """The files under the two folders that the import wrote (untracked or changed in the working tree)."""
    out = git('status', '--porcelain', '--untracked-files=all', '-z', '--', *FOLDERS, cwd=root)
    return [row[3:] for row in out.split('\0') if row and row[0] != 'D' and row[1] != 'D']


def push_inbox(root, files, now=None):
    """Put `files` on the inbox branch and push it. Nothing new and a recent branch: nothing pushed."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    git('fetch', '-q', 'origin', f'+refs/heads/{INBOX}:refs/remotes/origin/{INBOX}', cwd=root, check=False)
    have = bool(git('rev-parse', '-q', '--verify', f'origin/{INBOX}', cwd=root, check=False).strip())
    if not have and not files:
        return False
    tree = tempfile.mkdtemp(prefix='swim-inbox-')
    try:
        if have:
            git('worktree', 'add', '-q', '--detach', tree, f'origin/{INBOX}', cwd=root)
        else:
            git('worktree', 'add', '-q', '--detach', '--no-checkout', tree, cwd=root)
            git('checkout', '-q', '--orphan', 'swim-inbox-new', cwd=tree)
            git('read-tree', '--empty', cwd=tree)
        for f in files:
            os.makedirs(os.path.dirname(os.path.join(tree, f)), exist_ok=True)
            shutil.copyfile(os.path.join(root, f), os.path.join(tree, f))
        if files:
            git('add', '--', *files, cwd=tree)
        same = have and subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=tree).returncode == 0
        if same:
            last = int(git('log', '-1', '--format=%ct', cwd=tree).strip() or 0)
            if now.timestamp() - last < RENEW_DAYS * 86400:
                return False
        msg = 'docs(handoff): keep the inbox in the 60 days the board reads' if same else f'docs(handoff): {len(files)} file(s) from the Hub\'s Swim lanes'
        git('-c', 'user.name=swim-lanes', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com',
            'commit', '-q', '--allow-empty', '-m', msg + ' [skip ci]', cwd=tree)
        git('push', '-q', 'origin', f'HEAD:refs/heads/{INBOX}', cwd=tree)
        git('fetch', '-q', 'origin', f'+refs/heads/{INBOX}:refs/remotes/origin/{INBOX}', cwd=root)
        return True
    finally:
        git('worktree', 'remove', '--force', tree, cwd=root, check=False)
        shutil.rmtree(tree, ignore_errors=True)


def collect(atlas):
    inbox, token = atlas.rstrip('/') + '/api/hub/lanes/inbox', run_token()
    actions = ask(inbox, token).get('actions', [])
    done = {'applied': [], 'refused': []}
    if actions:
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as fh:
            json.dump(actions, fh)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'handoff.py'), 'import', fh.name], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        os.unlink(fh.name)
        if r.returncode:
            raise SystemExit(f'handoff.py import failed: {r.stderr.strip()[-600:]}')
        done = json.loads(r.stdout)
    push_inbox(ROOT, new_files(ROOT))
    if actions:
        ask(inbox, token, done)
    print(f'{len(actions)} waiting: {len(done["applied"])} written, {len(done["refused"])} refused')
    for aid, why in done['refused']:
        print(f'  refused {aid}: {why}')


def self_test():
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        origin, work = os.path.join(tmp, 'o.git'), os.path.join(tmp, 'w')
        git('init', '-q', '--bare', origin, cwd=tmp)
        git('init', '-q', '-b', 'bleeding-edge', work, cwd=tmp)
        git('config', 'user.name', 't', cwd=work), git('config', 'user.email', 't@t', cwd=work)
        open(os.path.join(work, 'game.cs'), 'w').write('x')
        git('add', '.', cwd=work), git('commit', '-q', '-m', 'game', cwd=work), git('remote', 'add', 'origin', origin, cwd=work)
        git('push', '-q', 'origin', 'bleeding-edge', cwd=work)

        def write(f, text):
            os.makedirs(os.path.dirname(os.path.join(work, f)), exist_ok=True)
            open(os.path.join(work, f), 'w').write(text)

        def held():
            return git('ls-tree', '-r', '--name-only', INBOX, cwd=origin).split()
        if push_inbox(work, []):
            bad.append('nothing to write made an inbox')                                  # negative control
        write('Docs/Handoffs/H-1.json', '{}')
        write('Assets/Other.cs', 'y')
        if new_files(work) != ['Docs/Handoffs/H-1.json']:
            bad.append(f'the files the import wrote were read as {new_files(work)}')
        if not push_inbox(work, new_files(work)) or held() != ['Docs/Handoffs/H-1.json']:
            bad.append(f'the first inbox holds {held()}, not the one hand-off alone')
        if push_inbox(work, new_files(work)):
            bad.append('the same file again was pushed again')                            # negative control
        write('Docs/Approvals/Yash/a.reply.json', '{}')
        push_inbox(work, new_files(work))
        if held() != ['Docs/Approvals/Yash/a.reply.json', 'Docs/Handoffs/H-1.json']:
            bad.append(f'a second run lost what the first wrote: {held()}')
        later = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=RENEW_DAYS + 1)
        if not push_inbox(work, [], later) or len(held()) != 2:
            bad.append('a quiet inbox was not renewed')
        if git('status', '--porcelain', '--', 'game.cs', cwd=work).strip() or git('branch', '--show-current', cwd=work).strip() != 'bleeding-edge':
            bad.append('the checkout was moved')
    print('self-test: ' + ('ok' if not bad else 'FAILED: ' + '; '.join(bad)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', nargs='?', choices=['collect'])
    ap.add_argument('--atlas')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd != 'collect' or not a.atlas:
        ap.error('collect --atlas URL')
    return collect(a.atlas)


if __name__ == '__main__':
    sys.exit(main())
