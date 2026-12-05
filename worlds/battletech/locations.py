from __future__ import annotations
from random import Random
from typing import TYPE_CHECKING
from BaseClasses import ItemClassification as IC, Location
from .items import BattleTechItem
from .data import constants
from .data.derived_data import locations
from .data.location_data import static_location_data, dynamic_location_data, BattleTechStaticLocationDatum, \
        BattleTechStaticLocationType, BattleTechDynamicLocationDatum, BattleTechDynamicLocationType
from .data.region_data import region_data
from .random_bag import RandomBag
if TYPE_CHECKING:
    from .world import BattleTechWorld

# Each Location instance must correctly report the "game" it belongs to.
# To make this simple, it is common practice to subclass the basic Location class and override the "game" field.
class BattleTechLocation(Location):
    """Archipelago representation of a location check in BattleTech"""
    game = constants.GAME_NAME


def map_contract_ids_to_difficulties(random: Random) -> dict[int, int]:
    contract_ids: list[int] = []
    for location in dynamic_location_data:
        match location.location_type:
            case BattleTechDynamicLocationType.CONTRACT | BattleTechDynamicLocationType.RARE_CONTRACT:
                assert location.count == 2, f"Location id {location.location_id} has unexpected count {location.count}"
                contract_ids.append(location.location_id)
    contract_bag: RandomBag[int] = RandomBag(contract_ids, random)

    contract_difficulty: int = constants.MIN_CONTRACT_LOW_DIFFICULTY
    result: dict[int, int] = {}
    for _ in range(len(contract_ids)): # first id: low difficulty
        result[contract_bag.take()] = contract_difficulty
        contract_difficulty += 1
        if contract_difficulty > constants.MAX_CONTRACT_LOW_DIFFICULTY:
            contract_difficulty = constants.MIN_CONTRACT_LOW_DIFFICULTY

    for _ in range(len(contract_ids)): # second id: high difficulty
        result[contract_bag.take() + 1] = contract_difficulty + constants.CONTRACT_LOW_TO_HIGH_DIFFICULTY
        contract_difficulty += 1
        if contract_difficulty > constants.MAX_CONTRACT_LOW_DIFFICULTY:
            contract_difficulty = constants.MIN_CONTRACT_LOW_DIFFICULTY

    return result

# Technically not used in generation, but since we're already doing contract ids -> difficulties, we might as well do
# this here too
def map_contract_ids_to_counts(random: Random) -> dict[int, int]:
    contract_ids: list[int] = []
    rare_contract_ids: list[int] = []
    for location in locations:
        if isinstance(location, BattleTechDynamicLocationDatum):
            match location.location_type:
                case BattleTechDynamicLocationType.CONTRACT:
                    contract_ids.append(location.location_id)
                case BattleTechDynamicLocationType.RARE_CONTRACT:
                    rare_contract_ids.append(location.location_id)
    contract_bag: RandomBag[int] = RandomBag(contract_ids, random)
    rare_contract_bag: RandomBag[int] = RandomBag(rare_contract_ids, random)

    result: dict[int, int] = {}

    contract_quantity_index: int = 0
    for _ in range(len(contract_ids)):
        result[contract_bag.take()] = constants.CONTRACT_QUANTITIES[contract_quantity_index]
        contract_quantity_index = (contract_quantity_index + 1) % len(constants.CONTRACT_QUANTITIES)

    rare_contract_quantity_index: int = 0
    for _ in range(len(rare_contract_ids)):
        result[rare_contract_bag.take()] = constants.CONTRACT_QUANTITIES[contract_quantity_index]
        rare_contract_quantity_index = (rare_contract_quantity_index + 1) % len(constants.RARE_CONTRACT_QUANTITIES)

    return result


def create_locations(world: BattleTechWorld) -> None:
    last_story_location_datum: BattleTechStaticLocationDatum = next( \
            (x for x in reversed(static_location_data) \
            if x.location_type == BattleTechStaticLocationType.EVENT))

    for location_datum in locations:
        if isinstance(location_datum, BattleTechStaticLocationDatum):
            region = world.get_region(location_datum.region)
            assert region

            location_id = None if location_datum.location_type == BattleTechStaticLocationType.EVENT \
                    else location_datum.location_id
            location = BattleTechLocation(world.player, location_datum.location_name, location_id, region)

            if location_datum.location_id == last_story_location_datum.location_id:
                victory_item = BattleTechItem(constants.VICTORY_ITEM, IC.progression, None, world.player)
                location.place_locked_item(victory_item)
            elif location_datum.location_type == BattleTechStaticLocationType.EVENT:
                event_item = BattleTechItem(location_datum.location_name, IC.progression, None, world.player)
                location.place_locked_item(event_item)

            region.locations.append(location)
        else:
            assert isinstance(location_datum, BattleTechDynamicLocationDatum)

            region_name: str = ""
            match location_datum.location_type:
                case BattleTechDynamicLocationType.CONTRACT | BattleTechDynamicLocationType.RARE_CONTRACT:
                    contract_difficulty = world.contract_ids_to_difficulties[location_datum.location_id]
                    for region_index, region_datum in enumerate(region_data):
                        if contract_difficulty < region_datum.max_difficulty:
                            region_name = region_data[region_index - 1].region_name
                            break
                    assert region_name, f"Could not find a region for contract location id " + \
                            f"{location_datum.location_id}, difficulty {contract_difficulty}"
                case _:
                    assert location_datum.region
                    region_name = location_datum.region

            region = world.get_region(region_name)
            assert region
            location = BattleTechLocation(world.player, location_datum.location_name, location_datum.location_id,
                    region)
            region.locations.append(location)
