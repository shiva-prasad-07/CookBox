import json
import os

# --- 1. CONFIGURATION AND DATA FILE ---
# Define the file where recipes will be stored (Permanent Storage)
DATA_FILE = 'cookbox_recipes.json'

# --- 2. RECIPE CLASS ---
class Recipe:
    """Represents a single culinary recipe."""
    def __init__(self, name, ingredients, instructions, category="General"):
        self.name = name.strip()
        self.ingredients = [item.strip() for item in ingredients.split(',')]
        self.instructions = instructions.strip()
        self.category = category.strip()

    def to_dict(self):
        """Converts the recipe object to a dictionary for saving to JSON."""
        return {
            'name': self.name,
            'ingredients': self.ingredients,
            'instructions': self.instructions,
            'category': self.category
        }

    @classmethod
    def from_dict(cls, data):
        """Creates a Recipe object from a dictionary loaded from JSON."""
        # Convert the list of ingredients back to a single string for consistency in data handling
        ingredients_str = ", ".join(data['ingredients'])
        return cls(
            name=data['name'],
            ingredients=ingredients_str,
            instructions=data['instructions'],
            category=data['category']
        )

    def __str__(self):
        """A user-friendly string representation of the recipe."""
        return f"\n--- {self.name.upper()} ---\n" \
               f"Category: {self.category}\n" \
               f"Ingredients: {', '.join(self.ingredients)}\n" \
               f"Instructions: {self.instructions}\n"

# --- 3. COOKBOX MANAGER CLASS (Core Features Implementation) ---
class CookBox:
    """Manages the collection of recipes and implements all core features."""
    def __init__(self):
        self.recipes = []
        self._load_recipes()

    # --- Permanent Storage (Internal Methods) ---
    def _load_recipes(self):
        """Loads recipes from the JSON file."""
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r') as f:
                try:
                    data = json.load(f)
                    self.recipes = [Recipe.from_dict(d) for d in data]
                    print(f"Successfully loaded {len(self.recipes)} recipes.")
                except json.JSONDecodeError:
                    print("Data file is corrupt or empty. Starting with an empty collection.")
                    self.recipes = []
        else:
            print("No existing recipe file found. Starting a new collection.")

    def _save_recipes(self):
        """Saves all current recipes to the JSON file."""
        data = [r.to_dict() for r in self.recipes]
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        print("Recipes saved permanently.")

    # --- Core Feature 1: Add New Recipes ---
    def add_new_recipe(self, recipe):
        """Adds a Recipe object to the collection and saves it."""
        self.recipes.append(recipe)
        self._save_recipes()
        print(f"Recipe '{recipe.name}' added and saved.")

    # --- Core Feature 2: View All Recipes ---
    def view_all_recipes(self):
        """Displays all stored recipes."""
        if not self.recipes:
            print("\nCookBox is empty. Please add a new recipe!")
            return

        print(f"\n===== All {len(self.recipes)} Recipes in CookBox =====")
        for i, recipe in enumerate(self.recipes):
            print(f"[{i+1}] {recipe.name} (Category: {recipe.category})")
        print("========================================\n")
        return self.recipes

    # --- Core Feature 3: Smart Search ---
    def smart_search(self, search_term):
        """
        Searches recipes by name (exact) or by ingredient (partial).
        The search is case-insensitive.
        """
        search_term = search_term.lower()
        results = []

        for recipe in self.recipes:
            # Search by Recipe Name
            if search_term in recipe.name.lower():
                results.append(recipe)
                continue # Skip checking ingredients if name matches

            # Search by Ingredient
            for ingredient in recipe.ingredients:
                if search_term in ingredient.lower():
                    results.append(recipe)
                    break # Stop checking ingredients for this recipe once a match is found

        if not results:
            print(f"\nNo recipes found matching '{search_term}'.")
            return

        print(f"\n===== Search Results for '{search_term}' ({len(results)} found) =====")
        for recipe in results:
            print(recipe)
        print("========================================\n")
        return results

# --- 4. INTUITIVE INTERFACE (The Main Program Loop) ---
def main():
    """The main user interface loop for the CookBox application."""
    cookbox = CookBox()

    while True:
        print("\n===== CookBox Menu =====")
        print("1. Add New Recipe")
        print("2. View All Recipes")
        print("3. Smart Search")
        print("4. Exit and Save")
        print("=========================")

        choice = input("Enter your choice (1-4): ")

        if choice == '1':
            print("\n--- ADD NEW RECIPE ---")
            name = input("Enter Recipe Name: ")
            ingredients = input("Enter Ingredients (comma-separated, e.g., 'flour, eggs, sugar'): ")
            instructions = input("Enter Instructions: ")
            category = input("Enter Category (e.g., Dinner, Dessert, Soup): ")
            
            new_recipe = Recipe(name, ingredients, instructions, category)
            cookbox.add_new_recipe(new_recipe)

        elif choice == '2':
            cookbox.view_all_recipes()

        elif choice == '3':
            search_term = input("\nEnter name or ingredient to search: ")
            cookbox.smart_search(search_term)

        elif choice == '4':
            print("\nThank you for using CookBox! All recipes are saved. Goodbye!")
            # The _save_recipes() method is called inside add_new_recipe, 
            # but we can ensure a final save here if any other feature might be added later.
            # cookbox._save_recipes() # Not strictly necessary here, but good practice.
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 4.")

if __name__ == "__main__":
    main()