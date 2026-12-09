"""Shared helpers for the unit tests (not a test module itself).

Puts tools/ on sys.path so the build scripts can be imported as modules,
and offers a throw-away copy of the repository for tests that have to
run a script which writes files (tools/build.py writes next to itself).
"""

import contextlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import warnings

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TOOLS = os.path.join(REPO, 'tools')
SRC = os.path.join(REPO, 'src')
JS = os.path.join(REPO, 'js')
LANGS = ['hr', 'en', 'it', 'de']

# importing the tools must not leave .pyc files in tools/
sys.dont_write_bytecode = True

if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)


def src_pages():
    return sorted(f for f in os.listdir(SRC) if f.endswith('.html'))


def read(*parts):
    with open(os.path.join(REPO, *parts), encoding='utf-8') as f:
        return f.read()


def html_start_tag(text):
    """The <html ...> start tag of a source page (spans several lines)."""
    start = text.index('<html')
    return text[start:text.index('>', start) + 1]


def ids_in(text):
    return set(re.findall(r'\sid="([^"]+)"', text))


def _ignore(directory, names):
    skip = {'.git', '__pycache__', 'tests', 'node_modules'}
    return [n for n in names if n in skip]


@contextlib.contextmanager
def repo_copy():
    """A temporary copy of the working tree (without .git and tests/)."""
    with tempfile.TemporaryDirectory(prefix='rdd-test-') as tmp:
        copy = os.path.join(tmp, 'repo')
        shutil.copytree(REPO, copy, ignore=_ignore)
        yield copy


def run_tool(root, script, *args):
    """Run tools/<script> of the copy at root; never the real repository."""
    assert os.path.normpath(root) != REPO, 'tools that write files must run on a copy'
    env = dict(os.environ)
    for key in list(env):
        if key.startswith(('LINKEDIN_', 'GITHUB_')):
            del env[key]
    return subprocess.run([sys.executable, os.path.join(root, 'tools', script)] + list(args),
                          cwd=root, capture_output=True, text=True, env=env, timeout=300)


def ignore_resource_warnings():
    """The tools read files with open(...).read() and leave closing them to
    the garbage collector; that is harmless for a script but makes the test
    output noisy, so tests that call into the tools silence it."""
    warnings.simplefilter('ignore', ResourceWarning)
