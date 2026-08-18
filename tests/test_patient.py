import unittest
from models.patient import Patient

class TestPatient(unittest.TestCase):
    def test_patient_creation(self):
        patient = Patient('P001', 'أحمد علي', '0123456789', 'ذكر', '1990-01-01', 'المتخصصة للتأمين')
        self.assertEqual(patient.name, 'أحمد علي')
        self.assertEqual(patient.file_no, 'P001')
        self.assertEqual(patient.insurance_company, 'المتخصصة للتأمين')

    def test_patient_str(self):
        patient = Patient('P002', 'فاطمة محمد', '0987654321', 'أنثى', '1985-05-15', 'المتخصصة للتأمين')
        self.assertIn('فاطمة محمد', str(patient))

if __name__ == "__main__":
    unittest.main()
