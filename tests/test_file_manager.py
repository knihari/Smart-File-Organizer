import os
import tempfile
import unittest
from modules.file_manager import advanced_search, sort_files, file_category, find_duplicates

class FileManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = self.temp.name
        self.a = os.path.join(self.root, "alpha.txt")
        self.b = os.path.join(self.root, "beta.py")
        self.c = os.path.join(self.root, "copy.txt")
        with open(self.a,"w",encoding="utf-8") as f: f.write("same content")
        with open(self.b,"w",encoding="utf-8") as f: f.write("print('hello')")
        with open(self.c,"w",encoding="utf-8") as f: f.write("same content")

    def tearDown(self):
        self.temp.cleanup()

    def test_search_by_extension(self):
        self.assertEqual(advanced_search([self.a,self.b],extension=".txt"),[self.a])

    def test_category(self):
        self.assertEqual(file_category(self.b),"Code")

    def test_sort(self):
        self.assertEqual(sort_files([self.b,self.a],"Name A-Z"),[self.a,self.b])

    def test_duplicate_hash(self):
        groups=find_duplicates(self.root)
        self.assertTrue(any(set(group)=={self.a,self.c} for group in groups))

if __name__ == "__main__":
    unittest.main()
