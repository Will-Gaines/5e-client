import re
import typing as t

from pydantic import BaseModel, ConfigDict, field_validator

from dnd_api.api import constants
from dnd_api.api import types


class GeneralResponse(BaseModel):
    """The basic response structure all endpoints should follow

    Reference: https://docs.dnd5eapi.co/reference/schemas#api-reference
    """

    index: str
    name: str
    url: str
    updated_at: str


class ApiReference(BaseModel):
    """The structure referencing another object in the API (eg an ability score)"""

    index: str
    name: str
    url: str


class ListResponse(BaseModel):
    """General response for the base url for each group, returning a list of API obejct references
    eg https://www.dnd5eapi.co/api/2014/spells
    """

    count: int
    results: list[ApiReference]


class AreaOfEffect(BaseModel):
    type: str
    size: int


class DifficultyCheck(BaseModel):
    """Model representing a difficulty check"""

    dc_type: ApiReference
    dc_value: t.Optional[int] = None
    dc_success: types.DCSuccessType


class DamageType(BaseModel):
    damage_type: ApiReference
    damage_at_slot_level: dict[int, str]

    @field_validator("damage_at_slot_level", mode="after")
    @classmethod
    def damage_dice_check(cls, damage_dict: dict[int, str]) -> dict[int, str]:
        for level, dice_str in damage_dict.items():
            if not re.match(constants.DAMAGE_DICE_PATTERN, dice_str):
                raise ValueError(f"Invalid damage dice format {dice_str}")
        return damage_dict


class SpellResponse(GeneralResponse):
    """The response structure for a single spell from an index endpoint
    eg: https://www.dnd5eapi.co/api/2014/spells/fireball
    """

    ConfigDict(extra="forbid")

    desc: t.Optional[str] = None
    higher_level: str
    range: str
    components: t.Optional[list[types.Components]] = None
    material: t.Optional[str] = None
    ritual: bool
    duration: str
    concentration: bool
    casting_time: str
    level: int
    damage: t.Optional[DamageType] = None
    dc: t.Optional[DifficultyCheck] = None
    area_of_effect: t.Optional[AreaOfEffect] = None
    school: ApiReference
    classes: list[ApiReference]
    subclasses: list[ApiReference]

    @field_validator("desc", "higher_level", mode="before")
    @classmethod
    def simplify_string(cls, value: t.Any) -> t.Any:
        if isinstance(value, list):
            return " ".join(value).strip()
        return value

    @field_validator("damage", mode="before")
    @classmethod
    def unnest_list(cls, value: t.Any) -> t.Any:
        """Unpack single-item lists for consistency between editions"""
        if isinstance(value, list) and len(value) == 1:
            return value[0]
        return value
