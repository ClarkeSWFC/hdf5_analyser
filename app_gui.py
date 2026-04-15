import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import h5py
import numpy as np
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from h5_file_analyser import build_difference_table  # adapt import

def get_row_severity(values):
    """
    values = row values excluding dataset/index
    """
    nums = []

    for v in values:
        try:
            nums.append(float(v))
        except:
            pass

    if len(nums) < 2:
        return None

    diff = max(nums) - min(nums)
    return diff

class HDF5Viewer:

    def __init__(self, root):
        self.root = root
        self.root.title("HDF5 Explorer + Comparator")

        self.current_file = None

        self.setup_tabs()
        self.cbar = None
    # =====================================================
    # TABS
    # =====================================================

    def setup_tabs(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True)

        self.tab1 = tk.Frame(notebook)
        self.tab2 = tk.Frame(notebook)

        notebook.add(self.tab1, text="Viewer")
        notebook.add(self.tab2, text="Compare")

        self.setup_tab1()
        self.setup_tab2()

    # =====================================================
    # TAB 1: VIEWER
    # =====================================================

    def setup_tab1(self):

        main = tk.Frame(self.tab1)
        main.pack(fill="both", expand=True)

        # ---- Top controls ----
        top = tk.Frame(main)
        top.pack(fill="x", pady=5)

        tk.Button(top, text="Select Folder", command=self.select_folder).pack(side="left")
        
        self.file_var = tk.StringVar()
        self.file_dropdown = ttk.Combobox(top, textvariable=self.file_var, state="readonly", width=50)
        self.file_dropdown.pack(side="left", fill="x", expand=True, padx=5)
        self.file_dropdown.bind("<<ComboboxSelected>>", self.load_file)
        
        # ---- Middle split (Tree | Plot) ----
        content = tk.PanedWindow(main, orient=tk.HORIZONTAL)
        content.pack(fill="both", expand=True)
        
        # ---- Tree panel (LEFT, wide) ----
        tree_frame = tk.Frame(content)
        content.add(tree_frame, stretch="always")

        self.tree = ttk.Treeview(tree_frame)
        self.tree.pack(side="left", fill="both", expand=True)
        
        # Scrollbar (important for deep paths)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        
        # ---- Plot panel (RIGHT) ----
        plot_frame = tk.Frame(content)
        content.add(plot_frame)
        
        
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.figure, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.preview_text = tk.Text(plot_frame, height=8)
        self.preview_text.pack(fill="x")

    # =====================================================
    # TAB 2: COMPARISON
    # =====================================================

    def setup_tab2(self):

        top = tk.Frame(self.tab2)
        top.pack(fill="x")

        tk.Button(top, text="Select Folder", command=self.select_folder_compare).pack(side="left")

        self.compare_vars = [tk.StringVar() for _ in range(4)]
        self.compare_dropdowns = []

        for var in self.compare_vars:
            cb = ttk.Combobox(top, textvariable=var, state="readonly", width=25)
            cb.pack(side="left", padx=2)
            self.compare_dropdowns.append(cb)

        tk.Button(top, text="Run Comparison", command=self.run_comparison).pack(side="left", padx=5)

        # ---- Table ----
        self.diff_tree = ttk.Treeview(self.tab2)
        self.diff_tree.pack(fill="both", expand=True)
        self.diff_tree.tag_configure(
            "green",
            background="#dff5e1"   # pastel green
        )

        self.diff_tree.tag_configure(
            "yellow",
            background="#fff6cc"   # pastel yellow
        )

        self.diff_tree.tag_configure(
            "red",
            background="#ffd6d6"   # pastel red
        )
    
    # =====================================================
    # DIRECTORY HANDLING
    # =====================================================
    def update_file_lists(self):

        if not hasattr(self, "current_folder"):
            return

        files = [
            f for f in os.listdir(self.current_folder)
            if f.endswith((".h5", ".nxs"))
        ]

        files = sorted(files)


        files_with_blank = [""] + files

        # ---- Tab 1 dropdown ----
        self.file_dropdown["values"] = files
        self.file_var.set("")  # optional: reset selection

        # ---- Tab 2 dropdowns ----
        for var, cb in zip(self.compare_vars, self.compare_dropdowns):
            cb["values"] = files_with_blank
            var.set("")  # default to blank
    def select_folder(self):

        folder = filedialog.askdirectory()
        if not folder:
            return

        self.current_folder = folder
        self.update_file_lists()
    def select_folder_compare(self):

        folder = filedialog.askdirectory()
        if not folder:
            return

        self.current_folder = folder
        self.update_file_lists()
    # =====================================================
    # FILE LOADING
    # =====================================================

    def load_file(self, event=None):

        filename = self.file_var.get()
        path = os.path.join(self.current_folder, filename)

        self.current_file = h5py.File(path, "r")

        self.tree.delete(*self.tree.get_children())

        self.build_tree("", self.current_file)

    def build_tree(self, parent, h5obj):

        for key in h5obj.keys():
            item_id = self.tree.insert(parent, "end", text=key, open=False)

            if isinstance(h5obj[key], h5py.Group):
                self.build_tree(item_id, h5obj[key])

    # =====================================================
    # DATA DISPLAY
    # =====================================================

    def on_tree_select(self, event):

        selected = self.tree.selection()
        if not selected:
            return
        
        path = self.get_full_path(selected[0])
        
        try:
            dataset = self.current_file[path]
            data = dataset[()]
            
            self.ax.clear()

            # REMOVE OLD COLORBAR
            self.figure.clear()
            self.ax = self.figure.add_subplot(111)
            self.cbar = None

            self.preview_text.delete("1.0", tk.END)
            
            
            # ==================================================
            # NORMALISE DATA SHAPE
            # ==================================================
            
            if isinstance(data, np.ndarray):
                data = np.squeeze(data)

            # ==================================================
            # CASE 1: 1D numeric AND length > 1 → PLOT
            # ==================================================
            
            if (
                    isinstance(data, np.ndarray)
                    and data.ndim == 1
                    and len(data) > 1
                    and np.issubdtype(data.dtype, np.number)
                ):
                
                x = np.arange(1, len(data) + 1)
                y = data

                self.ax.plot(x, y)
                self.ax.set_title(path)
                self.ax.set_xlabel("Index")
                self.ax.set_ylabel("Value")
                
                self.canvas.draw()
                
                self.preview_text.insert(tk.END, f"Shape: {data.shape}\n")
                self.preview_text.insert(tk.END, str(data[:20]))

            # ==================================================
            # CASE 2: TRUE 2D → HEATMAP
            # ==================================================

            elif (
                    isinstance(data, np.ndarray)
                    and data.ndim == 2
                    and all(dim > 1 for dim in data.shape)
                    and np.issubdtype(data.dtype, np.number)
                ):

                im = self.ax.imshow(data, aspect='auto')
                self.cbar = self.figure.colorbar(im, ax=self.ax)
                
                self.ax.set_title(path)
                self.canvas.draw()

                self.preview_text.insert(tk.END, f"2D array: {data.shape}")
                
            # ==================================================
            # CASE 3: SCALAR → DO NOT PLOT
            # ==================================================

            else:
                self.preview_text.insert(tk.END, f"Scalar or non-plottable:\n{data}")
                
                self.canvas.draw()

        except Exception as e:
            self.preview_text.insert(tk.END, f"Error: {e}")
    def get_full_path(self, item):

        parts = []
        while item:
            parts.insert(0, self.tree.item(item)["text"])
            item = self.tree.parent(item)

        return "/" + "/".join(parts)

    # =====================================================
    # COMPARISON
    # =====================================================

    def run_comparison(self):

        files = [var.get() for var in self.compare_vars if var.get()]

        if len(files) < 2:
            messagebox.showwarning("Error", "Select at least 2 files")
            return

        paths = [os.path.join(self.current_folder, f) for f in files]

        df = build_difference_table(paths)

        self.populate_diff_table(df)

    def populate_diff_table(self, df):

        self.diff_tree.delete(*self.diff_tree.get_children())

        self.diff_tree["columns"] = list(df.columns)
        self.diff_tree["show"] = "headings"

        for col in df.columns:
            self.diff_tree.heading(col, text=col)

        for _, row in df.iterrows():

            values = list(row)

            # ignore first 2 columns: dataset + index
            numeric_part = values[2:]

            diff = get_row_severity(numeric_part)

            if diff is None:
                tag = ""
            elif diff <= 0.1:
                tag = "green"
            elif diff <= 1:
                tag = "yellow"
            else:
                tag = "red"

            self.diff_tree.insert(
                "",
                "end",
                values=values,
                tags=(tag,)
            )

