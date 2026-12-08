"""Reimplementation of the COMPASS size pipeline (Costa et al., Open Research Europe 2026, v2).

Follows the released code at github.com/Rinnoco/compass_com@1c42fe9 for clustering, entropy,
the SIBACO split and the exhaustive scheme choice, but measures zip sizes in memory.
"""
import io
import warnings
import zipfile

import numpy as np
import pandas as pd
from scipy.stats import entropy as scipy_entropy
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder, StandardScaler

SCHEMES = {"deflate": zipfile.ZIP_DEFLATED, "bzip2": zipfile.ZIP_BZIP2, "lzma": zipfile.ZIP_LZMA}
SIBACO_THRESHOLD = 3.0


def csv_bytes(df, columns=None):
    return df.to_csv(index=False, header=True, columns=columns).encode()


def zip_size(data, scheme):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w") as zf:
        zf.writestr(zipfile.ZipInfo("part.csv", date_time=(2020, 1, 1, 0, 0, 0)), data, compress_type=SCHEMES[scheme])
    return buf.getbuffer().nbytes


def best_size(df, columns, cache):
    key = tuple(columns)
    if key not in cache:
        data = csv_bytes(df, list(columns))
        sizes = {s: zip_size(data, s) for s in SCHEMES}
        cache[key] = (min(sizes.values()), sizes)
    return cache[key][0]


def column_entropies(df):
    return np.array([scipy_entropy(df[c].value_counts()) for c in df.columns])


def data_features(df):
    numeric = df.select_dtypes(include=["number"]).columns
    categorical = df.select_dtypes(include=["object"]).columns
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="constant")), ("sc", StandardScaler())]), numeric),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="constant")), ("enc", OrdinalEncoder())]), categorical),
    ])
    transformed = pre.fit_transform(df)
    order = list(numeric) + list(categorical)
    return StandardScaler().fit_transform(np.asarray(transformed).T), order


def cluster(features, k, n_columns):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        labels = KMeans(n_clusters=k, random_state=42).fit_predict(features)
    if k >= n_columns or labels.min() == labels.max():
        sil = 0.0
    else:
        sil = float(silhouette_score(features, labels))
    return labels, sil


def groups_from_labels(columns, labels):
    out = {}
    for lab, col in zip(labels, columns):
        out.setdefault(int(lab), []).append(col)
    return [out[k] for k in sorted(out)]


def evaluate_table(df):
    """Every size the protocol needs for one table or row block, in bytes."""
    cols = list(df.columns)
    n = len(cols)
    cache = {}
    raw = len(csv_bytes(df))
    record = {"n_rows": len(df), "n_columns": n, "raw_csv_bytes": raw}
    record["baseline"] = best_size(df, cols, cache)
    ent = column_entropies(df)
    low = [c for c, e in zip(cols, ent) if e < SIBACO_THRESHOLD]
    high = [c for c in cols if c not in low]
    record["sibaco"] = sum(best_size(df, g, cache) for g in (low, high) if g)
    record["per_column"] = sum(best_size(df, [c], cache) for c in cols)

    feat_e = StandardScaler().fit_transform(ent.reshape(-1, 1))
    feat_d, order_d = data_features(df)
    sweeps = {}
    for method, feats, order in (("compass_e", feat_e, cols), ("compass_d", feat_d, order_d)):
        rows = []
        for k in range(2, n + 1):
            labels, sil = cluster(feats, k, n)
            groups = groups_from_labels(order, labels)
            rows.append({"k": k, "silhouette": sil, "n_groups": len(groups),
                         "size": sum(best_size(df, g, cache) for g in groups)})
        sweeps[method] = rows
        best = min(rows, key=lambda r: (r["size"], r["k"]))
        chosen = min(rows, key=lambda r: (r["silhouette"], r["k"]))
        record[f"{method}_best"] = best["size"]
        record[f"{method}_best_k"] = best["k"]
        record[f"{method}_lowsil"] = chosen["size"]
        record[f"{method}_lowsil_k"] = chosen["k"]
    record["sweeps"] = sweeps
    return record


def read_block(path, block, block_rows):
    df = pd.read_csv(path)
    return df.iloc[block * block_rows:(block + 1) * block_rows].reset_index(drop=True)
