"""Check local Markdown/image links without requiring a public repository."""
from collections.abc import Callable
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def outside_code(content: str) -> str:
    return re.sub(r'^```[^\n]*\n.*?^```[^\n]*$', '', content, flags=re.M | re.S)


def anchors(content: str) -> set[str]:
    content = outside_code(content)
    found = set(re.findall(r'<a\s+(?:id|name)="([^"]+)"', content))
    used: dict[str, int] = {}
    for title in re.findall(r'^#{1,6}\s+(.+?)\s*#*$', content, flags=re.M):
        title = re.sub(r'<[^>]*>', '', title)
        title = re.sub(r'\[([^]]*)\]\([^)]*\)', r'\1', title)
        slug = re.sub(r'[^\w\- ]', '', title.lower()).replace(' ', '-')
        count = used.get(slug, 0)
        used[slug] = count + 1
        found.add(slug if count == 0 else f'{slug}-{count}')
    return found


def link_errors(documents: dict[str, str], exists: Callable[[str], bool]) -> list[str]:
    """Resolve links inside the selected file tree, including an offline ZIP."""
    errors = []
    anchor_cache: dict[str, set[str]] = {}
    for name, text in documents.items():
        content = outside_code(text)
        links = re.findall(r'\]\(([^)\s]+)(?:\s+"[^"]*")?\)', content)
        links += re.findall(r'(?:src|srcset|href)="([^"]+)"', content)
        for link in links:
            if link.startswith(('http:', 'https:', 'mailto:')):
                continue
            parts = urlsplit(link)
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(parts.path))) if parts.path else name
            if target.startswith(('/', '../')) or not exists(target):
                errors.append(f'{name}: missing link {link}')
            elif target.endswith('.md') and parts.fragment:
                if target not in documents:
                    errors.append(f'{name}: missing Markdown target {link}')
                    continue
                if target not in anchor_cache:
                    anchor_cache[target] = anchors(documents[target])
                if unquote(parts.fragment) not in anchor_cache[target]:
                    errors.append(f'{name}: missing section {link}')
    return errors


def translation_errors(documents: dict[str, str]) -> list[str]:
    """Compare the commands in current bilingual guides. Historical records stay separate."""
    errors = []
    for name, text in documents.items():
        path = PurePosixPath(name)
        if name.endswith('.ja.md') or not (name in ('README.md', '.github/CONTRIBUTING.md', '.github/SECURITY.md')
                                           or path.parent.as_posix() in ('docs', 'docs/advanced')):
            continue
        translation = name.removesuffix('.md') + '.ja.md'
        if translation not in documents:
            errors.append(f'{name}: missing translation {translation}')
            continue
        blocks = r'^```[^\n]*\n(.*?)^```'
        if re.findall(blocks, text, re.M | re.S) != re.findall(blocks, documents[translation], re.M | re.S):
            errors.append(f'{translation}: code blocks differ from {name}')
    return errors


def main() -> int:
    paths = [ROOT / 'README.md', ROOT / 'README.ja.md', ROOT / 'THIRD_PARTY_NOTICES.md', ROOT / 'images/README.md',
             *sorted((ROOT / 'docs').rglob('*.md')), *sorted((ROOT / '.github').glob('*.md'))]
    documents = {path.relative_to(ROOT).as_posix(): path.read_text(encoding='utf-8') for path in paths}
    errors = link_errors(documents, lambda name: (ROOT / name).exists()) + translation_errors(documents)

    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('Documentation links, section anchors, images and bilingual code blocks are valid.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
