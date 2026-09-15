from SNIClient import SNIContext
from worlds.AutoSNIClient import SNIClient
from .data import memory


class SMRPGClient(SNIClient):
    game: str = "Super Mario RPG"
    patch_suffix = ".apsmrpg"

    async def validate_rom(self, ctx: SNIContext) -> bool:
        from SNIClient import snes_read

        rom_name: bytes = await snes_read(ctx, memory.rom_name_location, 20)
        if rom_name is None or rom_name[:5] != b"SMRPG":
            return False

        ctx.game = self.game
        ctx.items_handling = 0b111
        ctx.rom = rom_name

        return True