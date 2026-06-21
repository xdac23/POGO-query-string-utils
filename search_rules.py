class PokemonSearchRules:
    """
    A class to define and manage Pokémon GO search rules.
    This class provides methods to generate search strings based on Pokémon GO's filtering system.
    """

    def __init__(self):
        self.query_parts = []

    def add_name(self, name):
        """Add a Pokémon name to the search query."""
        self.query_parts.append(name)

    def add_type(self, pokemon_type):
        """Add a Pokémon type to the search query."""
        self.query_parts.append(f"@{pokemon_type}")

    def add_cp_range(self, min_cp=None, max_cp=None):
        """Add a CP range to the search query."""
        if min_cp and max_cp:
            self.query_parts.append(f"cp{min_cp}-{max_cp}")
        elif min_cp:
            self.query_parts.append(f"cp{min_cp}-")
        elif max_cp:
            self.query_parts.append(f"cp-{max_cp}")

    def add_hp_range(self, min_hp=None, max_hp=None):
        """Add an HP range to the search query."""
        if min_hp and max_hp:
            self.query_parts.append(f"hp{min_hp}-{max_hp}")
        elif min_hp:
            self.query_parts.append(f"hp{min_hp}-")
        elif max_hp:
            self.query_parts.append(f"hp-{max_hp}")

    def add_shiny(self):
        """Add the shiny filter to the search query."""
        self.query_parts.append("shiny")

    def add_gender(self, gender):
        """Add a gender filter to the search query."""
        if gender.lower() in ["male", "female"]:
            self.query_parts.append(gender.lower())

    def add_region(self, region):
        """Add a region filter to the search query."""
        self.query_parts.append(f"region{region.lower()}")

    def add_move(self, move):
        """Add a move filter to the search query."""
        self.query_parts.append(f"@{move}")

    def add_appraisal(self, stars):
        """Add an appraisal filter to the search query."""
        if stars in ["0*", "1*", "2*", "3*", "4*"]:
            self.query_parts.append(stars)

    def exclude(self, term):
        """Exclude a term from the search query."""
        self.query_parts.append(f"!{term}")

    def combine_and(self, *terms):
        """Combine multiple terms with AND logic."""
        self.query_parts.append("&".join(terms))

    def combine_or(self, *terms):
        """Combine multiple terms with OR logic."""
        self.query_parts.append(",".join(terms))

    def generate_query(self):
        """Generate the final search query string."""
        return " ".join(self.query_parts)

# Example usage:
# rules = PokemonSearchRules()
# rules.add_name("Pikachu")
# rules.add_type("electric")
# rules.add_cp_range(300, 500)
# rules.add_shiny()
# print(rules.generate_query())  # Output: Pikachu @electric cp300-500 shiny