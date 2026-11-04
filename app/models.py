from sqlalchemy import Column, String, Float
from .database import Base


class Claim(Base):
    __tablename__ = "claims"

    claim_id = Column(String, primary_key=True)
    patient_id = Column(String)
    patient_name = Column(String)
    service_date = Column(String)
    cpt_code = Column(String)
    diagnosis_code = Column(String)
    payer = Column(String)
    billed_amount = Column(Float)
    status = Column(String)
    denial_reason = Column(String)