import csv
import json

class PVPRankingFetcher:
    """
    A class to fetch and process Pokémon GO PVP rankings from CSV files.
    This class supports generating search strings for Great, Ultra, and Master leagues.
    """

    LEAGUE_FILES = {
        "great": "cp1500_all_overall_rankings.csv",
        "ultra": "cp2500_all_overall_rankings.csv",
        "master": "cp10000_all_overall_rankings.csv"
    }

    def __init__(self, evolution_data_file="pokemon_data.json"):
        self.leagues = self.LEAGUE_FILES  # Add leagues attribute for compatibility with the UI

        # Load evolution data from the local JSON file
        with open(evolution_data_file, "r", encoding="utf-8") as f:
            self.evolution_data = json.load(f)

    def get_top_pokemon(self, league, top_end=10, start=1):
        """
        Get the top Pokémon for a specific league from the CSV file, within a specified range.

        :param league: The league name (great, ultra, master).
        :param top_end: The upper limit of the top Pokémon to retrieve.
        :param start: The starting rank for the top Pokémon.
        :return: A list of dictionaries containing the top Pokémon data.
        """
        if league not in self.LEAGUE_FILES:
            raise ValueError(f"Invalid league: {league}. Choose from {list(self.LEAGUE_FILES.keys())}.")

        file_path = self.LEAGUE_FILES[league]
        top_pokemon = []
        seen_pokemon = set()
        current_rank = 0

        with open(file_path, "r", newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                current_rank += 1

                if current_rank < start:
                    continue

                base_name = row['Pokemon'].split(' (')[0]

                if base_name not in seen_pokemon:
                    seen_pokemon.add(base_name)
                    top_pokemon.append(row)

                if len(top_pokemon) == (top_end - start + 1):
                    break

        # Extend the range if duplicates were skipped
        while len(top_pokemon) < (top_end - start + 1):
            try:
                row = next(reader)
                base_name = row['Pokemon'].split(' (')[0]

                if base_name not in seen_pokemon:
                    seen_pokemon.add(base_name)
                    top_pokemon.append(row)
            except StopIteration:
                break

        return top_pokemon

    def generate_search_string(self, league, top_n=10, by_names=False):
        """
        Generate a search string for the top N Pokémon in a specific league.

        :param league: The league name (great, ultra, master).
        :param top_n: The number of top Pokémon to include in the search string.
        :param by_names: Whether to generate the search string by names (with + prefix).
        :return: A search string for the top Pokémon.
        """
        top_pokemon = self.get_top_pokemon(league, top_n)
        search_terms = []
        seen_pokemon = set()

        for pokemon in top_pokemon:
            # Extract the base name (remove variants like "(Shadow)")
            base_name = pokemon['Pokemon'].split(' (')[0]

            if base_name not in seen_pokemon:
                seen_pokemon.add(base_name)
                dex_number = pokemon['Dex']

                if dex_number in self.evolution_data:
                    evolution_chain = self.evolution_data[dex_number]["evolution_chain"]

                    if by_names:
                        # Use names with + prefix
                        search_terms.append(f"+{self.evolution_data[dex_number]['name']}")
                    else:
                        # Use evolution chain numbers
                        chain_numbers = [str(self.get_dex_number(name)) for name in evolution_chain]
                        search_terms.extend(chain_numbers)

        if by_names:
            return ",".join(search_terms)
        else:
            return ",".join(search_terms)

    def generate_search_string_from_list(self, pokemon_list, by_names=False):
        """
        Generate a search string from a list of Pokémon.

        :param pokemon_list: A list of Pokémon dictionaries.
        :param by_names: Whether to generate the search string by names (with + prefix).
        :return: A search string for the Pokémon list.
        """
        search_terms = []
        seen_dex_numbers = set()  # Track actual dex numbers already emitted to prevent chain overlaps

        for pokemon in pokemon_list:
            dex_number = pokemon['Dex']

            if dex_number not in self.evolution_data:
                continue

            evolution_chain = self.evolution_data[dex_number]["evolution_chain"]

            # Get all dex numbers in this chain
            chain_numbers = [str(self.get_dex_number(name)) for name in evolution_chain]

            # Skip entirely if any member of this chain was already added
            if any(n in seen_dex_numbers for n in chain_numbers):
                continue

            if by_names:
                search_terms.append(f"+{self.evolution_data[dex_number]['name']}")
            else:
                search_terms.extend(chain_numbers)

            for n in chain_numbers:
                seen_dex_numbers.add(n)

        return ",".join(search_terms)

    def get_dex_number(self, name):
        """
        Retrieve the Pokédex number for a Pokémon name from the evolution data.

        :param name: The name of the Pokémon.
        :return: The Pokédex number as a string.
        """
        for dex, data in self.evolution_data.items():
            if data["name"] == name:
                return dex
        return "0"  # Return 0 if the name is not found

# Example usage:
# fetcher = PVPRankingFetcher()
# default_search_string = fetcher.generate_search_string("ultra", top_n=10)
# name_search_string = fetcher.generate_search_string("ultra", top_n=10, by_names=True)
# print(default_search_string)  # Output: A comma-separated list of evolution chain numbers without duplicates
# print(name_search_string)  # Output: A comma-separated list of names prefixed with +