import json

import Utils
from settings import get_settings
from worlds.Files import APProcedurePatch, APTokenMixin, APPatchExtension
from .data import memory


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
        from randomizer.logic.mappings import _compute_npc_presence_mapping # noqa
        settings = Settings()
        print(patch_dict["Flagstring"])
        settings.set_from_flag_string(patch_dict["Flagstring"])
        print(settings.get_flag_string())
        settings.ap_plando = True
        settings.placements = patch_dict
        new_world = create(patch_dict["Seed"], settings, lambda text, value: print(text, value))
        # new_mapping = _compute_check_bit_mapping(new_world)
        # new_chest_mapping = new_mapping[0]
        # for key, value in new_chest_mapping.items():
        #     print(f"  {key}: Flag({hex(value[0]).upper().replace("X", "x")}, {value[1]}),")
        # new_mapping = _compute_npc_presence_mapping(new_world)
        # new_chest_mapping = new_mapping[0]
        # for key, value in new_chest_mapping.items():
        #     print(f"  {key}: Flag({hex(value[0]).upper().replace("X", "x")}, {value[1]}),")
        # cumulative = 0
        # room_bit_offsets: dict[int, int] = {}
        # for room_id in range(len(new_world.rooms._rooms)):
        #     room_bit_offsets[room_id] = cumulative
        #     room = new_world.rooms._rooms[room_id]
        #     count = len(room.objects) if room is not None else 0
        #     cumulative += count


        result = new_world.get_patch()
        rom_data = bytearray(rom)
        for address, data in result._data.items():
            rom_data[address:address + len(data)] = data
        rom_name = bytearray(patch_dict["RomName"], 'utf-8')
        rom_data[memory.rom_name_location:memory.rom_name_location + len(rom_name)] = rom_name
        return rom_data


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