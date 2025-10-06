
import tkinter as tk
from gui.filter_screen import FilterScreen
def main():
    try:
        root = tk.Tk()
        app = FilterScreen(root)
        root.mainloop()
    except Exception as e:
        print(f"An unexpected error occurred while running the application:\n{e}")
if __name__ == "__main__":
    main()

