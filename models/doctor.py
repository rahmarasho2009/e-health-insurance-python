class Doctor:
    def __init__(self, doctor_id, name, specialty, phone):
        self.doctor_id = doctor_id
        self.name = name
        self.specialty = specialty
        self.phone = phone

    def __str__(self):
        return f"Doctor: {self.name}, Specialty: {self.specialty}"
