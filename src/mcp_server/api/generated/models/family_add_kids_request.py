from __future__ import annotations

import json
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types

if TYPE_CHECKING:
    from ..models.kid_request import KidRequest


T = TypeVar("T", bound="FamilyAddKidsRequest")


@_attrs_define
class FamilyAddKidsRequest:
    """Serializer for adding kids.

    Attributes:
        kids (list[KidRequest]):
    """

    kids: list[KidRequest]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        kids = []
        for kids_item_data in self.kids:
            kids_item = kids_item_data.to_dict()
            kids.append(kids_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "kids": kids,
            }
        )

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        for kids_item_element in self.kids:
            files.append(
                (
                    "kids",
                    (
                        None,
                        json.dumps(kids_item_element.to_dict()).encode(),
                        "application/json",
                    ),
                )
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.kid_request import KidRequest

        d = dict(src_dict)
        kids = []
        _kids = d.pop("kids")
        for kids_item_data in _kids:
            kids_item = KidRequest.from_dict(kids_item_data)

            kids.append(kids_item)

        family_add_kids_request = cls(
            kids=kids,
        )

        family_add_kids_request.additional_properties = d
        return family_add_kids_request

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
