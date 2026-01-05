from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types

T = TypeVar("T", bound="PasswordChangeRequest")


@_attrs_define
class PasswordChangeRequest:
    """Serializer for password change.

    Attributes:
        old_password (str):
        new_password (str):
        new_password_confirm (str):
    """

    old_password: str
    new_password: str
    new_password_confirm: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        old_password = self.old_password

        new_password = self.new_password

        new_password_confirm = self.new_password_confirm

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "old_password": old_password,
                "new_password": new_password,
                "new_password_confirm": new_password_confirm,
            }
        )

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(
            ("old_password", (None, str(self.old_password).encode(), "text/plain"))
        )

        files.append(
            ("new_password", (None, str(self.new_password).encode(), "text/plain"))
        )

        files.append(
            (
                "new_password_confirm",
                (None, str(self.new_password_confirm).encode(), "text/plain"),
            )
        )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        old_password = d.pop("old_password")

        new_password = d.pop("new_password")

        new_password_confirm = d.pop("new_password_confirm")

        password_change_request = cls(
            old_password=old_password,
            new_password=new_password,
            new_password_confirm=new_password_confirm,
        )

        password_change_request.additional_properties = d
        return password_change_request

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
