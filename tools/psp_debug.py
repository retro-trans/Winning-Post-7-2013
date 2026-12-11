"""Interact with the project PPSSPP WebSocket debugger on localhost."""

import argparse
import base64
from contextlib import contextmanager
from datetime import datetime
from itertools import count
import json
import os
from pathlib import Path
import time

from websockets.sync.client import connect

from game_image import ROOT


PORT = 49317
VRAM = 0x04000000
RAM = 0x08000000
CHUNK = 0x40000
BUTTONS = ("cross", "circle", "square", "triangle", "start", "select",
           "up", "down", "left", "right", "l", "r")
INPUT_POST_READ = 0x08C064BC
GLYPH_ADVANCE = 0x08C28478
FRAMEBUFFER_SIZE = (480, 272)


def number(value):
    return int(value, 0)


class Debugger:
    def __init__(self, socket):
        self.socket = socket
        self.tickets = count(1)
        self.breakpoints = set()

    def request(self, event, *, wait_for_broadcast=False, timeout=8, **parameters):
        ticket = str(next(self.tickets))
        self.socket.send(json.dumps(dict(event=event, ticket=ticket, **parameters)))
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            response = json.loads(self.socket.recv(timeout=max(0, deadline - time.monotonic())))
            if response.get("ticket") == ticket:
                if response["event"] == "error":
                    raise RuntimeError(f"{event}: {response['message']}")
                return response
            if wait_for_broadcast and response["event"] == event:
                return response
        raise TimeoutError(event)

    def halt(self):
        if not self.request("cpu.status")["stepping"]:
            return self.request("cpu.stepping", wait_for_broadcast=True)
        return self.request("cpu.status")

    def resume(self):
        if self.request("cpu.status")["stepping"]:
            self.request("cpu.resume", wait_for_broadcast=True)

    def wait_for_break(self, timeout):
        state = self.request("cpu.status")
        if state["stepping"]:
            return state
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            event = json.loads(self.socket.recv(timeout=max(0, deadline - time.monotonic())))
            if event["event"] == "cpu.stepping":
                return event
        raise TimeoutError("Waiting for breakpoint")

    def read(self, address, size):
        pieces = []
        for offset in range(0, size, CHUNK):
            length = min(CHUNK, size - offset)
            response = self.request("memory.read", address=address + offset, size=length)
            piece = base64.b64decode(response["base64"], validate=True)
            if len(piece) != length:
                raise ValueError("Debugger returned a short read")
            pieces.append(piece)
        return b"".join(pieces)

    def write(self, address, data):
        if not self.request("cpu.status")["stepping"]:
            raise RuntimeError("Pause the game before writing memory")
        for offset in range(0, len(data), CHUNK):
            encoded = base64.b64encode(data[offset:offset + CHUNK]).decode("ascii")
            self.request("memory.write", address=address + offset, base64=encoded)

    def registers(self, thread=None):
        response = self.request("cpu.getAllRegs", **({"thread": thread} if thread is not None else {}))
        gpr = response["categories"][0]
        return dict(zip(gpr["registerNames"], gpr["uintValues"]))

    def set_register(self, name, value):
        self.request("cpu.setReg", name=name, value=value)

    def add_breakpoint(self, address):
        entries = self.request("cpu.breakpoint.list")["breakpoints"]
        if any(entry["address"] == address for entry in entries):
            raise ValueError(f"Breakpoint already present at {address:#x}")
        self.request("cpu.breakpoint.add", address=address)
        self.breakpoints.add(address)

    def reset(self):
        if not self.request("game.status")["game"]:
            return
        try:
            for address in sorted(self.breakpoints):
                self.request("cpu.breakpoint.remove", address=address)
        finally:
            self.resume()

    def screenshot(self, path):
        self.halt()
        shot = self.request("gpu.buffer.screenshot")
        data = base64.b64decode(shot["uri"].split(",", 1)[1], validate=True)
        with path.open("xb") as image:
            image.write(data)
        return shot.get("width"), shot.get("height")

    def thread_references(self, start, end):
        """Describe thread contexts that could execute or return into a code edit."""
        if not self.request("cpu.status")["stepping"]:
            raise RuntimeError("Pause the game before inspecting thread stacks")
        for thread in self.request("hle.thread.list")["threads"]:
            regs = self.registers(thread["id"])
            matches = [name for name in ("pc", "ra") if start <= regs[name] < end]
            sp = regs["sp"]
            if 0x08800000 <= sp <= 0x09FFFF00:
                stack = self.read(sp, 256)
                matches.extend(
                    f"sp+{index:#x}" for index in range(0, len(stack), 4)
                    if start <= int.from_bytes(stack[index:index + 4], "little") < end
                )
            if matches:
                yield thread["name"], matches


@contextmanager
def session():
    port = int(os.environ.get("WP7_DEBUG_PORT", PORT))
    with connect(f"ws://127.0.0.1:{port}/debugger", subprotocols=["debugger.ppsspp.org"],
                 open_timeout=4, close_timeout=2, max_size=12 * 1024 * 1024, proxy=None) as socket:
        debugger = Debugger(socket)
        game = debugger.request("game.status").get("game")
        if not game or game["id"] != "NPJH50747" or game["version"] != "1.02":
            raise RuntimeError("Expected the project NPJH50747 v1.02 game session")
        try:
            yield debugger
        finally:
            debugger.reset()


def trace(debugger, addresses, hits, timeout):
    debugger.halt()
    for address in addresses:
        debugger.add_breakpoint(address)
    seen = set()
    for count_hit in range(hits):
        debugger.resume()
        try:
            debugger.wait_for_break(timeout)
        except TimeoutError:
            print(f"Trace timed out after {count_hit} hits", flush=True)
            return
        regs = debugger.registers()
        identity = (regs["pc"], regs["ra"])
        if identity in seen:
            continue
        seen.add(identity)
        result = {name: f"0x{regs[name]:08x}" for name in ("pc", "ra", "a0", "a1", "a2", "a3", "v0")}
        if RAM <= regs["a0"] <= RAM + 0x3FFFFC0:
            result["a0_bytes"] = debugger.read(regs["a0"], 64).hex(" ")
        print(json.dumps(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("status", "threads", "modules", "regs"):
        commands.add_parser(command)
    reset = commands.add_parser("reset")
    reset.add_argument("--breakpoint", type=number, action="append", default=[])
    snapshot = commands.add_parser("snapshot")
    snapshot.add_argument("address", type=number)
    snapshot.add_argument("size", type=number)
    snapshot.add_argument("output", type=Path)
    press = commands.add_parser("press")
    press.add_argument("button", choices=BUTTONS, nargs="+")
    press.add_argument("--frames", type=int, default=4)
    image = commands.add_parser("screenshot")
    image.add_argument("output", type=Path, nargs="?")
    tracer = commands.add_parser("trace")
    tracer.add_argument("address", type=number, nargs="+")
    tracer.add_argument("--hits", type=int, default=10)
    tracer.add_argument("--timeout", type=float, default=4)
    check = commands.add_parser("check-code-range")
    check.add_argument("start", type=number)
    check.add_argument("end", type=number)
    args = parser.parse_args()
    with session() as debugger:
        events = {"status": "cpu.status", "threads": "hle.thread.list", "modules": "hle.module.list"}
        if args.command in events:
            print(json.dumps(debugger.request(events[args.command]), indent=2))
        elif args.command == "reset":
            for address in args.breakpoint:
                debugger.request("cpu.breakpoint.remove", address=address)
            debugger.resume()
        elif args.command == "regs":
            print(json.dumps({name: f"0x{value:08x}" for name, value in debugger.registers().items()}, indent=2))
        elif args.command == "snapshot":
            debugger.halt()
            with args.output.open("xb") as target:
                target.write(debugger.read(args.address, args.size))
        elif args.command == "press":
            if not 1 <= args.frames <= 120:
                parser.error("--frames must be between 1 and 120")
            debugger.resume()
            for button in args.button:
                debugger.request("input.buttons.press", button=button, duration=args.frames)
                time.sleep(0.12)
        elif args.command == "screenshot":
            output = args.output or ROOT / "work/ui/runs" / f"{datetime.now():%Y%m%d-%H%M%S-%f}.png"
            output.parent.mkdir(parents=True, exist_ok=True)
            width, height = debugger.screenshot(output)
            print(f"{output} ({width}x{height})")
        elif args.command == "trace":
            trace(debugger, args.address, args.hits, args.timeout)
        elif args.command == "check-code-range":
            if not 0x08800000 <= args.start < args.end <= 0x0A000000:
                parser.error("Code range must be inside PSP user RAM")
            debugger.halt()
            references = dict(debugger.thread_references(args.start, args.end))
            print(json.dumps(references, indent=2))
            if references:
                raise SystemExit(1)


if __name__ == "__main__":
    main()
