from __future__ import annotations
import csv
import locale
from pathlib import Path
from . import constants

class BattleTechRegionDatum:
    """
    A row from regions.csv
    """
    region_name: str
    max_difficulty: int # The maximum difficulty available if this region is unlocked, in half-skulls

    def __init__(self, row: dict[str, str]):
        self.region_name = row["region_name"]
        self.max_difficulty = int(row["max_difficulty"])

    def validate(self) -> None:
        assert self.region_name
        assert self.max_difficulty > 0
        assert self.max_difficulty <= constants.DIFFICULTY_LEVELS

    def __str__(self) -> str:
        return str(self.__dict__)


region_data: list[BattleTechRegionDatum] = []

def init_regions() -> None:
    region_names = set()

    path = Path(__file__).parent.joinpath("regions.csv")
    with open(path, encoding=locale.getencoding()) as regions_file:
        region_reader = csv.DictReader(regions_file)
        for region_row in region_reader:
            if not region_row["region_name"]:
                continue
            region = BattleTechRegionDatum(region_row)

            region.validate()
            assert region.region_name not in region_names
            region_names.add(region.region_name)

            region_data.append(region)

init_regions()
