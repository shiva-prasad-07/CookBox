import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import sys
# Make sure cookbox_app.py is in the same directory!
from app import CookBox, Recipe 

class CookBoxGUI:
    def __init__(self, master):
        self.master = master
        master.title("CookBox Recipe Manager")
        master.geometry("800x600") # Set a default larger size
        self.cookbox = CookBox() # Initialize the main recipe manager

        # --- 1. SETUP MAIN LAYOUT (Frames) ---
        # The main window is split into two frames: Controls on the left, List on the right.
        self.control_frame = tk.Frame(master, width=200, bg='lightgray', padx=10, pady=10)
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        self.list_frame = tk.Frame(master, padx=10, pady=10)
        self.list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # --- 2. CONTROLS FRAME (Buttons) ---
        tk.Label(self.control_frame, text="COOKBOX MENU", font=("Arial", 12, "bold"), bg='lightgray').pack(pady=10)

        # 1. Add New Recipe Button
        self.add_button = tk.Button(self.control_frame, text="➕ Add New Recipe", width=20, command=self.open_add_recipe_window)
        self.add_button.pack(pady=5)

        # 2. View/Refresh List Button
        self.view_button = tk.Button(self.control_frame, text="📜 View/Refresh List", width=20, command=self.refresh_recipe_list)
        self.view_button.pack(pady=5)

        # 3. Edit Selected Recipe Button
        self.edit_button = tk.Button(self.control_frame, text="✏️ Edit Selected", width=20, command=self.open_edit_recipe_window, state=tk.DISABLED)
        self.edit_button.pack(pady=5)
        
        # 4. Delete Selected Recipe Button
        self.delete_button = tk.Button(self.control_frame, text="❌ Delete Selected", width=20, command=self.delete_selected_recipe, state=tk.DISABLED)
        self.delete_button.pack(pady=5)

        # Separator
        tk.Frame(self.control_frame, height=2, bg='gray').pack(fill='x', pady=10)

        # 5. Search Bar and Button (Smart Search)
        tk.Label(self.control_frame, text="Smart Search:", bg='lightgray').pack(pady=(0, 5))
        self.search_entry = tk.Entry(self.control_frame, width=20)
        self.search_entry.pack(pady=5)
        self.search_button = tk.Button(self.control_frame, text="🔍 Search", width=20, command=self.perform_search)
        self.search_button.pack(pady=5)

        # 6. Exit Button
        tk.Button(self.control_frame, text="Exit & Save", width=20, command=self.exit_application).pack(pady=(30, 5))

        # --- 3. LIST FRAME (Recipe List and Details) ---
        tk.Label(self.list_frame, text="Recipe List", font=("Arial", 14, "bold")).pack(pady=(0, 5))
        
        # Create a Listbox to show the recipe names
        self.recipe_listbox = tk.Listbox(self.list_frame, height=15, selectmode=tk.SINGLE)
        self.recipe_listbox.pack(fill=tk.X, padx=5)
        self.recipe_listbox.bind('<<ListboxSelect>>', self.show_recipe_details) # Link selection to detail view

        # Recipe Details Text Area
        tk.Label(self.list_frame, text="\nSelected Recipe Details:", font=("Arial", 12, "underline")).pack(pady=(10, 5))
        self.detail_text = scrolledtext.ScrolledText(self.list_frame, height=12, state=tk.DISABLED, wrap=tk.WORD)
        self.detail_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Initial load of the recipe list
        self.refresh_recipe_list()

    # --- Core GUI Methods ---
    
    def refresh_recipe_list(self, recipes=None):
        """Clears and re-populates the Listbox."""
        self.recipe_listbox.delete(0, tk.END)
        self.detail_text.config(state=tk.NORMAL)
        self.detail_text.delete('1.0', tk.END)
        self.detail_text.config(state=tk.DISABLED)
        self.edit_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.DISABLED)

        if recipes is None:
            recipes_to_display = self.cookbox.recipes
        else:
            recipes_to_display = recipes
            
        if not recipes_to_display:
            self.recipe_listbox.insert(tk.END, "No recipes found. Add one!")
            return

        for recipe in recipes_to_display:
            self.recipe_listbox.insert(tk.END, f"{recipe.name} (Category: {recipe.category})")

    def show_recipe_details(self, event):
        """Displays the details of the selected recipe in the text area."""
        selection = self.recipe_listbox.curselection()
        if not selection:
            return

        # Get the index of the selected item
        index = selection[0]
        
        # Determine the recipe list being shown (search results or full list)
        if self.search_entry.get():
             recipe = self.current_search_results[index]
        else:
             recipe = self.cookbox.recipes[index]
             
        # Enable Edit/Delete buttons for a valid selection
        self.edit_button.config(state=tk.NORMAL)
        self.delete_button.config(state=tk.NORMAL)

        # Format and display the details
        details = str(recipe) 
        self.detail_text.config(state=tk.NORMAL)
        self.detail_text.delete('1.0', tk.END)
        self.detail_text.insert(tk.END, details)
        self.detail_text.config(state=tk.DISABLED)

    def perform_search(self):
        """Performs the Smart Search and updates the list."""
        search_term = self.search_entry.get()
        if not search_term:
            self.refresh_recipe_list() # Show all if search box is empty
            return

        results = self.cookbox.smart_search(search_term)
        self.current_search_results = results # Store results to access details later
        self.refresh_recipe_list(results)
        
        if not results:
             messagebox.showinfo("Search", f"No recipes found matching '{search_term}'.")
             
    def delete_selected_recipe(self):
        """Deletes the recipe selected in the Listbox."""
        selection = self.recipe_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a recipe to delete.")
            return

        index = selection[0]
        recipe_to_delete = self.cookbox.recipes[index]

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{recipe_to_delete.name}'?"):
            del self.cookbox.recipes[index]
            self.cookbox._save_recipes() # Save changes immediately
            self.refresh_recipe_list()
            messagebox.showinfo("Success", f"Recipe '{recipe_to_delete.name}' deleted.")

    def exit_application(self):
        """Saves data and closes the application."""
        self.cookbox._save_recipes()
        self.master.destroy()
        
    # --- Pop-up Window Implementations ---

    def open_add_recipe_window(self):
        """Opens the Toplevel window for adding a new recipe."""
        self._open_recipe_editor_window(is_edit=False)

    def open_edit_recipe_window(self):
        """Opens the Toplevel window for editing the selected recipe."""
        selection = self.recipe_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a recipe to edit.")
            return
            
        index = selection[0]
        recipe_to_edit = self.cookbox.recipes[index]
        self._open_recipe_editor_window(is_edit=True, recipe=recipe_to_edit, index=index)
        
    def _open_recipe_editor_window(self, is_edit, recipe=None, index=None):
        """Generic function to handle both Add and Edit windows."""
        window = tk.Toplevel(self.master)
        window.title("Edit Recipe" if is_edit else "Add New Recipe")
        
        # --- Entry Fields ---
        fields = ["Recipe Name:", "Ingredients (comma-sep):", "Category:"]
        entries = {}
        
        for i, field in enumerate(fields):
            tk.Label(window, text=field).grid(row=i, column=0, padx=5, pady=5, sticky='w')
            entry = tk.Entry(window, width=40)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entries[field] = entry
            
        # Instructions Text Area
        tk.Label(window, text="Instructions:").grid(row=3, column=0, padx=5, pady=5, sticky='w')
        instructions_text = scrolledtext.ScrolledText(window, height=8, width=35, wrap=tk.WORD)
        instructions_text.grid(row=3, column=1, padx=5, pady=5)
        
        # If editing, populate the fields with existing data
        if is_edit and recipe:
            entries["Recipe Name:"].insert(0, recipe.name)
            entries["Ingredients (comma-sep):"].insert(0, ", ".join(recipe.ingredients))
            entries["Category:"].insert(0, recipe.category)
            instructions_text.insert(tk.END, recipe.instructions)
            
            # Bind the Save button to the update function
            save_cmd = lambda: self._update_recipe(window, entries, instructions_text, index)
        else:
            # Bind the Save button to the add function
            save_cmd = lambda: self._add_recipe(window, entries, instructions_text)

        # Save Button
        save_button = tk.Button(window, text="Save Recipe" if is_edit else "Add Recipe", command=save_cmd)
        save_button.grid(row=4, columnspan=2, pady=15)
        
    def _add_recipe(self, window, entries, instructions_text):
        """Retrieves data and adds a new recipe."""
        name = entries["Recipe Name:"].get()
        ingredients = entries["Ingredients (comma-sep):"].get()
        instructions = instructions_text.get("1.0", tk.END).strip()
        category = entries["Category:"].get()

        if not name or not ingredients or not instructions:
            messagebox.showerror("Error", "Please fill in all required fields.")
            return

        try:
            new_recipe = Recipe(name, ingredients, instructions, category)
            self.cookbox.add_new_recipe(new_recipe)
            messagebox.showinfo("Success", f"Recipe '{name}' added and saved!")
            self.refresh_recipe_list() # Update the main list
            window.destroy() 
        except Exception as e:
            messagebox.showerror("Error", f"Could not save recipe: {e}")

    def _update_recipe(self, window, entries, instructions_text, index):
        """Retrieves data and updates an existing recipe."""
        name = entries["Recipe Name:"].get()
        ingredients = entries["Ingredients (comma-sep):"].get()
        instructions = instructions_text.get("1.0", tk.END).strip()
        category = entries["Category:"].get()

        if not name or not ingredients or not instructions:
            messagebox.showerror("Error", "Please fill in all required fields.")
            return

        try:
            # Update the existing recipe object
            recipe_to_update = self.cookbox.recipes[index]
            recipe_to_update.name = name
            recipe_to_update.ingredients = [item.strip() for item in ingredients.split(',')]
            recipe_to_update.instructions = instructions
            recipe_to_update.category = category
            
            self.cookbox._save_recipes() # Save changes
            messagebox.showinfo("Success", f"Recipe '{name}' updated and saved!")
            self.refresh_recipe_list() # Update the main list
            window.destroy() 
        except Exception as e:
            messagebox.showerror("Error", f"Could not update recipe: {e}")

# --- Main Application Runner ---
if __name__ == "__main__":
    # Check if we are running in the main thread (essential for GUI)
    if sys.version_info[0] == 3:
        root = tk.Tk()
        app = CookBoxGUI(root)
        root.mainloop() 
    else:
        # Simple message for older Python versions
        print("This application requires Python 3.")