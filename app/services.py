import pandas as pd


def validate_claims(df: pd.DataFrame):
    df = df.copy()
    df["error"] = ""

    # duplicates: keep the first, mark the rest
    dup = df.duplicated(subset="claim_id", keep="first")
    df.loc[dup, "error"] += "Duplicate claim; "

    df.loc[df["patient_id"].isna(), "error"] += "Missing patient ID; "
    df.loc[df["payer"].isna(), "error"] += "Missing payer; "
    df.loc[df["billed_amount"] <= 0, "error"] += "Invalid amount; "

    # CPT code must be exactly 5 digits
    bad_cpt = ~df["cpt_code"].astype(str).str.fullmatch(r"\d{5}")
    df.loc[bad_cpt, "error"] += "Invalid CPT code; "

    # service date cannot be in the future
    dates = pd.to_datetime(df["service_date"], errors="coerce")
    df.loc[dates > pd.Timestamp.today(), "error"] += "Future service date; "

    valid = df[df["error"] == ""].drop(columns="error")
    rejected = df[df["error"] != ""]
    return valid, rejected