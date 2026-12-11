"""Opt-in live collection using the December Codex CLI settings on macOS."""
import argparse
import concurrent.futures
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from bench import ALLOWED, EFFORTS, ROOT, SETTINGS, cases, grade, require, summary

FEATURES = """code_mode collaboration_modes shell_tool unified_exec unified_exec_tty shell_snapshot
view_image image_generation multi_agent apps plugins remote_plugin browser_use browser_use_external
browser_use_full_cdp_access in_app_browser computer_use code_mode_host skill_search
skill_mcp_dependency_install sleep_tool tool_suggest goals hooks worktrees workspace_dependencies
memories""".split()
SANDBOX = "/usr/bin/sandbox-exec"
SOURCE = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser().resolve()


def prepare(root, cli, effort):
    """Give the whole process a clean home and workspace, including the CLI itself."""
    home, work, tmp = root / "home", root / "work", root / "tmp"
    config = home / ".codex"
    for path in [config, work, tmp]:
        path.mkdir(mode=0o700, parents=True)
    instructions = config / "instructions.md"
    instructions.write_text("Answer the user's question.\n")
    (config / "config.toml").write_text(
        'approval_policy = "never"\nsandbox_mode = "read-only"\n'
        f'model_reasoning_effort = "{effort}"\nproject_doc_max_bytes = 0\n'
        'web_search = "disabled"\n'
        f'model_instructions_file = {json.dumps(str(instructions))}\n'
        '[agents]\nenabled = false\n[features]\n' +
        "".join(f"{name} = false\n" for name in FEATURES) +
        '[memories]\ngenerate_memories = false\nuse_memories = false\n')
    profile = root / "access.sb"
    readable = [root, "/System", "/Library", "/usr", "/bin", "/sbin", "/opt/homebrew",
                "/private/etc", "/dev", "/private/preboot", "/private/var/db/dyld",
                "/private/var/db/timezone"]
    profile.write_text("""(version 1)
(allow default)
(deny file-read*)
(allow file-read-metadata)
(allow file-read-data (literal "/"))
(deny file-write*)
(deny process-info*)
(allow process-info* (target self))
(deny appleevent-send)
(deny network* (remote ip "localhost:*"))
(deny network* (remote unix-socket))
(allow network-outbound (literal "/private/var/run/mDNSResponder"))
(allow network-outbound (literal "/private/var/run/syslog"))
(allow file-write* (subpath "/dev"))
""" + f'(allow file-read* (literal {json.dumps(str(cli))}))\n'
        + f'(allow file-write* (subpath {json.dumps(str(root))}))\n'
        + "".join(f"(allow file-read* (subpath {json.dumps(str(p))}))\n" for p in readable))
    prefix = [SANDBOX, "-f", str(profile)]
    for path, allowed in [(instructions, True), (ROOT / "answers.jsonl", False),
                          (SOURCE / "models_cache.json", False), (Path(__file__).resolve(), False)]:
        require(path.is_file(), f"Missing sandbox fixture: {path}")
        probe = subprocess.run(prefix + ["/bin/cat", str(path)], capture_output=True)
        require((probe.returncode == 0 and probe.stdout == instructions.read_bytes()) if allowed
                else (probe.returncode != 0 and not probe.stdout), f"Sandbox probe failed: {path}")
    shutil.copyfile(SOURCE / "models_cache.json", config / "models_cache.json")
    shutil.copyfile(SOURCE / "auth.json", config / "auth.json")
    (config / "auth.json").chmod(0o600)
    env = dict(PATH="/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin", HOME=str(home),
               CODEX_HOME=str(config), TMPDIR=str(tmp) + "/", LANG="en_GB.UTF-8", TERM="dumb")
    return prefix, env, work


def audit(output, answer):
    events = [json.loads(line) for line in output.splitlines() if line.strip()]
    require(events and events[-1]["type"] == "turn.completed", "Incomplete turn")
    items, messages = [], []
    for event in events:
        if event["type"] in {"item.started", "item.updated", "item.completed"}:
            item = event["item"]
            require(item["type"] in ALLOWED, f"Unexpected item: {item['type']}")
            items.append(item["type"])
            if item["type"] == "agent_message" and event["type"] == "item.completed":
                messages.append(item["text"])
        else:
            require(event["type"] in {"thread.started", "turn.started", "turn.completed", "error"}
                    and "item" not in event, f"Unexpected event: {event['type']}")
    require(answer.strip() and messages and messages[-1].strip() == answer.strip(), "Missing or mismatched answer")
    return items


def trial(key, prompt, cli):
    model, effort, case, repeat = key
    with tempfile.TemporaryDirectory(prefix="flight-") as directory:
        root = Path(directory).resolve()
        prefix, env, work = prepare(root, cli, effort)
        answer_file = root / "answer.txt"
        cmd = prefix + [str(cli), "exec", "--strict-config", "--ephemeral", "--json",
                        "--skip-git-repo-check", "-C", str(work), "-m", model,
                        "-c", f'model_reasoning_effort="{effort}"', "--output-last-message", str(answer_file), "-"]
        started = time.monotonic()
        result = subprocess.run(cmd, input=prompt, env=env, cwd=work, capture_output=True,
                                text=True, timeout=600, check=True)
        seconds = round(time.monotonic() - started, 3)
        answer = answer_file.read_text(encoding="utf-8")
        return dict(model=model, effort=effort, case=case, repeat=repeat, prompt=prompt,
                    items=audit(result.stdout, answer), seconds=seconds, answer=answer)


def external(key, prompt, program):
    """A portable adapter receives only the prompt on stdin and returns plain text."""
    model, effort, case, repeat = key
    started = time.monotonic()
    result = subprocess.run([str(program), model, effort], input=prompt, text=True,
                            stdout=subprocess.PIPE, timeout=600, check=True)
    require(result.stdout.strip(), f"Empty answer: {key}")
    return dict(model=model, effort=effort, case=case, repeat=repeat, prompt=prompt,
                seconds=round(time.monotonic() - started, 3), answer=result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="model ID or 'all' for the 1,944-call matrix")
    parser.add_argument("effort", nargs="?", choices=EFFORTS)
    parser.add_argument("--cli", default="codex", help="path to the Codex executable")
    parser.add_argument("--cli63", help="alternate executable for GPT-6.3")
    parser.add_argument("--adapter", help="use a trusted executable instead of the sandboxed Codex CLI")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", args.model) or (args.model == "all") == bool(args.effort):
        parser.error("supply MODEL EFFORT, or all without an effort")
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if args.adapter:
        if args.model == "all":
            parser.error("specify one MODEL EFFORT for an external adapter")
        print("External adapter. No sandbox or tool audit.")
    elif not Path(SANDBOX).is_file():
        parser.error("Codex collection requires macOS sandbox-exec. Use --adapter on other platforms.")
    settings = SETTINGS if args.model == "all" else [(args.model, args.effort)]
    questions = cases()
    todo = [(m, e, case, rep) for m, e in settings for case in questions for rep in (1, 2)]
    random.Random(202612111).shuffle(todo)
    folder = ROOT / "runs"
    folder.mkdir(exist_ok=True)
    paths, binaries = {}, {}
    for m, e in settings:
        cli = args.cli63 if m.startswith("gpt-6.3") and args.cli63 else args.cli
        binary = shutil.which(args.adapter or cli)
        if not binary:
            parser.error(f"Executable not found: {args.adapter or cli}")
        binaries[m] = Path(binary).resolve()
        suffix = "-external" if args.adapter else ""
        path = paths[m, e] = folder / f"{m}-{e}{suffix}.jsonl"
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                require((r["model"], r["effort"]) == (m, e) and r["prompt"] == questions[r["case"]][0]
                        and r["answer"].strip() and (args.adapter or
                        ("agent_message" in r["items"] and set(r["items"]) <= ALLOWED)),
                        f"Invalid prior result in {path}")
                todo.remove((m, e, r["case"], r["repeat"]))

    pool = concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs)
    try:
        collect = external if args.adapter else trial
        futures = [pool.submit(collect, k, questions[k[2]][0], binaries[k[0]]) for k in todo]
        for n, future in enumerate(concurrent.futures.as_completed(futures), 1):
            r = future.result()
            path = paths[r["model"], r["effort"]]
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(r) + "\n")
            print(f"{n}/{len(todo)}  {path.name}  {r['case']}  {r['repeat']}", flush=True)
    finally:
        pool.shutdown(cancel_futures=True)
    summary([row for path in paths.values() for row in grade(path, questions)[0]])


if __name__ == "__main__":
    main()
