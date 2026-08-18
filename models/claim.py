class Claim:
    def __init__(self, claim_id, patient_file_no, claim_date, amount, status):
        self.claim_id = claim_id
        self.patient_file_no = patient_file_no
        self.claim_date = claim_date
        self.amount = amount
        self.status = status  # مثل: pending, approved, rejected

    def __str__(self):
        return f"Claim ID: {self.claim_id}, Amount: {self.amount}, Status: {self.status}"
