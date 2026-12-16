import unittest
from datetime import date
from decimal import Decimal
from routes.medicine_validation import medicine_fields, stock_fields, stock_key

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.m = dict(barcode='0001', name=' Demo ', active_ingredient='Test', form='Tablet', price='12.50', manufacturer_name='Demo Pharma A')
        self.s = dict(license_no='P01', barcode='0001', expiration_date='2028-02-29', box_count='0')
    def test_medicine(self):
        self.assertEqual(medicine_fields(self.m), ('0001','Demo','Test','Tablet',Decimal('12.50'),'Demo Pharma A'))
    def test_stock(self):
        self.assertEqual(stock_fields(self.s), ('P01','0001',date(2028,2,29),0))
    def test_bad_medicine_fields(self):
        for key,value in [('name',' '),('barcode','x'*21),('manufacturer_name',''),('form','x'*31),('active_ingredient','x'*101)]:
            with self.subTest(key=key),self.assertRaises(ValueError): medicine_fields(dict(self.m,**{key:value}))
    def test_bad_prices(self):
        for value in ['-1','NaN','Infinity','abc','1.001','100000000','']:
            with self.subTest(value=value),self.assertRaises(ValueError): medicine_fields(dict(self.m,price=value))
    def test_bad_stock_fields(self):
        for key,value in [('box_count','-1'),('box_count','1.2'),('box_count','2147483648'),('expiration_date','2027-02-29'),('license_no',''),('barcode','x'*21)]:
            with self.subTest(key=key,value=value),self.assertRaises(ValueError): stock_fields(dict(self.s,**{key:value}))
    def test_old_key(self):
        self.assertEqual(stock_key({'old_'+k:v for k,v in self.s.items()},'old_'), ('P01','0001',date(2028,2,29)))
    def test_price_boundary(self):
        self.assertEqual(medicine_fields(dict(self.m,price='99999999.99'))[4],Decimal('99999999.99'))
if __name__ == '__main__': unittest.main()
