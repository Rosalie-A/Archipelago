from typing import TYPE_CHECKING, Any
import logging
from logging import Logger

from worlds.AutoSNIClient import SNIClient
from .data.ItemNames import ItemNames
from .data.LocationNames import LocationNames
from .data import memory
from .data.items import consumable_items, gear_items, key_items, spell_items, coins_items, frog_coins_items, \
    spell_id_lookup, card_items, fireworks_items, wedding_gear_items

if TYPE_CHECKING:
    from SNIClient import SNIContext

snes_logger: Logger = logging.getLogger("SNES")

class SMRPGClient(SNIClient):
    game: str = "Super Mario RPG"
    patch_suffix = ".apsmrpg"
    location_name_to_id: dict[str, int] | None
    current_memory_batch: bytes | None

    def __init__(self):
        super()
        self.location_name_to_id = None
        self.item_name_to_id = None
        self.current_memory_batch = None
        self.slot_data = None

    async def validate_rom(self, ctx: "SNIContext") -> bool:
        from SNIClient import snes_read

        rom_name: bytes = await snes_read(ctx, memory.rom_name_location, 20)
        if rom_name is None or rom_name[:5] != b"SMRPG":
            return False

        ctx.game = self.game
        ctx.items_handling = 0b101
        ctx.rom = rom_name

        return True

    async def game_watcher(self, ctx: "SNIContext"):
        from SNIClient import snes_flush_writes
        if ctx.server is None or ctx.slot is None:
            # not successfully connected to a multiworld server, cannot process the game sending items
            return
        if await self.connection_check(ctx) == False:
            print("No sending")
            return
        print("Sending")
        await self.check_locations(ctx)
        await self.receive_items(ctx)
        await snes_flush_writes(ctx)

    def on_package(self, ctx: "SNIContext", cmd: str, args: dict[str, Any]) -> None:
        super().on_package(ctx, cmd, args)

        if cmd == "Connected":
            self.slot_data = args.get("slot_data", None)
            self.max_fp = 255 if self.slot_data["UncapFP"] else 99
            self.suite_stays = [
                self.slot_data["SuiteStays1"],
                self.slot_data["SuiteStays2"],
                self.slot_data["SuiteStays3"],
                self.slot_data["SuiteStays4"],
                self.slot_data["SuiteStays5"],
                self.slot_data["SuiteStays6"]
            ]
            self.super_jumps = [
                self.slot_data["SuperJump1"],
                self.slot_data["SuperJump2"]
            ]
            self.knife_guy = [
                self.slot_data["KnifeGuy1"],
                self.slot_data["KnifeGuy2"]
            ]
            self.mimic_1_location = self.slot_data["Mimic1Location"]
            self.mimic_1_boss = self.slot_data["Mimic1Boss"]
            self.mimic_2_location = self.slot_data["Mimic2Location"]
            self.mimic_2_boss = self.slot_data["Mimic1Boss"]
            self.mimic_3_location = self.slot_data["Mimic3Location"]
            self.mimic_3_boss = self.slot_data["Mimic1Boss"]
            self.spells = self.slot_data["Spells"]

    async def connection_check(self, ctx: "SNIContext"):
        from SNIClient import snes_read
        rom: bytes = await snes_read(ctx, memory.rom_name_location, 20)
        if rom != ctx.rom:
            ctx.rom = None
            return False

        game_started_data = await snes_read(ctx, memory.game_has_started.address, 1)
        if game_started_data is None:
            return False
        game_started = game_started_data[0] & memory.game_has_started.bit_value
        if not game_started:
            return False

        current_music_data = await snes_read(ctx, memory.current_music_address, 1)
        if current_music_data is None:
            return False
        current_music = current_music_data[0]
        if current_music in [8, 9, 54, 255]:
            return False

        game_mode_data = await snes_read(ctx, memory.game_mode, 1)
        if game_mode_data is None:
            return False
        game_mode = game_mode_data[0]
        if game_mode != 0xC0:
            return False

        current_memory_batch_data = await snes_read(ctx, memory.flags_base_address, memory.flags_length)
        if current_memory_batch_data is None:
            return False

        game_mode_data = await snes_read(ctx, memory.game_mode, 1)
        if game_mode_data is None:
            return False
        game_mode = game_mode_data[0]
        if game_mode != 0xC0:
            return False

        current_music_data = await snes_read(ctx, memory.current_music_address, 1)
        if current_music_data is None:
            return False
        current_music = current_music_data[0]
        if current_music in [8, 9, 54, 255]:
            return False

        self.current_memory_batch = current_memory_batch_data

        # Caching of useful information.
        if self.location_name_to_id is None:
            from . import SMRPGWorld
            self.location_name_to_id = SMRPGWorld.location_name_to_id
            self.item_name_to_id = SMRPGWorld.item_name_to_id
        return True

    async def receive_items(self, ctx: "SNIContext"):
        # fireworks, wedding gear counter, maybe other counters?
        # fireworks counter set to 5 on fireworks obtained
        from SNIClient import snes_buffered_write, snes_read
        items_received_data = await snes_read(ctx, memory.items_received_address, memory.items_received_length)
        if items_received_data is None:
            return
        items_received_amount = int.from_bytes(items_received_data, "big")
        if items_received_amount == 0xFFFF:
            items_received_amount = 0
        if items_received_amount < len(ctx.items_received):
            item_received = ctx.items_received[items_received_amount]
            item_received_id = item_received.item
            item_received_name = ctx.item_names.lookup_in_game(item_received_id, ctx.game)
            # Flower, mushroom, gear, consumables, special, coins, frog coins
            if item_received_name == ItemNames.FLOWER:
                current_fp_data = await snes_read(ctx, memory.current_fp_address, 1)
                if current_fp_data is None:
                    return
                current_fp = current_fp_data[0]
                max_fp_data = await snes_read(ctx, memory.max_fp_address, 1)
                if max_fp_data is None:
                    return
                max_fp = max_fp_data[0]
                current_fp = min(current_fp + 1, self.max_fp)
                snes_buffered_write(ctx, memory.current_fp_address, bytes([current_fp]))
                max_fp = min(max_fp + 1, self.max_fp)
                snes_buffered_write(ctx, memory.max_fp_address, bytes([max_fp]))
                self.increment_items_received(ctx, items_received_amount, item_received)
            elif item_received_name == ItemNames.RECOVERY_MUSHROOM:
                max_fp_data = await snes_read(ctx, memory.max_fp_address, 1)
                if max_fp_data is None:
                    return
                max_fp = max_fp_data[0]
                snes_buffered_write(ctx, memory.current_fp_address, bytes([max_fp]))
                for character_stats_address in memory.character_stats_list:
                    max_hp_data = await snes_read(ctx, character_stats_address + memory.max_hp_offset, memory.hp_length)
                    if max_hp_data is None:
                        return
                    max_hp = int.from_bytes(max_hp_data, "little")
                    snes_buffered_write(ctx,
                                        character_stats_address + memory.current_hp_offset,
                                        bytes([max_hp % 256, max_hp // 256]))
                self.increment_items_received(ctx, items_received_amount, item_received)
            elif item_received_name in consumable_items:
                if item_received_name not in [ItemNames.MYSTERY_EGG, ItemNames.LAMBS_LURE, ItemNames.SHEEP_ATTACK,
                                              ItemNames.PROGRESSIVE_EGG]:
                    inventory_data = await snes_read(ctx, memory.item_inventory_address, memory.item_inventory_length)
                    if inventory_data is None:
                        return
                    found_index = -1
                    for index, inventory_item in enumerate(inventory_data):
                        if inventory_item == 255:
                            found_index = index
                            break
                    if found_index >= 0:
                        snes_buffered_write(ctx, memory.item_inventory_address + found_index, bytes([item_received_id]))
                        self.increment_items_received(ctx, items_received_amount, item_received)
                else:
                    inventory_data = await snes_read(ctx, memory.item_inventory_address, memory.item_inventory_length)
                    if inventory_data is None:
                        return
                    found_index = -1
                    for index, inventory_item in enumerate(inventory_data):
                        if inventory_item == 136:  # Sheep Attack
                            found_index = -2
                            # Write no card
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                        if inventory_item == 145:  # Mystery Egg
                            found_index = index
                            # Write Lamb's Lure
                            snes_buffered_write(ctx, memory.item_inventory_address + found_index,
                                                bytes([143]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                        if inventory_item == 143:  # Lamb's Lure
                            found_index = index
                            # Write Sheep Attack
                            snes_buffered_write(ctx, memory.item_inventory_address + found_index,
                                                bytes([136]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                    if found_index == -1:
                        for index, inventory_item in enumerate(inventory_data):
                            if inventory_item == 255:
                                found_index = index
                                break
                        if found_index >= 0:
                            # Write Mystery Egg
                            snes_buffered_write(ctx, memory.item_inventory_address + found_index,
                                                bytes([145]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
            elif item_received_name in gear_items:
                inventory_data = await snes_read(ctx, memory.gear_inventory_address, memory.gear_inventory_length)
                if inventory_data is None:
                    return
                found_index = -1
                for index, inventory_item in enumerate(inventory_data):
                    if inventory_item == 255:
                        found_index = index
                        break
                if found_index >= 0:
                    snes_buffered_write(ctx, memory.gear_inventory_address + found_index, bytes([item_received_id]))
                    self.increment_items_received(ctx, items_received_amount, item_received)
            elif item_received_name in key_items:
                if item_received_name not in [*card_items, *fireworks_items]:
                    inventory_data = await snes_read(ctx, memory.key_inventory_address, memory.key_inventory_length)
                    if inventory_data is None:
                        return
                    found_index = -1
                    for index, inventory_item in enumerate(inventory_data):
                        if inventory_item == 255:
                            found_index = index
                            break
                    if found_index >= 0:
                        if item_received_name in wedding_gear_items:
                            gear_count_data = await snes_read(ctx, memory.wedding_gear_counter, 1)
                            if gear_count_data is None:
                                return
                            gear_count = gear_count_data[0]
                            new_gear_count = min(gear_count + 1, 4)
                            snes_buffered_write(ctx, memory.wedding_gear_counter, bytes([new_gear_count]))
                        snes_buffered_write(ctx, memory.key_inventory_address + found_index, bytes([item_received_id]))
                        self.increment_items_received(ctx, items_received_amount, item_received)
                elif item_received_name in card_items:
                    inventory_data = await snes_read(ctx, memory.key_inventory_address, memory.key_inventory_length)
                    if inventory_data is None:
                        return
                    found_index = -1
                    for index, inventory_item in enumerate(inventory_data):
                        if inventory_item == 150: # Soprano Card
                            found_index = -2
                            # Write no card
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                        if inventory_item == 151: # Alto Card
                            found_index = index
                            # Write Tenor Card
                            snes_buffered_write(ctx, memory.key_inventory_address + found_index,
                                                bytes([152]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                        if inventory_item == 152: # Tenor Card
                            found_index = index
                            # Write Soprano Card
                            snes_buffered_write(ctx, memory.key_inventory_address + found_index,
                                                bytes([150]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                    if found_index == -1:
                        for index, inventory_item in enumerate(inventory_data):
                            if inventory_item == 255:
                                found_index = index
                                break
                        if found_index >= 0:
                            # Write Alto Card
                            snes_buffered_write(ctx, memory.key_inventory_address + found_index,
                                                bytes([151]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
                elif item_received_name in fireworks_items:
                    inventory_data = await snes_read(ctx, memory.key_inventory_address, memory.key_inventory_length)
                    if inventory_data is None:
                        return
                    found_index = -1
                    for index, inventory_item in enumerate(inventory_data):
                        if inventory_item == 137: # Carbo Cookie
                            found_index = -2
                            # Write nothing
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                        if inventory_item == 172: # Fireworks
                            found_index = index
                            # Write Shiny Stone
                            snes_buffered_write(ctx, memory.key_inventory_address + found_index,
                                                bytes([138]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                        if inventory_item == 138: # Shiny Stone
                            found_index = index
                            # Write Carbo Cookie
                            snes_buffered_write(ctx, memory.key_inventory_address + found_index,
                                                bytes([137]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
                            break
                    if found_index == -1:
                        for index, inventory_item in enumerate(inventory_data):
                            if inventory_item == 255:
                                found_index = index
                                break
                        if found_index >= 0:
                            # Write Fireworks and put 5 in Fireworks counter
                            snes_buffered_write(ctx, memory.key_inventory_address + found_index,
                                                bytes([172]))
                            snes_buffered_write(ctx, memory.fireworks_counter, bytes([5]))
                            self.increment_items_received(ctx, items_received_amount, item_received)
            elif item_received_name in spell_items:
                character_address = memory.spell_address_lookup[self.spells[item_received_name]]
                spell_index = spell_id_lookup[item_received_name]
                spell_byte = spell_index // 8
                spell_bit = 1 << (spell_index % 8)
                current_spell_data = await snes_read(ctx, character_address + spell_byte, 1)
                if current_spell_data is None:
                    return
                new_spell_data = current_spell_data[0] | spell_bit
                snes_buffered_write(ctx, character_address + spell_byte, bytes([new_spell_data]))
                self.increment_items_received(ctx, items_received_amount, item_received)
            elif item_received_name in coins_items.keys():
                coins_data = await snes_read(ctx, memory.coins_address, memory.coins_length)
                if coins_data is None:
                    return
                coins = int.from_bytes(coins_data, "little")
                coins_amount = coins_items[item_received_name]
                new_coins = min(coins + coins_amount, 9999)
                snes_buffered_write(ctx, memory.coins_address, bytes([new_coins % 256, new_coins // 256]))
                self.increment_items_received(ctx, items_received_amount, item_received)
            elif item_received_name in frog_coins_items.keys():
                frog_coins_data = await snes_read(ctx, memory.frog_coins_address, memory.frog_coins_length)
                if frog_coins_data is None:
                    return
                frog_coins = int.from_bytes(frog_coins_data, "little")
                coins_amount = frog_coins_items[item_received_name]
                new_frog_coins = min(frog_coins + coins_amount, 999)
                snes_buffered_write(ctx, memory.frog_coins_address, bytes([new_frog_coins % 256, new_frog_coins // 256]))
                self.increment_items_received(ctx, items_received_amount, item_received)
            elif item_received_name == ItemNames.BEETLEMANIA:
                self.increment_items_received(ctx, items_received_amount, item_received)
            else:
                raise ValueError(f"Invalid item name {item_received_name}.")


    async def check_locations(self, ctx: "SNIContext"):
        locations_to_check: list[int] = []
        for location_name, flag in memory.clear_to_check_locations.items():
            location_data = self.current_memory_batch[flag.address - memory.flags_base_address]
            location_value = location_data & flag.bit_value
            if location_value == 0:
                location_id = self.location_name_to_id[location_name.value]
                locations_to_check.append(location_id)
        for location_name, flag in memory.set_to_check_locations.items():
            location_data = self.current_memory_batch[flag.address - memory.flags_base_address]
            location_value = location_data & flag.bit_value
            if location_value > 0:
                location_id = self.location_name_to_id[location_name.value]
                locations_to_check.append(location_id)
        invasion_family_found = True
        for flag in memory.mushroom_kingdom_invasion_family:
            location_data = self.current_memory_batch[flag.address - memory.flags_base_address]
            location_value = location_data & flag.bit_value
            if location_value > 0:
                invasion_family_found = False
        if invasion_family_found:
            location_id = self.location_name_to_id[LocationNames.MUSHROOM_KINGDOM_INVASION_FAMILY_RESCUE.value]
            locations_to_check.append(location_id)
        locations_to_check.extend(self.check_marrymore())
        locations_to_check.extend(self.check_booster_hill())
        locations_to_check.extend(self.check_mimics(ctx))
        await ctx.check_locations(locations_to_check)

    def check_marrymore(self) -> list[int]:
        locations_to_check = []
        suite_count = self.current_memory_batch[memory.marrymore_suite_counter - memory.flags_base_address]
        if suite_count >= self.suite_stays[0]:
            locations_to_check.append(self.location_name_to_id[LocationNames.MARRYMORE_SUITE_TOTAL_STAYS_PRIZE_1])
        if suite_count >= self.suite_stays[1]:
            locations_to_check.append(self.location_name_to_id[LocationNames.MARRYMORE_SUITE_TOTAL_STAYS_PRIZE_2])
        if suite_count >= self.suite_stays[2]:
            locations_to_check.append(self.location_name_to_id[LocationNames.MARRYMORE_SUITE_TOTAL_STAYS_PRIZE_3])
        if suite_count >= self.suite_stays[3]:
            locations_to_check.append(self.location_name_to_id[LocationNames.MARRYMORE_SUITE_TOTAL_STAYS_PRIZE_4])
        if suite_count >= self.suite_stays[4]:
            locations_to_check.append(self.location_name_to_id[LocationNames.MARRYMORE_SUITE_TOTAL_STAYS_PRIZE_5])
        if suite_count >= self.suite_stays[5]:
            locations_to_check.append(self.location_name_to_id[LocationNames.MARRYMORE_SUITE_TOTAL_STAYS_PRIZE_6])
        return locations_to_check

    def check_booster_hill(self) -> list[int]:
        locations_to_check = []
        hill_count = self.current_memory_batch[memory.booster_hill_counter - memory.flags_base_address]
        if hill_count >= 1:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_1])
        if hill_count >= 2:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_2])
        if hill_count >= 3:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_3])
        if hill_count >= 4:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_4])
        if hill_count >= 5:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_5])
        if hill_count >= 6:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_6])
        if hill_count >= 7:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_7])
        if hill_count >= 8:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_8])
        if hill_count >= 9:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_9])
        if hill_count >= 10:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_10])
        if hill_count >= 11:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_11])
        if hill_count >= 12:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_12])
        if hill_count >= 13:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_13])
        if hill_count >= 14:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_14])
        if hill_count >= 15:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_15])
        if hill_count >= 16:
            locations_to_check.append(self.location_name_to_id[LocationNames.BOOSTER_HILL_FLOWER_16])
        return locations_to_check

    def check_mimics(self, ctx: "SNIContext"):
        locations_to_check = []
        # if mimic 1 is defeated, send out location where it was located.
        if self.mimic_1_boss in ctx.checked_locations:
            locations_to_check.append(self.mimic_1_location)
        if self.mimic_2_boss in ctx.checked_locations:
            locations_to_check.append(self.mimic_2_location)
        if self.mimic_3_boss in ctx.checked_locations:
            locations_to_check.append(self.mimic_3_location)
        # if that chest is cleared, send out its reload reward.

        mimic_1_location_name = ctx.location_names.lookup_in_slot(self.mimic_1_location)
        mimic_1_flag = memory.clear_to_check_locations[mimic_1_location_name]
        mimic_2_location_name = ctx.location_names.lookup_in_slot(self.mimic_2_location)
        mimic_2_flag = memory.clear_to_check_locations[mimic_2_location_name]
        location_data = self.current_memory_batch[mimic_1_flag.address - memory.flags_base_address]
        location_value = location_data & mimic_1_flag.bit_value
        if location_value == 0:
            location_id = self.location_name_to_id[LocationNames.MIMIC_CHEST_1_RELOAD_REWARD]
            locations_to_check.append(location_id)
        location_data = self.current_memory_batch[mimic_2_flag.address - memory.flags_base_address]
        location_value = location_data & mimic_2_flag.bit_value
        if location_value == 0:
            location_id = self.location_name_to_id[LocationNames.MIMIC_CHEST_2_RELOAD_REWARD]
            locations_to_check.append(location_id)
        return locations_to_check

    def increment_items_received(self, ctx, items_received_amount, item_received):
        from SNIClient import snes_buffered_write
        new_count = items_received_amount + 1
        lower_byte = new_count % 256
        upper_byte = new_count // 256
        snes_buffered_write(ctx, memory.items_received_address, bytes([upper_byte, lower_byte]))
        item_received_name = ctx.item_names.lookup_in_slot(item_received.item)
        item_received_player = ctx.player_names[item_received.player]
        item_received_location = ctx.location_names.lookup_in_slot(item_received.location, item_received.player)
        snes_logger.info(f"Received {item_received_name} from {item_received_player} ({item_received_location}).")