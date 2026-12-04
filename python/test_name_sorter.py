import unittest
import tempfile
from pathlib import Path
from name_sorter import PersonName, NameSorter, FileNameReader, FileNameWriter

class TestPersonName(unittest.TestCase):
    def test_valid_name_parsing(self):
        p = PersonName("Hunter Uriah Mathew Clarke")
        self.assertEqual(p.last_name, "Clarke")
        self.assertEqual(p.given_names, ["Hunter", "Uriah", "Mathew"])

    def test_invalid_name_length(self):
        with self.assertRaises(ValueError):
            PersonName("SingleName")
        with self.assertRaises(ValueError):
            PersonName("One Two Three Four Five")

class TestNameSorterIntegration(unittest.TestCase):
    def setUp(self):
        self.input_data = (
            "Vaughn Lewis\n"
            "Adonis Julius Archer\n"
            "Shelby Nathan Yoder\n"
            "Marin Alvarez\n"
            "London Lindsey\n"
            "Beau Tristan Bentley\n"
            "Leo Gardner\n"
            "Hunter Uriah Mathew Clarke\n"
            "Mikayla Lopez\n"
            "Frankie Conner Ritter"
        )
        self.expected_data = (
            "Marin Alvarez\n"
            "Adonis Julius Archer\n"
            "Beau Tristan Bentley\n"
            "Hunter Uriah Mathew Clarke\n"
            "Leo Gardner\n"
            "Vaughn Lewis\n"
            "London Lindsey\n"
            "Mikayla Lopez\n"
            "Frankie Conner Ritter\n"
            "Shelby Nathan Yoder\n"
        )

        self.input_file = tempfile.NamedTemporaryFile(mode="w+", delete=False, encoding="utf-8")
        self.input_file.write(self.input_data)
        self.input_file.close()

        self.expected_file = tempfile.NamedTemporaryFile(mode="w+", delete=False, encoding="utf-8")
        self.expected_file.write(self.expected_data)
        self.expected_file.close()

        self.output_file = tempfile.NamedTemporaryFile(mode="w+", delete=False, encoding="utf-8")
        self.output_file.close()

    def tearDown(self):
        Path(self.input_file.name).unlink(missing_ok=True)
        Path(self.expected_file.name).unlink(missing_ok=True)
        Path(self.output_file.name).unlink(missing_ok=True)

    def test_sort_from_file_matches_expected_file(self):
        print("\n" + "="*50)
        print("TEST EXECUTION DETAILS")
        print("="*50)
        
        print("\n--- INPUT FILE CONTENT ---")
        print(self.input_data)
        
        print("\n--- EXPECTED OUTPUT FILE CONTENT ---")
        print(self.expected_data.strip())

        # Execute sorting pipeline
        reader = FileNameReader(self.input_file.name)
        raw_names = reader.read_names()
        people = [PersonName(name) for name in raw_names]

        sorter = NameSorter()
        sorted_people = sorter.sort(people)

        writer = FileNameWriter(self.output_file.name)
        writer.write(sorted_people)

        with open(self.output_file.name, "r", encoding="utf-8") as out_f:
            actual_output = out_f.read()

        print("\n--- ACTUAL GENERATED OUTPUT ---")
        print(actual_output.strip())
        
        print("\n" + "="*50)
        
        # Assert results
        self.assertEqual(actual_output, self.expected_data)
        print("TEST RESULT: PASSED \u2705")
        print("="*50 + "\n")

if __name__ == "__main__":
    # Run with buffer=False to ensure stdout prints immediately during test execution
    unittest.main(buffer=False)
