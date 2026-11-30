#!/usr/bin/env python3
"""Run one Codex turn through `codex app-server` so it can be steered while it works.

  codex-run.py --cwd REPO --task task.md --dir RUN_DIR [--model M] [--resume THREAD_ID]

RUN_DIR receives: pid, thread (thread id), log.txt (compact progress), out.md (final message),
status (running/completed/failed/interrupted; failed also when the server exits early). To steer, drop a text file into RUN_DIR/inbox/;
it is sent with turn/steer and moved to inbox/sent/. A file named STOP interrupts the turn.
"""
import argparse, json, os, pathlib, subprocess, sys, threading, time

ap = argparse.ArgumentParser()
ap.add_argument("--cwd", required=True)
ap.add_argument("--task", required=True)
ap.add_argument("--dir", required=True)
ap.add_argument("--sandbox", help="read-only | workspace-write | danger-full-access; default from config.toml")
ap.add_argument("--model")
ap.add_argument("--resume")
args = ap.parse_args()

run = pathlib.Path(args.dir); inbox = run / "inbox"; sent = inbox / "sent"
sent.mkdir(parents=True, exist_ok=True)
log = open(run / "log.txt", "a", buffering=1)
def note(s): log.write(time.strftime("%H:%M:%S ") + s + "\n")
def status(s): (run / "status").write_text(s + "\n")
(run / "pid").write_text(f"{os.getpid()}\n")

srv = None
lock = threading.Lock(); pending = {}; next_id = [0]
state = {"turn": None, "done": threading.Event(), "last": ""}

def send(obj):
    with lock:
        srv.stdin.write(json.dumps(obj) + "\n"); srv.stdin.flush()

def call(method, params):
    with lock:
        next_id[0] += 1; i = next_id[0]
    ev = threading.Event(); reply = pending[i] = [ev, None]
    try:
        send({"jsonrpc": "2.0", "id": i, "method": method, "params": params})
        while not ev.wait(1):
            if srv.poll() is not None or not reader_thread.is_alive():
                break
    finally:
        del pending[i]
    msg = reply[1]
    if msg is None:
        raise RuntimeError(f"{method}: app-server exited")
    if "error" in msg:
        raise RuntimeError(f"{method}: {msg['error']}")
    return msg["result"]

def describe(item):
    t = item.get("type")
    if t == "commandExecution":
        return f"$ {item.get('command')} -> exit {item.get('exitCode')}"
    if t == "fileChange":
        return "edit " + ", ".join(c.get("path", "?") for c in item.get("changes", []))
    if t == "agentMessage":
        state["last"] = item.get("text", "")
        return "say " + state["last"][:300].replace("\n", " ")
    if t == "collabAgentToolCall":
        return "subagent " + json.dumps(item)[:200]
    if t == "userMessage":
        return "user " + " ".join(c.get("text", "") for c in item.get("content", []))[:200].replace("\n", " ")
    return None

def reader():
    try:
        for line in srv.stdout:
            msg = json.loads(line)
            if "id" in msg and "method" not in msg:
                reply = pending.get(msg["id"])
                if reply is not None:
                    reply[1] = msg; reply[0].set()
                continue
            if "id" in msg and "method" in msg:  # server request: approvals are off, so refuse
                send({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32601, "message": "unsupported"}})
                continue
            m, p = msg.get("method"), msg.get("params", {})
            if m == "turn/started":
                state["turn"] = p["turn"]["id"]
            elif m == "item/completed":
                d = describe(p.get("item", {}))
                if d: note(d)
            elif m == "turn/completed":
                st = p["turn"]["status"]; note(f"turn {st}")
                state["final"] = st; state["done"].set()
            elif m == "error":
                note("error " + json.dumps(p)[:300])
                if not p.get("willRetry"):
                    break
        else:
            note("app-server exited")
    except Exception as e:
        note(f"driver error: {e}")
    finally:
        state["done"].set()
        for ev, _ in list(pending.values()):
            ev.set()
        srv.terminate()

def watcher():
    while not state["done"].is_set():
        for f in sorted(inbox.iterdir()):
            if not f.is_file() or state["turn"] is None:
                continue
            try:
                if f.name == "STOP":
                    call("turn/interrupt", {"threadId": thread, "turnId": state["turn"]}); note("interrupt sent")
                else:
                    text = f.read_text()
                    call("turn/steer", {"threadId": thread, "expectedTurnId": state["turn"],
                                        "input": [{"type": "text", "text": text, "text_elements": []}]})
                    note("steer sent: " + text[:200].replace("\n", " "))
            except (RuntimeError, BrokenPipeError) as e:
                note(f"steer failed: {e}")
            f.rename(sent / f"{int(time.time())}-{f.name}")
        time.sleep(2)

def fail_on_error(exc_type, exc, tb):
    note(f"driver error: {exc}"); status("failed")
    if srv is not None:
        srv.terminate()
    sys.__excepthook__(exc_type, exc, tb)
sys.excepthook = fail_on_error

srv = subprocess.Popen(["codex", "app-server", "--disable", "apps"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                       stderr=open(run / "stderr.txt", "a"), text=True, cwd=args.cwd)
reader_thread = threading.Thread(target=reader, daemon=True)
reader_thread.start()
call("initialize", {"clientInfo": {"name": "codex-run", "title": None, "version": "1"}, "capabilities": None})
send({"jsonrpc": "2.0", "method": "initialized"})
opts = {"cwd": os.path.abspath(args.cwd), "approvalPolicy": "never"}
if args.sandbox: opts["sandbox"] = args.sandbox
if args.model: opts["model"] = args.model
if args.resume:
    thread = call("thread/resume", {"threadId": args.resume, **opts})["thread"]["id"]
else:
    thread = call("thread/start", opts)["thread"]["id"]
(run / "thread").write_text(thread + "\n"); status("running"); note(f"thread {thread}")
threading.Thread(target=watcher, daemon=True).start()
task = pathlib.Path(args.task).read_text()
call("turn/start", {"threadId": thread, "input": [{"type": "text", "text": task, "text_elements": []}]})
while not state["done"].wait(1):
    if srv.poll() is not None:
        break
(run / "out.md").write_text(state["last"] + "\n")
final = state.get("final", "failed")
status(final)
srv.terminate()
sys.exit(1 if final == "failed" else 0)
