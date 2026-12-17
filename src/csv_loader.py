import pandas as pd


ALIASES = {
    "date": ("date", "date_vente", "sale_date"),
    "product": ("product", "produit", "article", "nom_produit"),
    "reference": ("reference", "référence", "ref", "sku"),
    "quantity": ("quantity", "quantite", "quantité", "qty", "qte"),
    "price": ("price", "prix", "prix_unitaire", "unit_price"),
}


def load_sales_csv(upload) -> tuple[pd.DataFrame, str]:
    """Read a French or English sales CSV and return normalized columns."""
    try:
        if hasattr(upload, "read"):
            sample = upload.read(4096)
            upload.seek(0)
        else:
            from pathlib import Path
            sample = Path(upload).read_bytes()[:4096]
        if isinstance(sample, bytes):
            sample = sample.decode("utf-8-sig", errors="replace")
        header = sample.splitlines()[0] if sample else ""
        delimiter = max((",", ";", "\t"), key=header.count)
        df = pd.read_csv(upload, sep=delimiter if header.count(delimiter) else None, engine="python")
    except Exception as exc:
        raise ValueError("Le fichier n'a pas pu être lu comme CSV. Vérifiez son format.") from exc
    if df.empty:
        raise ValueError("Le fichier CSV ne contient aucune ligne.")

    normalized = {str(column).strip().lower(): column for column in df.columns}
    rename = {}
    for canonical, aliases in ALIASES.items():
        match = next((normalized[a] for a in aliases if a in normalized), None)
        if match is not None:
            rename[match] = canonical
    df = df.rename(columns=rename)
    if not {"date", "quantity"}.issubset(df.columns):
        raise ValueError("Colonnes requises : Date et Quantité. Produit, Référence et Prix sont conseillés.")
    for column in ("product", "reference"):
        if column not in df:
            df[column] = "Produit sans nom" if column == "product" else df["product"]
        df[column] = df[column].fillna("Produit sans nom").astype(str)
    raw_dates = df["date"].astype(str)
    iso_dates = raw_dates.str.match(r"^\s*\d{4}[-/]")
    dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    dates.loc[iso_dates] = pd.to_datetime(raw_dates.loc[iso_dates], errors="coerce", dayfirst=False)
    dates.loc[~iso_dates] = pd.to_datetime(raw_dates.loc[~iso_dates], errors="coerce", dayfirst=True)
    df["date"] = dates
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    if "price" in df:
        df["price"] = pd.to_numeric(df["price"].astype(str).str.replace(",", ".", regex=False), errors="coerce")
    before = len(df)
    df = df.dropna(subset=["date", "quantity"])
    df = df[df.quantity >= 0].copy()
    if df.empty:
        raise ValueError("Aucune ligne valide : vérifiez les dates et quantités.")
    if "price" in df:
        df["total"] = df["price"] * df["quantity"]
    note = f"{before-len(df)} ligne(s) invalide(s) ignorée(s)." if before != len(df) else "Toutes les lignes sont valides."
    return df, note
