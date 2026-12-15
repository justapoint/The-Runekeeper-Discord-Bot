# Lists those filenames and does nothing at runtime, because the folder is kept so the old picture names are not lost, even though no command reads them yet.

# Spare picture names. No command loads this folder yet.
# What to do: nothing, unless you later write a boss feature that opens these files.
# Why the names are listed: so the folder stays in the project and you can see which pictures belonged here.
# Why it is safe to leave empty: main.py does not load a boss cog, so these files are never requested.

FILES = {
    "boss_default.png": "",
    "basilisk_gaze.png": "",
    "cerberus_threshold.png": "",
    "dark_dragon.png": "",
    "golem_bastion.png": "",
    "hydra_swamps.png": "",
    "kraken_abyss.png": "",
    "lich_cursed.png": "",
    "phoenix_eternity.png": "",
    "sphinx_riddles.png": "",
    "titan_destruction.png": "",
}
