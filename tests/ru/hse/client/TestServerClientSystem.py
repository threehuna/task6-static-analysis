import os
import time
import socket
import pytest
from subprocess import Popen, PIPE, TimeoutExpired
from shutil import which
from pathlib import Path
from secrets import token_hex

from ru.hse.client.Client import Client


def _wait_server(process, log):
    deadline = time.monotonic() + 12
    while time.monotonic() < deadline and process.poll() is None:
        if "Server is running on" in log.read_text(errors="replace"):
            return
        time.sleep(0.1)
    raise RuntimeError(log.read_text(errors="replace"))


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self, tmp_path_factory):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield server_url
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        java = which("java")
        if not java:
            raise RuntimeError("Java is required")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        workdir = tmp_path_factory.mktemp("accounts")
        log = workdir / "server.log"
        with log.open("w") as output, Popen(
            [java, "-jar", str(jar_path), str(port)],
            cwd=workdir,
            stdout=output,
            stdin=PIPE,
            text=True,
        ) as process:
            try:
                _wait_server(process, log)
                yield f"http://127.0.0.1:{port}"
            finally:
                try:
                    process.communicate("stop\n", timeout=5)
                except TimeoutExpired:
                    process.kill()
                    process.wait()

    @pytest.fixture(autouse=True)
    def setup_client(self, server_for_tests):
        self.client = Client(server_for_tests, None)

    def test_client_register_success(self):
        # arrange
        rand_value = token_hex(8)
        login = f"loginRegisterCorrect_{rand_value}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert type(account.active_session) is int

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        rand_value = token_hex(8)
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert type(account.active_session) is int

        self.client.logout(account)
