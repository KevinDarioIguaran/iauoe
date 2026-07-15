from django.test import TestCase
from count.models import CountYear
from count.utils import apply_counting_gregorian_year
import os


class GregorianCalendarTest(TestCase):

    def test_apply_counting_gregorian_year(self):
        year = CountYear.objects.create(number=2026)

        result = apply_counting_gregorian_year(year)

        self.assertIsInstance(result, str)


        self.assertTrue(os.path.exists(result))

        self.assertTrue(result.endswith(".html"))