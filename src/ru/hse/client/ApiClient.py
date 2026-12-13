# The only subprocess call runs the system ping without a shell.
import subprocess  # nosec B404
from shutil import which

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    def _post(self, path: str, **data: object) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}/{path}", json=data, timeout=10
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as exc:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(exc))
        except requests.RequestException as exc:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(exc))

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "account/withdraw", login=login, session=session, amount=balance
        )

    def deposit(
        self,
        login: str,
        session: int,
        balance: float | None = None,
        *,
        amount: float | None = None,
    ) -> OperationResponse:
        if balance is not None and amount is not None:
            raise TypeError("Pass either balance or amount")
        value = balance if balance is not None else amount
        if value is None:
            raise TypeError("The deposit amount is required")
        return self._post("account/deposit", login=login, session=session, amount=value)

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("account/balance", login=login, session=session)

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("register", login=login, password=password)

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("login", login=login, password=password)

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post("account/logout", login=login, session=active_session)

    def ping(self, host: str, retry_count: int) -> bool:
        # The original interface accepts retry_count and sends one probe.
        _ = retry_count
        if not host or host.startswith("-") or "\0" in host:
            return False
        executable = which("ping")
        if executable is None:
            return False
        try:
            # The host is one argument and cannot start with an option prefix.
            result = subprocess.run(  # nosec B603
                [executable, "-c", "1", host], check=False, timeout=5
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0
