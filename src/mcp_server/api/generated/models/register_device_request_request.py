from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..models.device_type_enum import DeviceTypeEnum
from ..types import UNSET, Unset

T = TypeVar("T", bound="RegisterDeviceRequestRequest")


@_attrs_define
class RegisterDeviceRequestRequest:
    """Serializer for device registration request.

    Attributes:
        device_token (str):
        device_type (DeviceTypeEnum): * `ios` - ios
            * `android` - android
        app_version (str | Unset):
    """

    device_token: str
    device_type: DeviceTypeEnum
    app_version: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        device_token = self.device_token

        device_type = self.device_type.value

        app_version = self.app_version

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "device_token": device_token,
                "device_type": device_type,
            }
        )
        if app_version is not UNSET:
            field_dict["app_version"] = app_version

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(
            ("device_token", (None, str(self.device_token).encode(), "text/plain"))
        )

        files.append(
            ("device_type", (None, str(self.device_type.value).encode(), "text/plain"))
        )

        if not isinstance(self.app_version, Unset):
            files.append(
                ("app_version", (None, str(self.app_version).encode(), "text/plain"))
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        device_token = d.pop("device_token")

        device_type = DeviceTypeEnum(d.pop("device_type"))

        app_version = d.pop("app_version", UNSET)

        register_device_request_request = cls(
            device_token=device_token,
            device_type=device_type,
            app_version=app_version,
        )

        register_device_request_request.additional_properties = d
        return register_device_request_request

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
