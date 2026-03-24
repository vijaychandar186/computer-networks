#!/usr/bin/env python3
"""
Automated test suite for all Computer Networks lab implementations.

Tests Python labs by spawning server and client processes, feeding
programmatic stdin, and asserting expected output.

Run: python3 tests/run_tests.py
     python3 tests/run_tests.py --lab 03   # run a specific lab
"""

import subprocess
import socket
import time
import threading
import os
import sys
import argparse
import shutil
import datetime

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY_LABS = os.path.join(ROOT, "exercises", "python")

PASS = "\033[92mPASS\033[0m"
FAIL = "\033[91mFAIL\033[0m"

results = []


# ── Helpers ───────────────────────────────────────────────────────────────────

def wait_for_port(host, port, timeout=5.0):
    """Block until TCP port is open or timeout expires.
    Uses /proc/net/tcp to detect LISTEN state without consuming the connection,
    which is critical for single-client servers (labs 03, 06, 07, 08).
    Falls back to a connection attempt for multi-client servers (labs 05).
    """
    port_hex = format(port, '04X')
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            # Check /proc/net/tcp for LISTEN state (state=0A) without connecting
            with open('/proc/net/tcp', 'r') as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 4 and parts[3] == '0A':
                        if parts[1].endswith(':' + port_hex):
                            return True
        except OSError:
            # Fallback to connection check on non-Linux
            try:
                s = socket.create_connection((host, port), timeout=0.2)
                s.close()
                return True
            except OSError:
                pass
        time.sleep(0.05)
    return False


def communicate_pair(server, server_input, client, client_input, timeout=8):
    """
    Run server.communicate() and client.communicate() concurrently in threads.
    Both processes are already running (Popen'd). We just pipe stdin and
    collect stdout/stderr simultaneously so they can exchange data over the
    network without deadlocking.
    Returns (server_out, client_out).
    """
    # Write stdin data to both processes synchronously first (small data fits in
    # the pipe buffer, so these writes return immediately without blocking).
    # Then close stdinf so each process sees EOF after reading its lines.
    # Finally, collect stdout concurrently via threads.
    for proc, data in ((server, server_input), (client, client_input)):
        if data and proc.stdin:
            try:
                proc.stdin.write(data)
                proc.stdin.flush()
                proc.stdin.close()
            except BrokenPipeError:
                pass
            proc.stdin = None   # prevent communicate() from flushing closed pipe

    results = {}

    def run(key, proc):
        try:
            out, err = proc.communicate(timeout=timeout)
            results[key] = (out, err)
        except subprocess.TimeoutExpired:
            proc.kill()
            try:
                results[key] = proc.communicate()
            except Exception:
                results[key] = (b"", b"")

    t1 = threading.Thread(target=run, args=("server", server))
    t2 = threading.Thread(target=run, args=("client", client))
    t1.start()
    t2.start()
    t1.join(timeout + 3)
    t2.join(timeout + 3)
    return results.get("server", (b"", b""))[0], results.get("client", (b"", b""))[0]


def kill_proc(proc):
    """Kill a subprocess and drain its pipes."""
    try:
        proc.kill()
        proc.communicate()
    except Exception:
        pass


def record(lab, name, passed, detail=""):
    tag = PASS if passed else FAIL
    line = f"  [{tag}] Lab {lab}: {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    results.append((lab, name, passed, detail))


# ── Lab 03: Simple TCP ────────────────────────────────────────────────────────

def test_lab03():
    lab = "03"
    server_path = os.path.join(PY_LABS, "lab03_tcp_client_server", "server.py")
    client_path = os.path.join(PY_LABS, "lab03_tcp_client_server", "client.py")

    server = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if not wait_for_port("127.0.0.1", 5000):
        record(lab, "TCP server starts", False, "port 5000 not open")
        kill_proc(server); return
    record(lab, "TCP server starts", True)

    client = subprocess.Popen(
        [sys.executable, client_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(0.7)   # let client process start and connect before feeding stdin

    # Run both communicate() calls concurrently
    server_out, client_out = communicate_pair(
        server, b"Hi from server\n",
        client, b"hello\nquit\n"
    )

    got_reply = b"Hi from server" in client_out or b"Goodbye" in client_out
    record(lab, "TCP client receives server reply", got_reply,
           client_out.decode(errors="replace").replace('\n', ' ').strip()[:80])
    record(lab, "TCP server receives client message",
           b"hello" in server_out,
           server_out.decode(errors="replace").replace('\n', ' ').strip()[:80])


# ── Lab 04: UDP Echo ─────────────────────────────────────────────────────────

def test_lab04():
    lab = "04"
    server_path = os.path.join(PY_LABS, "lab04_udp_echo", "server.py")

    server = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(0.5)

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(3)
    try:
        test_msg = b"hello echo"
        s.sendto(test_msg, ("127.0.0.1", 5001))
        data, _ = s.recvfrom(1024)
        record(lab, "UDP echo: message echoed back", data == test_msg,
               f"sent={test_msg!r} got={data!r}")

        s.sendto(b"quit", ("127.0.0.1", 5001))
        data, _ = s.recvfrom(1024)
        record(lab, "UDP echo: quit accepted", data == b"quit")
    except socket.timeout:
        record(lab, "UDP echo", False, "timeout")
    finally:
        s.close()
        kill_proc(server)


# ── Lab 05: Concurrent TCP Day-Time ──────────────────────────────────────────

def test_lab05():
    lab = "05"
    server_path = os.path.join(PY_LABS, "lab05_concurrent_tcp_daytime", "server.py")

    server = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if not wait_for_port("127.0.0.1", 5002):
        record(lab, "Daytime server starts", False); kill_proc(server); return
    record(lab, "Daytime server starts", True)

    def query(req):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3)
        s.connect(("127.0.0.1", 5002))
        s.sendall(req.encode())
        data = s.recv(256).decode()
        s.close()
        return data

    try:
        date_resp = query("date")
        today = str(datetime.date.today())
        record(lab, "date request returns today", today in date_resp, f"got: {date_resp!r}")

        time_resp = query("time")
        record(lab, "time request returns HH:MM:SS", ":" in time_resp, f"got: {time_resp!r}")

        # Two simultaneous clients
        responses = {}
        def client_thread(name, req):
            responses[name] = query(req)

        t1 = threading.Thread(target=client_thread, args=("c1", "datetime"))
        t2 = threading.Thread(target=client_thread, args=("c2", "datetime"))
        t1.start(); t2.start()
        t1.join(timeout=4); t2.join(timeout=4)
        record(lab, "concurrent clients both served",
               "c1" in responses and "c2" in responses)
    except Exception as e:
        record(lab, "daytime queries", False, str(e))
    finally:
        kill_proc(server)


# ── Lab 06: Half Duplex Chat ─────────────────────────────────────────────────

def test_lab06():
    lab = "06"
    server_path = os.path.join(PY_LABS, "lab06_half_duplex_chat_tcp", "server.py")
    client_path = os.path.join(PY_LABS, "lab06_half_duplex_chat_tcp", "client.py")

    server = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if not wait_for_port("127.0.0.1", 5003):
        record(lab, "Half duplex server starts", False); kill_proc(server); return
    record(lab, "Half duplex server starts", True)

    client = subprocess.Popen(
        [sys.executable, client_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(0.7)   # let client connect before feeding stdin

    # server sends "Hello client", then waits for client reply, then sends "quit"
    # client receives "Hello client", replies "hi server", receives "quit"
    server_out, client_out = communicate_pair(
        server, b"Hello client\nquit\n",
        client, b"hi server\n",
        timeout=8
    )

    record(lab, "half-duplex: client received server message",
           b"Hello client" in client_out,
           client_out.decode(errors="replace").replace('\n', ' ').strip()[:80])
    record(lab, "half-duplex: server received client reply",
           b"hi server" in server_out,
           server_out.decode(errors="replace").replace('\n', ' ').strip()[:80])


# ── Lab 07: Full Duplex Chat ─────────────────────────────────────────────────

def test_lab07():
    lab = "07"
    server_path = os.path.join(PY_LABS, "lab07_full_duplex_chat_tcp", "server.py")
    client_path = os.path.join(PY_LABS, "lab07_full_duplex_chat_tcp", "client.py")

    server = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if not wait_for_port("127.0.0.1", 5004):
        record(lab, "Full duplex server starts", False); kill_proc(server); return
    record(lab, "Full duplex server starts", True)

    client = subprocess.Popen(
        [sys.executable, client_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(0.7)   # let client connect before feeding stdin

    # Both sides send simultaneously — full duplex means both can send without waiting
    server_out, client_out = communicate_pair(
        server, b"msg_from_server\nquit\n",
        client, b"msg_from_client\nquit\n",
        timeout=10
    )

    record(lab, "full-duplex: server message reaches client",
           b"msg_from_server" in client_out,
           client_out.decode(errors="replace").replace('\n', ' ').strip()[:80])
    record(lab, "full-duplex: client message reaches server",
           b"msg_from_client" in server_out,
           server_out.decode(errors="replace").replace('\n', ' ').strip()[:80])


# ── Lab 08: File Transfer ────────────────────────────────────────────────────

def test_lab08():
    lab = "08"
    lab_dir     = os.path.join(PY_LABS, "lab08_file_transfer")
    server_path = os.path.join(lab_dir, "server.py")
    client_path = os.path.join(lab_dir, "client.py")
    client_files = os.path.join(lab_dir, "client_files")

    if os.path.exists(client_files):
        shutil.rmtree(client_files)

    server = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=lab_dir)
    if not wait_for_port("127.0.0.1", 5005):
        record(lab, "FTP server starts", False); kill_proc(server); return
    record(lab, "FTP server starts", True)

    client = subprocess.Popen(
        [sys.executable, client_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=lab_dir)
    time.sleep(0.7)   # let client connect before feeding stdin
    try:
        # Server has no stdin interaction; only client needs input
        client_out, client_err = client.communicate(
            input=b"list\ndownload sample.txt\nquit\n", timeout=10)
        try:
            server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            kill_proc(server)

        if client_err:
            print(f"    [stderr] {client_err.decode(errors='replace')[:120]}")

        record(lab, "FTP LIST command works",
               b"sample.txt" in client_out,
               client_out.decode(errors="replace").replace('\n', ' ').strip()[:80])

        downloaded = os.path.join(client_files, "sample.txt")
        record(lab, "FTP DOWNLOAD: file saved locally", os.path.isfile(downloaded))

        if os.path.isfile(downloaded):
            with open(downloaded) as f:
                content = f.read()
            record(lab, "FTP DOWNLOAD: file content correct",
                   "Lab 08" in content or "sample" in content.lower())
    except subprocess.TimeoutExpired:
        record(lab, "FTP operations", False, "timeout")
        kill_proc(server); kill_proc(client)


# ── Lab 09: Remote Command UDP ───────────────────────────────────────────────

def test_lab09():
    lab = "09"
    server_path = os.path.join(PY_LABS, "lab09_remote_command_udp", "server.py")

    server = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(0.5)

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(5)
    try:
        s.sendto(b"echo hello", ("127.0.0.1", 5006))
        data, _ = s.recvfrom(65535)
        record(lab, "remote cmd: echo hello output", b"hello" in data,
               f"got: {data[:60]!r}")

        cmd = b"ls" if os.name != "nt" else b"dir"
        s.sendto(cmd, ("127.0.0.1", 5006))
        data, _ = s.recvfrom(65535)
        record(lab, "remote cmd: directory listing received", len(data) > 0)

        s.sendto(b"quit", ("127.0.0.1", 5006))
        data, _ = s.recvfrom(65535)
        record(lab, "remote cmd: quit acknowledged", len(data) > 0)
    except socket.timeout:
        record(lab, "remote cmd UDP", False, "timeout")
    finally:
        s.close()
        kill_proc(server)


# ── Lab 10: ARP Simulation ───────────────────────────────────────────────────

def test_lab10():
    lab = "10"
    arp_path = os.path.join(PY_LABS, "lab10_arp_udp", "arp_simulation.py")

    server = subprocess.Popen(
        [sys.executable, arp_path, "server"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(0.5)

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(3)
    try:
        s.sendto(b"ARP_REQUEST|192.168.1.1", ("127.0.0.1", 5007))
        data, _ = s.recvfrom(1024)
        resp = data.decode()
        record(lab, "ARP query: known IP resolves",
               "ARP_REPLY" in resp and "AA:BB:CC:DD:EE:01" in resp, resp[:60])

        s.sendto(b"ARP_REQUEST|1.2.3.4", ("127.0.0.1", 5007))
        data, _ = s.recvfrom(1024)
        record(lab, "ARP query: unknown IP returns NOT_FOUND",
               "ARP_NOT_FOUND" in data.decode(), data.decode()[:60])

        s.sendto(b"ARP_ADD|10.10.10.10|FF:FF:FF:FF:FF:FF", ("127.0.0.1", 5007))
        data, _ = s.recvfrom(1024)
        record(lab, "ARP add: new entry accepted", b"ARP_ADDED" in data)

        s.sendto(b"ARP_REQUEST|10.10.10.10", ("127.0.0.1", 5007))
        data, _ = s.recvfrom(1024)
        record(lab, "ARP query: newly added entry resolves",
               b"FF:FF:FF:FF:FF:FF" in data, data.decode()[:60])

        s.sendto(b"ARP_LIST", ("127.0.0.1", 5007))
        data, _ = s.recvfrom(4096)
        record(lab, "ARP list: returns table", b"ARP_TABLE" in data)

        s.sendto(b"ARP_QUIT", ("127.0.0.1", 5007))
        data, _ = s.recvfrom(1024)
        record(lab, "ARP quit: server acknowledges", len(data) > 0)
    except socket.timeout:
        record(lab, "ARP simulation", False, "timeout")
    finally:
        s.close()
        kill_proc(server)


# ── Summary ───────────────────────────────────────────────────────────────────

def print_summary():
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    passed = sum(1 for _, _, ok, _ in results if ok)
    failed = sum(1 for _, _, ok, _ in results if not ok)
    total  = len(results)
    print(f"  Total : {total}")
    print(f"  Passed: {passed}  ({PASS})")
    print(f"  Failed: {failed}  ({FAIL})")
    if failed:
        print("\nFailed tests:")
        for lab, name, ok, detail in results:
            if not ok:
                print(f"  Lab {lab}: {name}  — {detail}")
    print("=" * 60)
    return failed == 0


# ── Entry Point ───────────────────────────────────────────────────────────────

LAB_TESTS = {
    "03": test_lab03,
    "04": test_lab04,
    "05": test_lab05,
    "06": test_lab06,
    "07": test_lab07,
    "08": test_lab08,
    "09": test_lab09,
    "10": test_lab10,
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CN Lab Test Runner")
    parser.add_argument("--lab", help="Run only a specific lab (e.g. 03)", default=None)
    args = parser.parse_args()

    print("Computer Networks Lab — Test Suite")
    print("=" * 60)

    labs_to_run = [args.lab] if args.lab else sorted(LAB_TESTS.keys())

    for lab_id in labs_to_run:
        if lab_id not in LAB_TESTS:
            print(f"  [SKIP] Lab {lab_id}: no automated test")
            continue
        print(f"\nLab {lab_id}:")
        try:
            LAB_TESTS[lab_id]()
        except Exception as e:
            record(lab_id, "test runner", False, str(e))
        # Brief pause between labs so OS can release sockets
        time.sleep(0.3)

    ok = print_summary()
    sys.exit(0 if ok else 1)
