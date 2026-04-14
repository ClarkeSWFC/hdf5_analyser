# -*- coding: utf-8 -*-
"""
Created on Fri Feb 27 09:39:12 2026

@author: bramc44
"""

import h5py
import numpy as np
import sys
import socket
import pandas as pd
#MC woz ere ☭
# ---------------------- PATH SETUP ----------------------
hostname = socket.gethostname()
if hostname == "DESKTOP-FKQN57G":
    outDir = "C:\\Users\\nsf001\\OneDrive - The University of Nottingham(1)\\beamtime feb 26\\"
    inDir = 'C:\\Users\\nsf001\\The University of Nottingham(1)\\Surface Structure - Duncan - Beamtime data\\2026\\01_i09_Jan_AHHD_3mTerPP\\'
elif hostname == "LUIN81347":
    outDir = "C:\\Users\\bramc44\\OneDrive - The University of Nottingham\\beamtime feb 26\\prototpye XPS GUI testing region\\testing 3 march 23\\"
    inDir = "C:\\Users\\bramc44\\The University of Nottingham\\Surface Structure - Duncan - Beamtime data\\2025\\B07_2025_01_Ru_GNF_ammonia\\"
def normalise_path(path):
    parts = path.split("/")

    # Replace region name with placeholder
    if len(parts) > 2 and parts[0] == "entry":
        parts[1] = "REGION"

    return "/".join(parts)
def collect_datasets(h5file):
    datasets = {}
    region_name = None

    def visitor(name, obj):
        nonlocal region_name

        if isinstance(obj, h5py.Group):

            # Detect region under /entry
            parts = name.split("/")

            if len(parts) == 2 and parts[0] == "entry":
                region_name = parts[1]

        elif isinstance(obj, h5py.Dataset):

            # Normalize path (remove region name)
            norm_name = normalise_path(name)

            datasets[norm_name] = obj[()]

    h5file.visititems(visitor)

    return datasets, region_name


def compare_arrays(arrays, dataset_name):
    """Compare numpy arrays or scalars from multiple files."""

    base = arrays[0]

    # ---- Case 1: Scalars or strings ----
    if not isinstance(base, np.ndarray) or base.shape == ():
        values = []
        for arr in arrays:
            if isinstance(arr, bytes):
                values.append(arr.decode("utf-8"))
            else:
                values.append(arr)

        if all(v == values[0] for v in values):
            return True
        else:
            print(f"  ❌ Differences found in dataset '{dataset_name}':")
            print(f"    Values: {values}")
            return False

    # ---- Case 2: Arrays ----
    all_equal = True

    for i in range(1, len(arrays)):
        if base.shape != arrays[i].shape:
            print(f"  ⚠ Shape mismatch in '{dataset_name}':")
            for idx, arr in enumerate(arrays):
                print(f"    File {idx+1} shape: {arr.shape}")
            return False

        if not np.array_equal(base, arrays[i]):
            all_equal = False

    if all_equal:
        return True

    # Highlight numeric differences
    print(f"  ❌ Differences found in dataset '{dataset_name}':")

    stacked = np.stack(arrays)
    diff_mask = np.any(stacked != stacked[0], axis=0)
    indices = np.argwhere(diff_mask)

    for idx in indices[:20]:
        idx_tuple = tuple(idx)
        values = [arr[idx_tuple] for arr in arrays]
        print(f"    Index {idx_tuple}: {values}")

    if len(indices) > 20:
        print(f"    ... and {len(indices) - 20} more differences")

    return False

def compare_h5_files(filepaths):
    files = [h5py.File(fp, 'r') for fp in filepaths]

    try:
        dataset_maps = []
        region_names = []

        for f in files:
            d, region = collect_datasets(f)
            dataset_maps.append(d)
            region_names.append(region)

        all_keys = set()
        for d, _region in dataset_maps:
            all_keys.update(d.keys())

        print("\n=== Comparing HDF5 Files ===\n")
        
        for key in sorted(all_keys):
            arrays = []
            missing = []

            for i, d in enumerate(dataset_maps):
                if key in d:
                    arrays.append(d[key])
                else:
                    missing.append(i)

            if missing:
                print(f"❌ Dataset '{key}' missing in file(s): {[i+1 for i in missing]}")
                continue

            result = compare_arrays(arrays, key)
            if result:
                print(f"  ✅ Dataset '{key}' identical")

    finally:
        for f in files:
            f.close()

import pandas as pd
import numpy as np
import h5py

def build_difference_table(filepaths):

    files = [h5py.File(fp, 'r') for fp in filepaths]
    dataset_maps = []

    try:
        for f in files:
            dataset_maps.append(collect_datasets(f))

        all_keys = set()
        for d, _region in dataset_maps:
            all_keys.update(d.keys())

        rows = []
        
        for key in sorted(all_keys):
            arrays = []
            missing = False

            for d, _region in dataset_maps:
                if key in d:
                    arrays.append(d[key])
                else:
                    missing = True
                    break

            if missing:
                continue

            base = arrays[0]

            # ---- Scalar / string ----
            if not isinstance(base, np.ndarray) or base.shape == ():
                values = []
                for arr in arrays:
                    if isinstance(arr, bytes):
                        values.append(arr.decode("utf-8"))
                    else:
                        values.append(arr)

                if not all(v == values[0] for v in values):
                    rows.append([key, "scalar"] + values)

                continue

            # ---- Array ----
            if not all(arr.shape == base.shape for arr in arrays):
                continue

            stacked = np.stack(arrays)

            # ---- NUMERIC ARRAYS ----
            if np.issubdtype(stacked.dtype, np.number):

                diff_mask = np.any(
                    ~np.isclose(stacked, stacked[0], rtol=1e-6, atol=1e-12),
                    axis=0
                    )

            # ---- STRING / BYTE ARRAYS ----
            else:

                diff_mask = np.any(stacked != stacked[0], axis=0)

            indices = np.argwhere(diff_mask)

            if len(indices) == 0:
                continue

            MAX_DIFF_ROWS = 20

            # =========================
            # SUMMARY MODE
            # =========================
            if len(indices) > MAX_DIFF_ROWS:
                
                if base.ndim == 1:
                    summary = "differing spectrum"
                    
                elif base.ndim == 2:
                    summary = "differing image"
                else:
                    summary = f"{len(indices)} differing points"

                rows.append(
                    [key, summary] + ["<array>" for _ in arrays]
                    )

            # =========================
            # DETAIL MODE
            # =========================
            else:
                for idx in indices:
                    idx_tuple = tuple(idx)
                    values = [arr[idx_tuple] for arr in arrays]
                    rows.append([key, str(idx_tuple)] + values)

        columns = ["dataset", "index"] + [f"file_{i+1}" for i in range(len(filepaths))]
        def sig3(x):
            try:
                return f"{float(x):.3g}"
            except:
                return x
        df = pd.DataFrame(rows, columns=columns)
        return  df.map(sig3)

    finally:
        for f in files:
            f.close()

if __name__ == "__main__":

    # ---- Manually choose your H5 files here ----
    filepaths = [
        inDir + "b07-1-98268.nxs",
        inDir + "b07-1-98270.nxs",
        inDir + "b07-1-98298.nxs"
    ]

    diff_table = build_difference_table(filepaths)

    print("Total differences:", len(diff_table))
    
    
