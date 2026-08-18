class InsuranceCompany:
    def __init__(self, company_id, name, products, policies):
        self.company_id = company_id
        self.name = name
        self.products = products  # قائمة المنتجات التأمينية
        self.policies = policies  # الوثائق التأمينية

    def __str__(self):
        return f"Insurance Company: {self.name}"
