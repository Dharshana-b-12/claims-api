import pandas as pd
from app.services import validate_claims


def make_df(**overrides):
    row = dict(
        claim_id="C1", patient_id="P1", patient_name="A",
        service_date="2026-09-01", cpt_code="99213", diagnosis_code="I10",
        payer="Aetna", billed_amount=100.0, status="Pending", denial_reason=None,
    )
    row.update(overrides)
    return pd.DataFrame([row])


def test_valid_claim_passes():
    valid, rejected = validate_claims(make_df())
    assert len(valid) == 1 and len(rejected) == 0


def test_negative_amount_rejected():
    valid, rejected = validate_claims(make_df(billed_amount=-5))
    assert len(rejected) == 1


def test_bad_cpt_rejected():
    valid, rejected = validate_claims(make_df(cpt_code="ABC12"))
    assert len(rejected) == 1