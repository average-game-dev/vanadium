import asyncio
import json
import socket
import threading
import sys
import websockets


class DevServer:
    def __init__(self, ws_port=9999, udp_port=9998, context=None, use_global=False):
        self.ws_port = ws_port
        self.udp_port = udp_port

        self.clients = set()

        self._stdout_backup = None
        self.use_global = use_global

        # 🔥 THIS IS YOUR CUSTOM CONTEXT
        # if None → empty REPL environment
        # if dict → injected environment (Qt, backend, etc.)
        self.context = context if context is not None else {}

    # =========================
    # PUBLIC API
    # =========================

    def run(self):
        threading.Thread(target=self._udp_discovery, daemon=True).start()
        print(f"[DevServer] WS on {self.ws_port}")

        asyncio.run(self._runner())

    def start_background(self):
        threading.Thread(target=self.run, daemon=True).start()

    def attach_stdout(self):
        if self._stdout_backup:
            return

        self._stdout_backup = sys.stdout
        sys.stdout = self._StdoutPipe(self)

    def detach_stdout(self):
        if self._stdout_backup:
            sys.stdout = self._stdout_backup
            self._stdout_backup = None

    # =========================
    # CONTEXT CONTROL
    # =========================

    def set_context(self, context: dict):
        """Replace execution context at runtime"""
        self.context = context

    def set_global_mode(self, enabled: bool):
        """Toggle between globals() or injected context"""
        self.use_global = enabled

    # =========================
    # UDP DISCOVERY
    # =========================

    def _udp_discovery(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind(("0.0.0.0", self.udp_port))

        print("[UDP] discovery running")

        while True:
            data, addr = sock.recvfrom(1024)

            if data.decode().strip() == "DISCOVER":
                sock.sendto(f"DEV:{self.ws_port}".encode(), addr)

    # =========================
    # WEBSOCKET SERVER
    # =========================

    async def _runner(self):
        server = await websockets.serve(self._handler, "0.0.0.0", self.ws_port)
        await server.wait_closed()

    async def _handler(self, ws):
        print("[WS] client connected")
        self.clients.add(ws)

        try:
            async for msg in ws:
                data = json.loads(msg)

                if data["type"] == "exec":
                    code = data["code"]

                    # 🔥 CHOOSE CONTEXT HERE
                    ctx = globals() if self.use_global else self.context

                    try:
                        result = eval(code, ctx)
                        await ws.send(json.dumps({
                            "type": "result",
                            "value": str(result)
                        }))
                    except SyntaxError:
                        try:
                            exec(code, ctx)
                            await ws.send(json.dumps({
                                "type": "result",
                                "value": "ok"
                            }))
                        except Exception as e:
                            await ws.send(json.dumps({
                                "type": "error",
                                "value": str(e)
                            }))
                    except Exception as e:
                        await ws.send(json.dumps({
                            "type": "error",
                            "value": str(e)
                        }))

        finally:
            self.clients.discard(ws)

    # =========================
    # BROADCAST
    # =========================

    async def _broadcast(self, msg):
        dead = []

        for ws in self.clients:
            try:
                await ws.send(msg)
            except:
                dead.append(ws)

        for d in dead:
            self.clients.discard(d)

    # =========================
    # STDOUT PIPE
    # =========================

    class _StdoutPipe:
        def __init__(self, server):
            self.server = server
            self.buffer = ""

        def write(self, data):
            # also print to real stdout
            if self.server._stdout_backup:
                self.server._stdout_backup.write(data)
                self.server._stdout_backup.flush()

            self.buffer += data

            while "\n" in self.buffer:
                line, self.buffer = self.buffer.split("\n", 1)

                msg = json.dumps({
                    "type": "stdout",
                    "value": line
                })

                try:
                    loop = asyncio.get_running_loop()
                    loop.create_task(self.server._broadcast(msg))
                except RuntimeError:
                    pass

        def flush(self):
            pass