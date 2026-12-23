from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .Options import SMRPGOptions
    from . import SMRPGWorld

B64_TABLE: str = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

def sanitize_flag_list(flags):
    return [flag for flag in flags if flag != ""]

def get_flagstring(options: "SMRPGOptions", world: "SMRPGWorld"):
    return (f"{get_recruitment_flags(options, world)} "
            f"{get_equip_flags(options)} "
            f"{get_stats_spells_flags(options)} "
            f"{get_star_piece_flags(options)} "
            f"{get_item_shuffle_flags(options)} "
            f"{get_item_location_flags(options)} "
            f"{get_behavior_category(options)} "
            f"{get_area_flags(options)} "
            f"{get_other_flags(options)} "
            f"{get_puzzle_flags(options)} "
            f"{get_shops_flags(options)} "
            f"{get_boss_flags(options)} "
            f"{get_enemy_flags(options)} "
            f"{get_boss_cheese_flags(options)} "
            f"{get_experience_flags(options)} ")

def get_recruitment_flags(options: "SMRPGOptions", world: "SMRPGWorld"):
    shuffle_characters = f"rchars"
    max_characters = f"max:{options.max_characters.value}"
    allow_ally_switching = "allyswap"
    character_values = {
        "Bowser": 1,
        "Geno": 2,
        "Mallow": 4,
        "Mario": 8,
        "Toadstool": 16
    }
    character_value = 0
    for character in world.available_characters:
        character_value += character_values[character]
    character_code = B64_TABLE[character_value]
    available_characters = f"avail_chars:{character_code}"
    starting_character_ids = {
        "Bowser": 0,
        "Geno": 1,
        "Mallow": 2,
        "Mario": 3,
        "Toadstool": 9
    }
    starting_character_list = []
    for character in world.starting_characters:
        starting_character_list.append(str(starting_character_ids[character]))
    starting_characters = f"{':'.join(starting_character_list)}"
    party_list = [
        shuffle_characters, max_characters, allow_ally_switching,
        available_characters, starting_characters
    ]
    party_list = sanitize_flag_list(party_list)
    party_string = "|".join(party_list)
    return f"P({party_string})"

def get_equip_flags(options: "SMRPGOptions"):
    equipment_permissions_list = [
        "vanilla", "vanilla_accessories_all",
        "random", "random_accessories_all", "equip_all"
    ]
    equipment_permissions = equipment_permissions_list[options.equipment_permissions.value]
    equipment_permissions = f"perms:{equipment_permissions}"
    equipment_properties_list = ["vanilla", "some", "random"]
    equipment_properties = equipment_properties_list[options.equipment_properties.value]
    equipment_properties = f"props:{equipment_properties}"
    safety_checks = "unsafe" if options.ignore_namesake_properties else ""
    star_piece_hints = "hints" if options.star_piece_hints else ""
    flags_list = [equipment_permissions, equipment_properties, safety_checks, star_piece_hints]
    flags_list = sanitize_flag_list(flags_list)
    return f"X({"|".join(flags_list)})"

def get_stats_spells_flags(options: "SMRPGOptions"):
    exp_multiplier_list = ["vanilla", "double", "triple"]
    exp_multiplier = exp_multiplier_list[options.exp_multiplier.value]
    exp_multiplier = f"exp:{exp_multiplier}"
    stats = "stats" if options.randomize_character_stats else ""
    spells = "charspells" if options.randomize_spell_stats else ""
    spell_stats = "spellstats" if options.randomize_spell_stats else ""
    infuse = "infuse" if options.infuse_elements else ""
    uncap = "uncap" if options.uncap_super_jumps else ""
    uncap_fp = "uncapfp" if options.uncap_max_fp else ""
    flags_list = [exp_multiplier, stats, spells, spell_stats, infuse, uncap, uncap_fp]
    flags_list = sanitize_flag_list(flags_list)
    return f"C({'|'.join(flags_list)})"

def get_star_piece_flags(options: "SMRPGOptions"):
    total_star_pieces = f"total_sp:{options.total_star_pieces.value}"
    return f"X(rstars|{total_star_pieces})"

def get_item_shuffle_flags(options: "SMRPGOptions"):
    shuffle_items = "ritems"
    item_quality_list = ["original_pool", "completely_random", "mostly_random", "completely_empty"]
    item_quality = f"itemqual:{item_quality_list[options.item_pool_quality.value]}"
    exp_stars = "xpstars" if options.exp_stars_anywhere else ""
    hill_flowers = "hill" if options.shuffle_booster_hill_flowers else ""
    mimics = "mimics" if options.mimics_anywhere else ""
    slots = "slots" if options.slots_anywhere else ""
    beetlemania = "beetle" if options.shuffle_beetlemania else ""
    kamek = "kamek" if options.shuffle_magikoopa_chest else ""
    wedding = "marry" if options.shuffle_wedding_gear else ""
    doll = "doll" if options.shuffle_mario_doll else ""
    cookies = "cookies" if options.shuffle_cookies else ""
    fireworks_list = ["vanilla", "shuffle_one", "progressive"]
    fireworks = f"fireworks:{fireworks_list[options.fireworks_trade_sequence.value]}"
    flags_list = [
        shuffle_items, item_quality, exp_stars,
        hill_flowers, mimics, slots, beetlemania,
        kamek, wedding, doll, cookies, fireworks
    ]
    flags_list = sanitize_flag_list(flags_list)
    return f"T({'|'.join(flags_list)})"

def get_item_location_flags(options: "SMRPGOptions"):
    keys = "keys_anywhere"
    stars_anywhere = "stars_anywhere" if options.star_pieces_anywhere else ""
    spells_anywhere = "spells_anywhere" if options.spells_anywhere else ""
    move_flags = "move_flags" if options.invisible_flags_anywhere else ""
    remake = "postgame" if options.enable_remake_content else ""
    flags_list = [keys, stars_anywhere, spells_anywhere, move_flags, remake]
    flags_list = sanitize_flag_list(flags_list)
    return f"L({"|".join(flags_list)})"

def get_behavior_category(options: "SMRPGOptions"):
    replace = "replace" if options.replace_worst_items else ""
    fake = "fake" if options.randomize_poison_mushroom_effect else ""
    exp_list = ["vanilla", "stars", "bosses", "none"]
    exp = f"xpstar:{exp_list[options.exp_multiplier.value]}"
    lotw = f"gg:{options.look_the_other_way_threshold.value}"
    kg_1 = f"kg:{options.knife_guy_threshold.value}"
    kg_2 = f"kg2:{options.knife_guy_fixed_prize_threshold.value}"
    s_1 = f"s1:{options.suite_prize_1_threshold.value}"
    s_2 = f"s2:{options.suite_prize_2_threshold.value}"
    s_3 = f"s3:{options.suite_prize_3_threshold.value}"
    s_4 = f"s4:{options.suite_prize_4_threshold.value}"
    s_5 = f"s5:{options.suite_prize_5_threshold.value}"
    s_6 = f"s6:{options.suite_prize_6_threshold.value}"
    sj_1 = f"sj1:{options.super_jump_prize_1_threshold.value}"
    sj_2 = f"sj2:{options.super_jump_prize_2_threshold.value}"
    fix_kg = "fix_kg" if options.fix_knife_guy else ""
    flags_list = [replace, fake, exp, lotw, kg_1, kg_2, s_1, s_2, s_3, s_4, s_5, s_6, sj_1, sj_2, fix_kg]
    flags_list = sanitize_flag_list(flags_list)
    return f"I({"|".join(flags_list)})"

def get_area_flags(options: "SMRPGOptions"):
    bandits_list = ["mallow", "mushroom_way", "hammer_bro", "open"]
    bandits = bandits_list[options.bandits_way_gate.value]
    bandits = f"bw:{bandits}"
    kero_list = ["mallow", "mack", "kingdom", "rfc", "open"]
    kero = kero_list[options.kero_sewers_gate.value]
    kero = f"ks:{kero}"
    forest_list = ["pie", "open"]
    forest = forest_list[options.forest_maze_gate.value]
    forest = f"fm:{forest}"
    vault_list = ["geno", "forest", "bowyer", "open"]
    vault = vault_list[options.pipe_vault_gate.value]
    vault = f"pv:{vault}"
    moleville_list = ["geno", "forest", "bowyer", "boshi", "open"]
    moleville = moleville_list[options.moleville_gate.value]
    moleville = f"me:{moleville}"
    tower_list = ["mario", "mallow", "geno", "bowser", "toadstool", "mines", "punchinello", "open"]
    tower = tower_list[options.booster_tower_gate.value]
    tower = f"bt:{tower}"
    hill_list = ["tower", "kggg", "open"]
    hill = hill_list[options.booster_hill_gate.value]
    hill = f"bh:{hill}"
    marrymore_list = ["hill", "tower", "kggg", "open"]
    marrymore = marrymore_list[options.marrymore_gate.value]
    marrymore = f"mm:{marrymore}"
    sea_list = ["toadstool", "star_4", "bundt", "marrymore", "open"]
    sea = sea_list[options.sea_gate.value]
    sea = f"sea:{sea}"
    lands_end_list = ["star_5", "elder", "yaridovich", "seaside", "open"]
    lands_end = lands_end_list[options.lands_end_gate.value]
    lands_end = f"land:{lands_end}"
    temple_list = ["key", "open"]
    temple = temple_list[options.belome_temple_gate.value]
    temple = f"tmpl:{temple}"
    monstro_list = ["lands_end", "belome_2", "open"]
    monstro = monstro_list[options.monstro_town_gate.value]
    monstro = f"mt:{monstro}"
    nimbus_list = ["valley", "megasmilax", "paint", "open"]
    nimbus = nimbus_list[options.nimbus_land_gate.value]
    nimbus = f"nl:{nimbus}"
    volcano_list = ["nimbus", "valentina", "open"]
    volcano = volcano_list[options.barrel_volcano_gate.value]
    volcano = f"bv:{volcano}"
    keep_list = ["star_6", "volcano", "axem", "open"]
    keep = keep_list[options.bowsers_keep_gate.value]
    keep = f"bk:{keep}"
    factory_list = ["open", "keep", "star_6", "exor"]
    factory = factory_list[options.factory_gate.value]
    factory = f"wf:{factory}"
    flags_list = [
        bandits, kero, forest, vault, moleville, tower, hill, marrymore, sea,
        lands_end, temple, monstro, nimbus, volcano, keep, factory
    ]
    flags_list = sanitize_flag_list(flags_list)
    return f"A({"|".join(flags_list)})"

def get_other_flags(options: "SMRPGOptions"):
    yarid_list = ["ship", "johnny", "open"]
    yarid = yarid_list[options.yaridovich_gate.value]
    yarid = f"seaside:{yarid}"
    win_list = ["factory", "smithy", "stars", "sealed"]
    win = win_list[options.win_condition.value]
    win = f"objective:{win}"
    required = f"endgame:{options.star_pieces_required.value}"
    doors = f"doorcount:{options.bowser_door_requirements.value}"
    logic_list = ["normal", "med", "hard"]
    logic = logic_list[options.progression_logic_difficulty.value]
    logic = f"proglogic:{logic}"
    casino = "cwarp" if options.casino_warp else ""
    bucket = "bwarp" if options.bucket_warp else ""
    fast = "fasttravel" if options.fast_travel else ""
    cart = "skipcart" if options.skip_minecart else ""
    ants = "skipant" if options.skip_shoguns else ""
    fears = "skip_musty" if options.skip_musty_fears_sequence else ""
    flags_list = [yarid, win, required, doors, logic, casino, bucket, fast, cart, ants, fears]
    flags_list = sanitize_flag_list(flags_list)
    return f"O({"|".join(flags_list)})"

def get_puzzle_flags(options: "SMRPGOptions"):
    solitaire = "ball" if options.shuffle_ball_solitaire else ""
    magic = "button" if options.shuffle_magic_buttons else ""
    quiz = "quiz" if options.shuffle_quiz_questions else ""
    ext = "quizext" if options.include_non_smrpg_questions else ""
    songs = "melody" if options.randomize_tadpole_pond_song else ""
    password = "pwd" if options.randomize_sunken_ship_password else ""
    barrels = "redbarrels" if options.booster_hill_red_barrels else ""
    shuffle = "doorshuffle" if options.bowser_door_shuffle else ""
    rng = "rng" if options.better_event_rng else ""
    flags_list = [solitaire, magic, quiz, ext, songs, password, barrels, shuffle, rng]
    flags_list = sanitize_flag_list(flags_list)
    return f"G({"|".join(flags_list)})"

def get_shops_flags(options: "SMRPGOptions"):
    shops = "rshops" if options.shuffle_shops else ""
    quality_list = ["original", "completely_random", "mostly_random", "all", "empty"]
    quality = f"shopqual:{quality_list[options.shop_quality.value]}"
    bias = "biasshops" if options.bias_shop_shuffle else ""
    pick_me_up_list = ["default", "early", "none"]
    pick_me_up = f"pickmeups:{pick_me_up_list[options.pick_me_ups]}"
    show = "showperms" if options.show_equips else ""
    free = "free" if options.free_shops else ""
    flags_list = [shops, quality, bias, pick_me_up, show, free]
    flags_list = sanitize_flag_list(flags_list)
    return f"S({"|".join(flags_list)})"

def get_boss_flags(options: "SMRPGOptions"):
    shuffle = "rboss" if options.boss_shuffle.value else ""
    stats_list = ["vanilla", "match", "random", "godmode"]
    stats = f"bossscale:{stats_list[options.boss_scale_options.value]}"
    heal_list = ["all", "vanilla", "none"]
    heal = f"noheal:{heal_list[options.post_boss_auto_heal.value]}"
    sprites = "allsprites" if options.keep_mini_boss_sprites_intact else ""
    diff = "diff" if options.differentiate_repeated_bosses else ""
    flags_list = [shuffle, stats, heal, sprites, diff]
    flags_list = sanitize_flag_list(flags_list)
    return f"B({"|".join(flags_list)})"

def get_enemy_flags(options: "SMRPGOptions"):
    stats_list = ["disabled", "numbers_only", "full_random"]
    stats = f"enemystats:{stats_list[options.randomize_enemy_stats.value]}"
    drops = "drops" if options.randomize_enemy_drops else ""
    formations = "formations" if options.randomize_enemy_formations else ""
    attacks = "attacks" if options.randomize_enemy_attack_stats else ""
    spells = "enemyspells" if options.randomize_enemy_spells else ""
    reg_exp = "noregexp" if options.no_regular_enemy_exp else ""
    boss_exp = "nobossexp" if options.no_boss_exp else ""
    flags_list = [stats, drops, formations, attacks, spells, reg_exp, boss_exp]
    flags_list = sanitize_flag_list(flags_list)
    return f"E({"|".join(flags_list)})"

def get_boss_cheese_flags(options: "SMRPGOptions"):
    skips = "skips" if options.skip_boss_fights else ""
    whirl = "nowhirl" if options.no_geno_whirl_exor else ""
    magikoopa = "nobigbang" if options.fix_magikoopa else ""
    ohko = "noko" if options.no_ohko_boss_allies else ""
    punchinello_list = ["percent_0", "percent_25", "percent_50", "percent_75", "percent_100"]
    punchinello = f"p2bobomb:{punchinello_list[options.punchinello_2_bobomb_difficulty.value]}"
    inv = "fixinv" if options.fix_invincibility else ""
    see_ya = "seeya" if options.start_with_see_ya else ""
    flags_list = [skips, whirl, magikoopa, punchinello, inv, ohko, see_ya]
    flags_list = sanitize_flag_list(flags_list)
    return f"F({"|".join(flags_list)})"

def get_experience_flags(options: "SMRPGOptions"):
    flashes = "noflashes" if options.remove_flashes else ""
    hold = "holdb" if options.hold_b_to_advance_text else ""
    abxy = "abxy" if options.japanese_abxy_buttons else ""
    mario_list = [
        "default", "jumpman", "firemario", "luigi", "fireluigi", "wario", "waluigi",
        "builder", "megaman", "grey", "zombie", "sponge", "pretzel", "marlon", "granddad"
        "blue2", "kris"
    ]
    mario = f"mariopalette:{mario_list[options.mario_palette.value]}"
    mallow_list = [
        "default", "mokura", "frog", "palom", "porom", "cloud", "stormy", "light", "water",
        "red", "mint", "demon", "raincloud", "lancer"
    ]
    mallow = f"mallowpalette:{mallow_list[options.mallow_palette.value]}"
    geno_list = [
        "default", "pink", "magikoopa", "magikoopared", "link", "vlador", "light", "purple",
        "grey", "green", "dark", "ralsei"
    ]
    geno = f"genopalette:{geno_list[options.geno_palette.value]}"
    bowser_list = [
        "default", "drybone", "culex", "wabowser", "red", "dark", "kronk", "zeccet", "blue",
        "sking", "susie"
    ]
    bowser = f"bowserpalette:{bowser_list[options.bowser_palette.value]}"
    toadstool_list = [
        "default", "daisy", "pauline", "rosalina", "palutena", "kumatora", "tia", "kairi",
        "leena", "emeralda", "miku", "jasmine", "kotori", "zombie", "blood", "demon",
        "red", "green", "blue", "black", "indigo", "shadowq", "noelle"
    ]
    toadstool = f"toadstoolpalette:{toadstool_list[options.toadstool_palette.value]}"
    starter = "protag" if options.play_as_lead_character else ""
    names = "names" if options.change_names_to_match_palettes else ""
    remake = "remake" if options.use_remake_names else ""
    canon = "canon" if options.use_canon_names else ""
    peach = "peach" if options.rename_toadstool_to_peach else ""
    flags_list = [
        flashes, hold, abxy, mario, mallow, geno, bowser, toadstool, starter,
        names, remake, canon, peach
    ]
    flags_list = sanitize_flag_list(flags_list)
    return f"R({"|".join(flags_list)})"

