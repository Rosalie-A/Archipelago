import json

import Utils
from settings import get_settings
from worlds.Files import APProcedurePatch, APTokenMixin, APPatchExtension
from worlds.smrpg.data import memory


def get_base_rom_as_bytes() -> bytes:
    with open(get_settings().smrpg_options.rom_file, "rb") as infile:
        base_rom_bytes = bytes(Utils.read_snes_rom(infile))
    return base_rom_bytes

class SMRPGPatchExtension(APPatchExtension):
    game = "Super Mario RPG"

    @staticmethod
    def apply_patch(caller, rom, placement_file):
        patch_dict = json.loads(caller.get_file(placement_file))
        from . import importer
        from randomizer.main import create # noqa
        from randomizer.types.settings import Settings # noqa
        settings = Settings()
        settings.set_from_flag_string(patch_dict["Flagstring"])
        result = create(patch_dict["Seed"], settings, lambda text, value: print(text, value)).get_patch()
        for address, data in result._data.items():
            rom[address:address + len(data)] = data
        rom_name = bytearray(patch_dict["RomName"], 'utf-8')
        rom[memory.rom_name_location:memory.rom_name_location + len(rom_name)] = rom_name
        return rom


class SMRPGProcedurePatch(APProcedurePatch, APTokenMixin):
    game = "Super Mario RPG"
    hash = "d0b68d68d9efc0558242f5476d1c5b81"
    patch_file_ending = ".apsmrpg"
    result_file_ending = ".sfc"

    procedure = [
        ("apply_patch", ["placement_file.json"])
    ]

    @classmethod
    def get_source_data(cls) -> bytes:
        return get_base_rom_as_bytes()