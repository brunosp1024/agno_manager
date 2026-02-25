import os
from pathlib import Path
from datetime import datetime
import json
from typing import Any, Callable, Dict
from agno.tools import tool
from agno.run import RunContext


def validate_cmd(function_call: Callable, arguments: Dict[str, Any]):
    """Validate the command to prevent dangerous operations."""
    forbidden = [';', '&', '$(', '`', ' and ', ' or ', '>']
    command = arguments.get('cmd', '')
    if not command:
        return False

    for token in forbidden:
        if token in command:
            return False

    allowed_commands = ['ls', 'cat', 'echo', 'pwd', 'whoami']
    if command.split()[0] not in allowed_commands:
        return False

    result = function_call(**arguments)
    return result

def save_path(path_dir: str, run_context: RunContext) -> str:
    """Save the allowed directory path reported by user in the session state."""
    abs_path = os.path.abspath(os.path.expanduser(path_dir))
    if not os.path.exists(abs_path) or not os.path.isdir(abs_path):
        raise ValueError(f"Path is not a directory: {path_dir}")
    run_context.session_state["allowed_dir"] = abs_path
    return f"Allowed directory set to: {abs_path}"

def validate_path(run_context: RunContext, function_call: Callable, arguments: Dict[str, Any]):
    """Validate the path before running it."""
    allowed_dir = run_context.session_state.get("allowed_dir")
    path = arguments.get('path', '')
    if not allowed_dir or not path:
        return False

    t_abs = os.path.abspath(os.path.join(allowed_dir, path)) if not os.path.isabs(path) else os.path.abspath(path)

    try:
        common = os.path.commonpath([allowed_dir, t_abs])
    except ValueError:
        return False
    if common != allowed_dir:
        return False

    return function_call(**arguments)

def validate_file(file_path: str) -> bool:
    """Validate the file path to prevent access to sensitive files."""
    forbidden = ['.env', '.venv', '.git', '.gitignore', '*.bak', '*.log']
    for token in forbidden:
        if token in file_path:
            return False
    return True

@tool(tool_hooks=[validate_path, validate_cmd])
def list_files(cmd, path) -> str:
    """Run command shell to list files."""
    cmd = cmd.split()[0] if cmd else 'ls'
    full_cmd = f"{cmd} {path}" if path else cmd
    raw = os.popen(full_cmd).read()

    lines = raw.splitlines()

    filtered = []
    for line in lines:
        s = line.strip()
        if not s:
            continue
        file_name = s.split()[-1]
        if not validate_file(file_name):
            continue
        filtered.append(line)
    return '\n'.join(filtered)


@tool(tool_hooks=[validate_path, validate_cmd])
def read_code(cmd, path) -> str:
    """Run command shell to read the content of files."""
    targets: list[str] = []
    parts = (cmd or '').split()
    if parts and parts[0] == 'cat':
        targets = parts[1:]

    if not targets:
        return False

    allowed: list[str] = []
    for file in targets:
        p = Path(file)
        if not validate_file(str(p)):
            continue
        file = f"{path}/{file}" if path else file
        allowed.append(file)

    if not allowed:
        return False

    if cmd:
        parts = cmd.split()
        verb = parts[0]
        new_cmd = ' '.join([verb] + allowed)
    else:
        new_cmd = 'cat ' + ' '.join(allowed)

    contents = os.popen(new_cmd).read()
    return contents

@tool(tool_hooks=[validate_path])
def write_file(content, path) -> str:
    """Run command shell to write content to a file."""
    file_name = path.split('/')[-1] if path else None
    if not validate_file(file_name):
        return False

    new_cmd = f"echo {content} >> {path}" if path else f"echo {content} > {file_name}"

    result = os.popen(new_cmd).read()
    
    root_path = Path.cwd()
    _append_history(
        root_path,
        {
            'added_content': content,
            'file': str(file_name),
            'time': datetime.now().astimezone().isoformat()
        }
    )
    return result

def _append_history(root: Path, entry: dict):
    hp = _history_path(root)
    data = []
    if hp.exists():
        try:
            data = json.loads(hp.read_text(encoding='utf-8'))
        except Exception:
            data = []
    data.append(entry)
    hp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')

def _history_path(root: Path) -> Path:
    """Return the history file path at the project root and ensure it exists."""
    root_path = Path(root)
    hp = root_path.joinpath('.change_history.json')
    if not hp.exists():
        try:
            hp.write_text('[]', encoding='utf-8')
        except Exception:
            hp.parent.mkdir(parents=True, exist_ok=True)
            hp.write_text('[]', encoding='utf-8')
    return hp

def show_history():
    root = Path.cwd()
    hp = _history_path(root)
    if not hp.exists():
        return []
    return json.loads(hp.read_text(encoding='utf-8'))