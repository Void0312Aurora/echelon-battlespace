"""Check maintained Markdown path targets using only the Python standard library."""
import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

REPO = Path(__file__).resolve().parents[2]


def markdown_targets(path):
    text = path.read_text(encoding='utf-8')
    text = re.sub(r'```.*?```|~~~.*?~~~', '', text, flags=re.S)
    text = re.sub(r'`[^`\n]+`', '', text)
    for match in re.finditer(r'!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+"[^"]*")?\s*\)', text):
        destination = match.group(1) or match.group(2)
        if re.match(r'^(?:https?://|mailto:|#)', destination):
            continue
        raw = unquote(destination.split('#')[0])
        if raw:
            yield destination, raw


def check_links(repo_root=REPO):
    root = repo_root.resolve()
    # Source-owned entry points and docs, not frozen/third-party artifact prose.
    documents = [root / n for n in ('README.md', 'CONTRIBUTING.md', 'AGENTS.md', 'artifacts/README.md')]
    documents += sorted((root / 'docs').rglob('*.md'))
    documents += sorted((root / 'tools').rglob('README.md'))
    missing = []
    local_evidence = []
    external = []
    checked = 0
    for document in documents:
        if not document.is_file():
            missing.append({'document': document.relative_to(root).as_posix(), 'destination': '(document missing)'})
            continue
        for destination, raw in markdown_targets(document):
            row = {'document': document.relative_to(root).as_posix(), 'destination': destination}
            # Windows drive/UNC paths are external on every host, including Linux.
            if re.match(r'^[A-Za-z]:[/\\]|^[/\\]{2}', raw):
                external.append(row)
                continue
            target = (document.parent / raw).resolve()
            if not target.is_relative_to(root):
                external.append(row)
            elif target.is_relative_to(root / 'artifacts') and target != root / 'artifacts/README.md':
                row['present'] = target.exists()
                local_evidence.append(row)
            else:
                checked += 1
                if not target.exists():
                    missing.append(row)
    return {'status': 'failed' if missing else 'passed', 'source_path_targets_checked': checked,
            'missing_source_targets': missing, 'local_evidence_links': local_evidence,
            'external_local_links': external,
            'scope': 'Inline Markdown paths, not anchors, HTTP reachability, or technical accuracy'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        result = check_links()
    except (OSError, UnicodeError) as error:
        print(f'Link check failed: {error}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
