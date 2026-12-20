import unittest
from intelligence.competitor_identification import identify_competitors

class TestCompetitorIdentification(unittest.TestCase):

    def setUp(self):
        self.target = {
            "company_information": {
                "name": "Infosys",
                "sector": "Technology",
                "industry": "IT Services",
            }
        }

        self.companies = [
            {
                "company_information": {
                    "name": "TCS",
                    "symbol": "TCS.NS",
                    "sector": "Technology",
                    "industry": "IT Services",
                }
            },
            {
                "company_information": {
                    "name": "Wipro",
                    "symbol": "WIPRO.NS",
                    "sector": "Technology",
                    "industry": "IT Services",
                }
            },
            {
                "company_information": {
                    "name": "Reliance",
                    "symbol": "RELIANCE.NS",
                    "sector": "Energy",
                    "industry": "Oil and Gas",
                }
            },
        ]

    def test_identifies_same_industry_competitors(self):
        result = identify_competitors(self.target, self.companies)

        names = [company["company_name"] for company in result]

        self.assertIn("TCS", names)
        self.assertIn("Wipro", names)
        self.assertNotIn("Reliance", names)

    def test_excludes_target_company(self):
        companies = self.companies + [self.target]

        result = identify_competitors(self.target, companies)

        names = [company["company_name"] for company in result]

        self.assertNotIn("Infosys", names)

    def test_same_industry_ranks_higher(self):
        result = identify_competitors(self.target, self.companies)

        self.assertEqual(result[0]["similarity_score"], 3)

    def test_respects_max_competitors(self):
        result = identify_competitors(
            self.target,
            self.companies,
            max_competitors=1,
        )

        self.assertEqual(len(result), 1)

    def test_invalid_target_raises_error(self):
        with self.assertRaises(TypeError):
            identify_competitors("Infosys", self.companies)

    def test_invalid_company_universe_raises_error(self):
        with self.assertRaises(TypeError):
            identify_competitors(self.target, "TCS")

    def test_invalid_max_competitors_raises_error(self):
        with self.assertRaises(ValueError):
            identify_competitors(
                self.target,
                self.companies,
                max_competitors=0,
            )


if __name__ == "__main__":
    unittest.main()
