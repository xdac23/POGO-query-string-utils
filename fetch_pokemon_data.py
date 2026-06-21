import requests
import json

def fetch_all_pokemon_data(output_file="pokemon_data.json"):
    """
    Fetch all Pokémon species data and their evolution chains from the PokéAPI,
    and save it to a local JSON file for faster access.

    :param output_file: The name of the file to save the data.
    """
    all_pokemon_data = {}
    evolution_chain_cache = {}
    species_url = "https://pokeapi.co/api/v2/pokemon-species/"

    # Fetch all Pokémon species
    next_url = species_url
    while next_url:
        response = requests.get(next_url)
        if response.status_code != 200:
            print(f"Failed to fetch data from {next_url}")
            break

        data = response.json()
        for species in data["results"]:
            dex_number = species["url"].split("/")[-2]
            all_pokemon_data[dex_number] = {
                "name": species["name"],
                "evolution_chain": None,
                "evolution_path": None,
            }

            # Fetch evolution chain
            species_response = requests.get(species["url"])
            if species_response.status_code == 200:
                species_data = species_response.json()
                evolution_chain_url = species_data["evolution_chain"]["url"]
                if evolution_chain_url not in evolution_chain_cache:
                    evolution_response = requests.get(evolution_chain_url)
                    if evolution_response.status_code == 200:
                        evolution_data = evolution_response.json()
                        evolution_chain_cache[evolution_chain_url] = extract_evolution_data(evolution_data["chain"])

                cached_chain_data = evolution_chain_cache.get(evolution_chain_url)
                if cached_chain_data:
                    all_pokemon_data[dex_number]["evolution_chain"] = cached_chain_data["chain"]
                    all_pokemon_data[dex_number]["evolution_path"] = cached_chain_data["paths"].get(species["name"])

        next_url = data["next"]

    # Save to file
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_pokemon_data, f, indent=4)

    print(f"All Pokémon data saved to {output_file}")

def extract_evolution_data(chain, current_path=None, collected_chain=None, paths_by_name=None):
    """
    Recursively extract a flattened evolution chain and the exact path for each species.

    :param chain: The evolution chain data.
    :param current_path: The path accumulated up to the current species.
    :param collected_chain: The flattened chain accumulator.
    :param paths_by_name: Mapping of species name to exact predecessor path.
    :return: A dictionary with the flattened chain and exact per-species paths.
    """
    if current_path is None:
        current_path = []
    if collected_chain is None:
        collected_chain = []
    if paths_by_name is None:
        paths_by_name = {}

    species_name = chain["species"]["name"]
    next_path = current_path + [species_name]

    if species_name not in collected_chain:
        collected_chain.append(species_name)

    paths_by_name[species_name] = next_path

    for evolution in chain.get("evolves_to", []):
        extract_evolution_data(evolution, next_path, collected_chain, paths_by_name)

    return {
        "chain": collected_chain,
        "paths": paths_by_name,
    }

if __name__ == "__main__":
    fetch_all_pokemon_data()