class Patient:
    def __init__(self, file_no, name, mobile_no, gender, birthday, insurance_company):
        self.file_no = file_no
        self.name = name
        self.mobile_no = mobile_no
        self.gender = gender
        self.birthday = birthday
        self.insurance_company = insurance_company

    def __str__(self):
        return f"Patient: {self.name}, File No: {self.file_no}"
