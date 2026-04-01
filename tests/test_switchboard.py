import pytest

from app.switchboard import Switchboard
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1


def test_register_call_creates_two_local_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Danil Kolbasenko,+79990000000,2,Natalia Pekhota,+78880000000"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, LocalUser)
    assert active_call.is_cross_border is False


def test_register_call_creates_two_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Dean Winchester,+15551234567,2,Sam Winchester,+33123456789"
    )

    assert isinstance(active_call.caller, ForeignUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.is_cross_border is False


def test_register_call_trims_spaces_in_raw_call() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        " 1 , Sherlock Holmes  , +79990000000 , 2 ,  John Watson , +15551234567 "
    )

    assert active_call.caller.id == 1
    assert active_call.caller.fullname == "Sherlock Holmes"
    assert active_call.receiver.id == 2
    assert active_call.receiver.fullname == "John Watson"


def test_register_call_raises_error_when_fields_count_is_invalid() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="exactly 6"):
        switchboard.register_call("1,Marty McFly,+79990000000,2,Emmett Brown")


def test_register_call_raises_error_when_id_is_not_integer() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="must be int"):
        switchboard.register_call(
            "abc,Walter White,+79990000000,2,Jesse Pinkman,+15551234567"
        )


def test_register_call_raises_error_when_name_is_empty() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="caller_name cannot be empty"):
        switchboard.register_call(
            "1, ,+79990000000,2,Lloyd Forester,+15551234567"
        )