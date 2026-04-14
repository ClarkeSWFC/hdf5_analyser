import tkinter as tk
from app_gui import HDF5Viewer

if __name__ == "__main__":
    root = tk.Tk()
    app = HDF5Viewer(root)
    root.geometry("1200x700")
    root.mainloop()