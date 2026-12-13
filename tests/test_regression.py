from unittest.mock import Mock, patch

import pytest

from ru.hse.OperationResponse import OperationResponse as Response
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client


def test_zero_session():
    auth = Mock()
    auth.register.return_value = Response(Response.SUCCEED, 0)
    auth.logout.return_value = Response.SUCCEED_RESPONSE
    client = Client(auth, Mock())
    account = client.register("user", "sample")
    assert account.active_session == 0
    assert client.logout(account)
    auth.logout.assert_called_once_with("user", 0)
    assert not client.get_account_manager().get_exceptions()


def test_nested_response():
    response = Response.from_string("4|3|0|1|a|b")
    assert response.to_result_string() == "4|3|0|1|a|b"
    assert "a|b" in str(response)


@pytest.mark.parametrize("text", ["bad", "-1", "0|1", "0|9|a", "0|2|bad"])
def test_invalid_response(text):
    response = Response.from_string(text)
    assert response.code == Response.UNDEFINED_ERROR
    assert response.body == text


@pytest.mark.parametrize(("exit_code", "reachable"), [(0, True), (1, False)])
def test_ping_checks_icmp(exit_code, reachable):
    module = "ru.hse.client.ApiClient"
    with (
        patch(f"{module}.which", return_value="/system/bin/ping"),
        patch(
            f"{module}.subprocess.run", return_value=Mock(returncode=exit_code)
        ) as run,
    ):
        result = ApiClient("http://localhost:7000").ping("localhost", 2)
        assert result is reachable
        run.assert_called_once_with(
            ["/system/bin/ping", "-c", "1", "localhost"], check=False, timeout=5
        )


def test_ping_rejects_host_starting_with_dash():
    with patch("ru.hse.client.ApiClient.subprocess.run") as run:
        client = ApiClient("http://localhost:7000")
        assert client.ping("-invalid", 0) is False
        run.assert_not_called()


def test_encoded_password_can_be_omitted():
    assert AccountManager.get_encoded_password() is None
    assert AccountManager.get_encoded_password("") is None
    assert AccountManager.get_encoded_password("sample") == "encoded_sample"


@pytest.mark.parametrize("keyword", ["amount", "balance"])
def test_deposit_accepts_both_keyword_names(keyword):
    with patch("requests.post") as post:
        post.return_value.text = "0"
        client = ApiClient("https://example.org")
        response = client.deposit("user", 0, **{keyword: 5.0})
        assert response.code == Response.SUCCEED
        assert post.call_args.kwargs["json"]["amount"] == 5.0


@pytest.mark.parametrize("operation", ["deposit", "withdraw"])
def test_money_request(operation):
    with patch("requests.post") as post:
        post.return_value.text = "0"
        client = ApiClient("https://example.org")
        assert getattr(client, operation)("user", 0, 5.0).code == Response.SUCCEED
        post.assert_called_once_with(
            f"https://example.org/account/{operation}",
            json={"login": "user", "session": 0, "amount": 5.0},
            timeout=10,
        )
