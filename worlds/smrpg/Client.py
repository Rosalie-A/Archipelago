from typing import TYPE_CHECKING

from worlds.AutoSNIClient import SNIClient
from .data import memory

if TYPE_CHECKING:
    from SNIClient import SNIContext


class SMRPGClient(SNIClient):
    game: str = "Super Mario RPG"
    patch_suffix = ".apsmrpg"

    def __init__(self):
        super()
        self.location_name_to_id = None

    async def validate_rom(self, ctx: "SNIContext") -> bool:
        from SNIClient import snes_read

        rom_name: bytes = await snes_read(ctx, memory.rom_name_location, 20)
        if rom_name is None or rom_name[:5] != b"SMRPG":
            return False

        ctx.game = self.game
        ctx.items_handling = 0b111
        ctx.rom = rom_name

        return True

    async def game_watcher(self, ctx: "SNIContext"):
        from SNIClient import snes_buffered_write, snes_flush_writes, snes_read
        if ctx.server is None or ctx.slot is None:
            # not successfully connected to a multiworld server, cannot process the game sending items
            return
        if await self.connection_check(ctx) == False:
            return
        await self.check_locations(ctx)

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

        # Caching of useful information.
        if self.location_name_to_id is None:
            from . import SMRPGWorld
            self.location_name_to_id = SMRPGWorld.location_name_to_id

        return True

    async def check_locations(self, ctx: "SNIContext"):
        from SNIClient import snes_read
        # brute force for now, optimization later
        for location_name, flag in memory.clear_to_check_locations.items():
            location_data = await snes_read(ctx, flag.address, 1)
            if location_data is None:
                return
            location_value = location_data[0] & flag.bit_value
            if location_value == 0:
                location_id = self.location_name_to_id[location_name.value]
                if location_id not in ctx.locations_checked:
                    ctx.locations_checked.add(location_id)
                    await ctx.send_msgs([{"cmd": 'LocationChecks', "locations": [location_id]}])
        for location_name, flag in memory.set_to_check_locations.items():
            location_data = await snes_read(ctx, flag.address, 1)
            if location_data is None:
                return
            location_value = location_data[0] & flag.bit_value
            if location_value > 0:
                location_id = self.location_name_to_id[location_name.value]
                if location_id not in ctx.locations_checked:
                    ctx.locations_checked.add(location_id)
                    await ctx.send_msgs([{"cmd": 'LocationChecks', "locations": [location_id]}])