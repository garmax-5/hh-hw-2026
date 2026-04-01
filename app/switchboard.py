from __future__ import annotations

from dataclasses import dataclass

from app.users import User, LocalUser, ForeignUser

LOCAL_PHONE_PREFIX = "+7"


@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self._active_calls_count: int = 0
        self._cross_border_calls_count: int = 0

    def register_call(self, raw_call: str) -> ActiveCall:
        caller_data, receiver_data = self._parse_raw_call(raw_call)

        caller = self._build_user(*caller_data)
        receiver = self._build_user(*receiver_data)

        active_call = ActiveCall(caller=caller, receiver=receiver)
        self._active_calls.append(active_call)

        self._active_calls_count += 1
        if active_call.is_cross_border:
            self._cross_border_calls_count += 1

        return active_call

    def _parse_raw_call(self, raw_call: str) -> tuple[tuple[int, str, str], tuple[int, str, str]]:
        if not isinstance(raw_call, str):
            raise TypeError("raw_call must be str")

        parts = [part.strip() for part in raw_call.split(",")]
        if len(parts) != 6:
            raise ValueError("raw_call must contain exactly 6 comma-separated values")

        caller_id_raw, caller_name, caller_phone, receiver_id_raw, receiver_name, receiver_phone = parts

        if not caller_name:
            raise ValueError("caller_name cannot be empty")
        if not caller_phone:
            raise ValueError("caller_phone cannot be empty")
        if not receiver_name:
            raise ValueError("receiver_name cannot be empty")
        if not receiver_phone:
            raise ValueError("receiver_phone cannot be empty")

        try:
            caller_id = int(caller_id_raw)
            receiver_id = int(receiver_id_raw)
        except ValueError as exc:
            raise ValueError("caller_id and receiver_id must be int") from exc

        caller_data = (caller_id, caller_name, caller_phone)
        receiver_data = (receiver_id, receiver_name, receiver_phone)

        return caller_data, receiver_data

    def _build_user(self, user_id: int, fullname: str, phone: str) -> User:
        user_cls = LocalUser if phone.startswith(LOCAL_PHONE_PREFIX) else ForeignUser
        return user_cls(id=user_id, fullname=fullname, phone=phone)

    def get_active_calls_count(self) -> int:
        return self._active_calls_count

    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count
