from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..models.pricing_model_enum import PricingModelEnum
from ..types import UNSET, Unset

T = TypeVar("T", bound="PatchedServiceCreateUpdateRequest")


@_attrs_define
class PatchedServiceCreateUpdateRequest:
    """Serializer for creating/updating Service objects.

    Attributes:
        common_service_id (None | Unset | UUID):
        name (str | Unset):
        description (str | Unset): Λεπτομερής περιγραφή της παρεχόμενης υπηρεσίας
        pricing_model (PricingModelEnum | Unset): * `PER_CHILD` - Ανά Άτομο
            * `FIXED` - Σταθερό πακέτο
            * `PER_HOUR` - Ανά ώρα
        base_price (None | str | Unset): Base price in euros. For 'Per Person' pricing, this is the price per person.
            For 'Fixed Package', this is the total package price.
        is_active (bool | Unset): Αποεπιλέξτε για να κρύψετε αυτήν την υπηρεσία από τους πελάτες
        order (int | Unset): Η σειρά στην οποία θα εμφανιστεί η υπηρεσία.
    """

    common_service_id: None | Unset | UUID = UNSET
    name: str | Unset = UNSET
    description: str | Unset = UNSET
    pricing_model: PricingModelEnum | Unset = UNSET
    base_price: None | str | Unset = UNSET
    is_active: bool | Unset = UNSET
    order: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        common_service_id: None | str | Unset
        if isinstance(self.common_service_id, Unset):
            common_service_id = UNSET
        elif isinstance(self.common_service_id, UUID):
            common_service_id = str(self.common_service_id)
        else:
            common_service_id = self.common_service_id

        name = self.name

        description = self.description

        pricing_model: str | Unset = UNSET
        if not isinstance(self.pricing_model, Unset):
            pricing_model = self.pricing_model.value

        base_price: None | str | Unset
        if isinstance(self.base_price, Unset):
            base_price = UNSET
        else:
            base_price = self.base_price

        is_active = self.is_active

        order = self.order

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if common_service_id is not UNSET:
            field_dict["common_service_id"] = common_service_id
        if name is not UNSET:
            field_dict["name"] = name
        if description is not UNSET:
            field_dict["description"] = description
        if pricing_model is not UNSET:
            field_dict["pricing_model"] = pricing_model
        if base_price is not UNSET:
            field_dict["base_price"] = base_price
        if is_active is not UNSET:
            field_dict["is_active"] = is_active
        if order is not UNSET:
            field_dict["order"] = order

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        if not isinstance(self.common_service_id, Unset):
            if isinstance(self.common_service_id, UUID):
                files.append(
                    (
                        "common_service_id",
                        (None, str(self.common_service_id), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "common_service_id",
                        (None, str(self.common_service_id).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.name, Unset):
            files.append(("name", (None, str(self.name).encode(), "text/plain")))

        if not isinstance(self.description, Unset):
            files.append(
                ("description", (None, str(self.description).encode(), "text/plain"))
            )

        if not isinstance(self.pricing_model, Unset):
            files.append(
                (
                    "pricing_model",
                    (None, str(self.pricing_model.value).encode(), "text/plain"),
                )
            )

        if not isinstance(self.base_price, Unset):
            if isinstance(self.base_price, str):
                files.append(
                    ("base_price", (None, str(self.base_price).encode(), "text/plain"))
                )
            else:
                files.append(
                    ("base_price", (None, str(self.base_price).encode(), "text/plain"))
                )

        if not isinstance(self.is_active, Unset):
            files.append(
                ("is_active", (None, str(self.is_active).encode(), "text/plain"))
            )

        if not isinstance(self.order, Unset):
            files.append(("order", (None, str(self.order).encode(), "text/plain")))

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_common_service_id(data: object) -> None | Unset | UUID:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                common_service_id_type_0 = UUID(data)

                return common_service_id_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | Unset | UUID, data)

        common_service_id = _parse_common_service_id(d.pop("common_service_id", UNSET))

        name = d.pop("name", UNSET)

        description = d.pop("description", UNSET)

        _pricing_model = d.pop("pricing_model", UNSET)
        pricing_model: PricingModelEnum | Unset
        if isinstance(_pricing_model, Unset):
            pricing_model = UNSET
        else:
            pricing_model = PricingModelEnum(_pricing_model)

        def _parse_base_price(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        base_price = _parse_base_price(d.pop("base_price", UNSET))

        is_active = d.pop("is_active", UNSET)

        order = d.pop("order", UNSET)

        patched_service_create_update_request = cls(
            common_service_id=common_service_id,
            name=name,
            description=description,
            pricing_model=pricing_model,
            base_price=base_price,
            is_active=is_active,
            order=order,
        )

        patched_service_create_update_request.additional_properties = d
        return patched_service_create_update_request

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
