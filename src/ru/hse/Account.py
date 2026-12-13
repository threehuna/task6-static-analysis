from typing import Callable
from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str):
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self):
        return self.active_session

    def _request(
        self,
        operation: Callable[[IAccountDataSource, str, int], OperationResponse],
        *,
        withdrawal=False,
        check_session=True
    ) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = operation(self.storage, self.login, self.active_session)
        if response.code == OperationResponse.CONNECTION_ERROR:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if response.code == OperationResponse.NOT_LOGGED:
            return OperationResponse.NOT_LOGGED_RESPONSE
        if check_session and response.code == OperationResponse.INCORRECT_SESSION:
            return OperationResponse.INCORRECT_SESSION_RESPONSE
        return self._balance_response(response, withdrawal)

    @staticmethod
    def _balance_response(
        response: OperationResponse, withdrawal: bool
    ) -> OperationResponse:
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        valid = response.code == OperationResponse.SUCCEED
        if withdrawal and response.code == OperationResponse.NO_MONEY:
            valid = True
        if valid and isinstance(response.body, float):
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def withdraw(self, amount: float):
        return self._request(
            lambda db, user, sid: db.withdraw(user, sid, amount), withdrawal=True
        )

    def deposit(self, amount: float):
        return self._request(
            lambda db, user, sid: db.deposit(user, sid, amount), check_session=False
        )

    def get_balance(self):
        return self._request(lambda db, user, sid: db.get_balance(user, sid))

    def init_data_storage(self, accounts_data):
        self.storage = accounts_data
