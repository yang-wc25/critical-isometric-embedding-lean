"""Plan disjoint Lake targets and transmit only completed local modules."""
import filecmp
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tarfile
import time

ENV = os.environ
TMP = Path(ENV["RUNNER_TEMP"])
LIB = Path(".lake/build/lib/lean")
IR = Path(".lake/build/ir")
STATE = TMP / "inventory.json"
LOG = TMP / "lake.log"
STATUS = TMP / "lake.status"
ROOT = "CriticalEmbedding.Feedback.Neon2UnconditionalMain"
CORE = (".olean", ".olean.hash", ".trace")
SUFFIXES = (".olean", ".olean.private", ".olean.server", ".ilean", ".ir", ".trace", ".c", ".bc", ".cpp")


def output(name, value):
    with open(ENV["GITHUB_OUTPUT"], "a") as out:
        print(f"{name}={value}", file=out)


def report(message):
    print(message, flush=True)
    with open(ENV["GITHUB_STEP_SUMMARY"], "a") as out:
        print(message, file=out)


def source():
    tree = subprocess.check_output(["git", "ls-tree", "HEAD", "--", "src", "MainTheorem.lean",
                                    "lean-toolchain", "lakefile.lean", "lake-manifest.json"])
    return hashlib.sha256(tree).hexdigest()


def rel(module):
    return Path(module.replace(".", "/"))


def files(module, folder=Path(".")):
    for root in (LIB, IR):
        base = folder / root / rel(module)
        for file in sorted(base.parent.glob(base.name + ".*")):
            suffix = file.name[len(base.name):].removesuffix(".hash")
            if suffix in SUFFIXES and file.is_file() and not file.is_symlink():
                yield file


def complete(module, folder=Path(".")):
    base = folder / LIB / rel(module)
    return all(base.with_suffix(s).is_file() and base.with_suffix(s).stat().st_size
               for s in CORE)


def graph():
    # This project's local imports use one module per import command.
    pattern = re.compile(r"(?m)^[ \t]*(?:(?:public|private|meta)\s+)*import\s+(?:all\s+)?"
                         r"(CriticalEmbedding(?:\.[\w«»]+)+)")
    edges = {}
    for file in Path("src/CriticalEmbedding").rglob("*.lean"):
        name = ".".join(file.relative_to("src").with_suffix("").parts)
        edges[name] = {x.replace("«", "").replace("»", "")
                       for x in pattern.findall(file.read_text(encoding="utf-8-sig"))}
    if closure(edges, [ROOT]) != set(edges):
        raise ValueError("Source tree and imports disagree")
    return edges


def closure(edges, roots):
    queue = list(roots)
    seen = set()
    while queue:
        node = queue.pop()
        if node not in seen:
            seen.add(node)
            queue.extend(edges[node])
    return seen


def inventory(edges):
    present = {m for m in edges if complete(m)}
    # A module is reusable only if all local imports are present as well.
    while True:
        ok = {m for m in present if edges[m] <= present}
        if ok == present:
            return ok
        present = ok


def save_manifest(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def merge(edges, directory, run):
    prefix = f"proof-{source()}-{run}-"
    for manifest in sorted(directory.glob(prefix + "*.json")):
        data = json.loads(manifest.read_text())
        if data["source"] != source() or str(data["run"]) != run:
            raise ValueError("Wrong source or producing run")
        archive = manifest.with_suffix(".tar.zst")
        with archive.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != data["sha256"]:
                raise ValueError("Checkpoint checksum mismatch")
        allowed = set(data["modules"])
        if not allowed <= set(edges):
            raise ValueError("Unexpected module in checkpoint")
        added = 0
        with tempfile.TemporaryDirectory(dir=TMP) as t:
            tmp = Path(t)
            paths = {str(root / rel(m)) + ext + meta for m in allowed
                     for root in (LIB, IR) for ext in SUFFIXES for meta in ("", ".hash")}
            with subprocess.Popen(["zstd", "-dc", archive], stdout=subprocess.PIPE) as dec:
                with tarfile.open(mode="r|", fileobj=dec.stdout) as tar:
                    for entry in tar:
                        if not entry.isfile() or entry.name not in paths:
                            raise ValueError("Unexpected archive member")
                        paths.remove(entry.name)
                        tar.extract(entry, tmp, filter="data")
                dec.stdout.read()
                if dec.wait():
                    raise ValueError("Invalid compressed archive")
            for m in sorted(allowed):
                if complete(m):
                    continue
                if not complete(m, tmp):
                    raise ValueError(f"Incomplete checkpoint for {m}")
                if any((tmp / f).is_file() and not filecmp.cmp(tmp / f, f, shallow=False)
                       for f in files(m) if f.suffix != ".trace"):
                    print("Leave inconsistent partial output for Lake to rebuild", m)
                    continue
                for dest in files(m, tmp):
                    target = dest.relative_to(tmp)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if not target.exists():
                        shutil.copy2(dest, target)
                added += 1
        print(manifest.stem, "added", added, flush=True)


def restore(edges):
    # Only accept completed upload steps in a manual run of this workflow on main.
    repo = ENV["GITHUB_REPOSITORY"]
    for run in dict.fromkeys(ENV.get("DELTA_RUNS", "").split()):
        if not re.fullmatch(r"[0-9]+", run):
            raise ValueError("Expected numeric run IDs")
        route = f"repos/{repo}/actions/runs/{run}"
        data = json.loads(subprocess.check_output(["gh", "api", route]))
        if (data["head_repository"]["full_name"] != repo or data["head_branch"] != "main" or
                data["event"] != "workflow_dispatch" or data["path"] != ".github/workflows/lean-parallel.yml"):
            raise ValueError("Expected a trusted parallel build of this repository")
        key = f"proof-{source()}-{run}-"
        dest = TMP / ("import-" + run)
        dest.mkdir(exist_ok=True)
        subprocess.run(["gh", "run", "download", run, "-R", repo, "-p", key+"*", "-D", dest], check=True)
        folders = [d for d in dest.iterdir() if d.is_dir() and d.name.startswith(key)]
        if any(dest.glob(key+"*.json")):
            merge(edges, dest, run)
            continue
        if not folders:
            raise ValueError(f"No matching artifacts in {run}")
        for folder in sorted(folders):
            if not (folder / (folder.name + ".json")).is_file():
                raise ValueError("Manifest missing from checkpoint")
            merge(edges, folder, run)


def plan(edges, ready):
    by_leaf = {}
    for m in edges:
        leaf = m.rsplit(".", 1)[-1]
        by_leaf[leaf] = m if leaf not in by_leaf else None
    claimed = set()
    jobs = []
    raw = ENV.get("GROUPS_TEXT", "").strip()
    if not raw:
        jobs.append({"lane": "theorem", "targets": ""})
    for line in raw.replace(";", "\n").splitlines():
        lane, names = line.split(":", 1)
        lane = lane.strip()
        if not re.fullmatch("[a-z][a-z0-9-]{0,24}", lane) or lane == "theorem":
            raise ValueError("Invalid group name")
        targets = [m if m in edges else by_leaf[m] for m in names.split()]
        if not all(targets):
            raise ValueError("Ambiguous leaf name. Supply the full module name.")
        if not targets or any(j["lane"] == lane for j in jobs):
            raise ValueError("Expected distinct named groups")
        todo = closure(edges, targets) - ready
        if claimed & todo:
            raise ValueError(f"Shared unfinished imports: {sorted(claimed & todo)}")
        claimed |= todo
        report(f"- {lane} needs {len(todo)} modules")
        if todo:
            jobs.append({"lane": lane, "targets": " ".join(m for m in targets if m not in ready)})
    output("matrix", json.dumps({"include": jobs}, separators=(",", ":")))
    output("count", len(jobs))


def prepare(mode):
    edges = graph()
    initial = inventory(edges)
    restore(edges)
    ready = inventory(edges)
    report(f"Restored {len(initial)} modules plus {len(ready-initial)} from prior builds. "
           f"{len(set(edges)-ready)} of {len(edges)} local imports remain.")
    save_manifest(STATE, {"source": source(), "ready": sorted(ready), "missing": sorted(set(edges)-ready)})
    if mode == "plan":
        plan(edges, ready)
        return
    targets = ENV["TARGETS"].split()
    if not targets and ENV["LANE"] != "theorem":
        raise ValueError("Missing module targets")
    args = ["+" + m for m in targets if m in edges and m not in ready]
    if set(targets) - set(edges):
        raise ValueError("Unknown local module")
    print("Pending targets", args, flush=True)
    if targets and not args:
        STATUS.write_text("0")
        LOG.write_text("Every requested target is present.\n")
        return
    ENV.pop("GH_TOKEN", None)
    with (TMP/"driver.log").open("w") as log:
        child = subprocess.Popen([sys.executable, __file__, "run", *args],
                                 stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                 start_new_session=True)
    (TMP/"driver.pid").write_text(str(child.pid))


def build():
    with LOG.open("w") as out:
        rc = subprocess.call(["timeout", "--kill-after=45s", "295m",
                              "lake", "build", "--fail-fast", *sys.argv[2:]],
                             stdout=out, stderr=subprocess.STDOUT)
    (TMP/"status.tmp").write_text(str(rc))
    (TMP/"status.tmp").replace(STATUS)


def check_errors():
    body = LOG.read_text(errors="replace")
    errors = [line for line in body.splitlines()
              if "declaration uses `sorry`" in line or re.search(r"^error:|: error:", line)]
    if errors:
        raise RuntimeError("\n".join(errors[:20]))
    if STATUS.exists() and int(STATUS.read_text()) not in (0, 124):
        raise RuntimeError(body[-3800:])


def checkpoint():
    # The same Lake process continues through uploads, even for a slow single proof.
    until = time.monotonic() + 30 * 60
    while not STATUS.exists() and time.monotonic() < until:
        os.kill(int((TMP/"driver.pid").read_text()), 0)
        procs = subprocess.run(["ps", "-C", "lean", "-o", "etime=,rss=,args="],
                               capture_output=True, text=True).stdout
        for line in procs.splitlines():
            names = [t for t in line.split() if t.endswith(".lean")]
            if names:
                print(*line.split()[:2], Path(names[-1]).name, flush=True)
        time.sleep(15)
    check_errors()
    state = json.loads(STATE.read_text())
    edges = graph()
    ready = inventory(edges)
    new = ready - set(state["ready"])
    run = ENV["GITHUB_RUN_ID"]
    tag = "-".join(("proof", source(), run, ENV["GITHUB_RUN_ATTEMPT"], ENV["LANE"], ENV["SLICE"]))
    report(f"Checkpoint {ENV['SLICE']} adds {len(new)} modules. Total {len(ready)}.")
    if new:
        folder = TMP/"export"
        folder.mkdir(exist_ok=True)
        archive = folder / (tag + ".tar.zst")
        names = [str(f) for m in sorted(new) for f in files(m)]
        subprocess.run(["tar", "--zstd", "-cf", archive, "--null", "-T", "-"],
                       input=("\0".join(names) + "\0").encode(), check=True)
        with archive.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        save_manifest(folder / (tag+".json"), {"source": source(), "run": run,
                      "modules": sorted(new), "sha256": digest})
        output("artifact", tag)
        state["ready"] = sorted(ready)
        save_manifest(STATE, state)
    output("finished", str(STATUS.exists()).lower())


def finish():
    if not STATUS.exists():
        raise RuntimeError("Build did not complete in the available runner time")
    check_errors()
    if int(STATUS.read_text()) != 0:
        raise RuntimeError("Build time exhausted. Earlier checkpoints are available for reuse.")
    edges = graph()
    missing = closure(edges, ENV["TARGETS"].split() or [ROOT]) - inventory(edges)
    if missing:
        raise RuntimeError(f"Unverified module outputs after build: {sorted(missing)}")
    print(LOG.read_text(errors="replace")[-1050:])


if __name__ == "__main__":
    action = sys.argv[1]
    if action in ("plan", "start"):
        prepare(action)
    else:
        {"run": build, "checkpoint": checkpoint, "finish": finish}[action]()
