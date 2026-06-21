# PoGo dex utilities

Here a lightweight Python toolkit for Pokemon GO players who want to generate optimized PVP search strings, browse a local Pokedex, and manage evolution-based search query data.

## Features

### 1. String search generator

The first utility reads the CVS export files for the Great, Ultra and Master leagues (manually extracted from PokePVP) and allow you to create search strings from a given range of top meta creatures.

For example, you can choose Great league, range from 1 (the top one) to 50 and it will return the list of pokemon numbers that fullfill the range, removing repeated ones like shadow or variants.

You can also select Great + Ultra which will return the combined monsters for each league in a single string.

### 2. Some utilities

1. Translate numbers to pokemon names
2. Translate pokemon names to numbers
3. 3 device trading optimizer

### 3. Pokedex

This tab allows you to control your pokedex for all generations. I used it to have a control of my dex in Home, so I could decide which monsters to transfer and which one to evolve.

You can generate the query string of the missing pokemons so you will not transfer them by mistake in pogo.

You can select 'Include evolutions' it will generate a second string with the monsters you need to evolve.

## Repository Contents

- `ui_runner.py` — Main Tkinter application entrypoint.
- `pvp_ranking_fetcher.py` — Load ranking CSVs, extract top Pokémon, and build search strings.
- `fetch_pokemon_data.py` — Download Pokémon species and evolution data from the PokéAPI.
- `pokedex_tab.py` — Pokedex UI tab, local state, sprite loading, and missing-query generation.
- `search_rules.py` — Helper class for building Pokémon GO search queries.
- `pokemon_data.json` — Cached Pokémon species / evolution metadata used by the app.
- `cp1500_all_overall_rankings.csv`, `cp2500_all_overall_rankings.csv`, `cp10000_all_overall_rankings.csv` — Ranking datasets for Great, Ultra, and Master leagues.
- `pokedex_state.json` — Saved UI state for the Pokedex tab.
- `backup/` — Stored Pokedex state backups and snapshots.
- `sprites/` — Sprite assets used by the Pokedex UI (fetched from a github repo which I cannot find anymore)

## Prerequisites

- Python 3.10 or later.
- `tkinter` (standard Python GUI library).
- `requests` library.

## Setup

1. Clone the repository:

```bash
git clone https://github.com/<your-username>/pokesearch.git
cd pokesearch
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Run the app

```bash
python ui_runner.py
```

This opens the Pokémon GO PVP Search Generator UI.

### Generate search strings

1. Choose a league: `great`, `ultra`, `master`, `great+ultra`, or `all`.
2. Set the top ranking range.
3. Optionally toggle `Search by Names` to generate `+Name` search terms.
4. Add any custom suffix filters manually.
5. Click `Generate Search String` and copy the final output.

### Refresh Pokémon metadata

If you need updated species and evolution information, run:

```bash
python fetch_pokemon_data.py
```

This regenerates `pokemon_data.json` using data from the PokéAPI.

## Use Cases

- Quickly generate optimized Pokémon GO search strings from your local ranking meta.
- Build combined top lists across leagues while avoiding duplicate evolutions.
- Convert between Pokédex numbers and Pokémon names.
- Explore a local Pokémon collection with generation filters and sprite-based browsing.
- Generate missing-query strings based on collection progress.

## Notes

- `pokemon_data.json` is required for search generation and name translation.
- The app depends on the league CSV files in the repository root.
- If `tkinter` is not installed, install it via your OS package manager or use a Python distribution that includes it.

## Project Configuration

- `requirements.txt` — Python library dependencies.
- `.gitignore` — Ignored files and folders for Git.
- `LICENSE` — MIT license.
- `pyproject.toml` — Basic project metadata.

## Contribution

Contributions are welcome. As you can see it's really home made but it has been extremely useful for me during all this years. Please open issues or pull requests for any improvement or fix

## License

This project is released under the MIT License. See `LICENSE` for details.

## Trademark and Affiliation Disclaimer

This project is an independent utility and is not affiliated with, endorsed by, or sponsored by Niantic, The Pokémon Company, Nintendo, or any of their brands.

No claim is made to Pokémon or Nintendo trademarks, copyrights, or licenses. All Pokémon names, trademarks, and copyrighted materials remain the property of their respective owners.
