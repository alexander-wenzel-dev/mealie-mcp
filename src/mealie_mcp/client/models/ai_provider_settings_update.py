from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="AIProviderSettingsUpdate")


@_attrs_define
class AIProviderSettingsUpdate:
    """
    Attributes:
        default_provider_id (None | str):
        audio_provider_id (None | str):
        image_provider_id (None | str):
        enrich_non_ai_imports (bool | Unset):  Default: False.
    """

    default_provider_id: str | None
    audio_provider_id: str | None
    image_provider_id: str | None
    enrich_non_ai_imports: bool | Unset = False
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        default_provider_id: str | None
        default_provider_id = self.default_provider_id

        audio_provider_id: str | None
        audio_provider_id = self.audio_provider_id

        image_provider_id: str | None
        image_provider_id = self.image_provider_id

        enrich_non_ai_imports = self.enrich_non_ai_imports

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "defaultProviderId": default_provider_id,
                "audioProviderId": audio_provider_id,
                "imageProviderId": image_provider_id,
            }
        )
        if enrich_non_ai_imports is not UNSET:
            field_dict["enrichNonAiImports"] = enrich_non_ai_imports

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_default_provider_id(data: object) -> str | None:
            if data is None:
                return data
            return cast(None | str, data)

        default_provider_id = _parse_default_provider_id(d.pop("defaultProviderId"))

        def _parse_audio_provider_id(data: object) -> str | None:
            if data is None:
                return data
            return cast(None | str, data)

        audio_provider_id = _parse_audio_provider_id(d.pop("audioProviderId"))

        def _parse_image_provider_id(data: object) -> str | None:
            if data is None:
                return data
            return cast(None | str, data)

        image_provider_id = _parse_image_provider_id(d.pop("imageProviderId"))

        enrich_non_ai_imports = d.pop("enrichNonAiImports", UNSET)

        ai_provider_settings_update = cls(
            default_provider_id=default_provider_id,
            audio_provider_id=audio_provider_id,
            image_provider_id=image_provider_id,
            enrich_non_ai_imports=enrich_non_ai_imports,
        )

        ai_provider_settings_update.additional_properties = d
        return ai_provider_settings_update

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
