from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..models.booking_status_update_action_enum import BookingStatusUpdateActionEnum
from ..types import UNSET, Unset

T = TypeVar("T", bound="PatchedBookingStatusUpdateRequest")


@_attrs_define
class PatchedBookingStatusUpdateRequest:
    """Serializer for updating booking status.

    Attributes:
        action (BookingStatusUpdateActionEnum | Unset): * `approve` - approve
            * `reject` - reject
            * `cancel` - cancel
            * `confirm` - confirm
    """

    action: BookingStatusUpdateActionEnum | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        action: str | Unset = UNSET
        if not isinstance(self.action, Unset):
            action = self.action.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if action is not UNSET:
            field_dict["action"] = action

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        if not isinstance(self.action, Unset):
            files.append(
                ("action", (None, str(self.action.value).encode(), "text/plain"))
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _action = d.pop("action", UNSET)
        action: BookingStatusUpdateActionEnum | Unset
        if isinstance(_action, Unset):
            action = UNSET
        else:
            action = BookingStatusUpdateActionEnum(_action)

        patched_booking_status_update_request = cls(
            action=action,
        )

        patched_booking_status_update_request.additional_properties = d
        return patched_booking_status_update_request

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
