import json
import unittest
from pathlib import Path


class ContactSheetTest(unittest.TestCase):
    def test_release(self):
        root = Path('dist/generated')
        self.assertTrue((root / 'social/contact-sheet.jpg').is_file())
        from contact_sheet import select, crop
        images = json.loads((root / 'data.json').read_text())
        slots = json.loads(Path('scripts/contact-sheet.json').read_text())
        tiles = select(images, slots)
        self.assertEqual(len({i['src'] for i in tiles}), 8)
        self.assertEqual(select(images[::-1], slots), tiles)
        slots[0].insert(0, {'src': 'new'})
        self.assertEqual(select(images + [{'src': 'new', 'wip': True}], slots), tiles)
        self.assertEqual(select(images + [{'src': 'new'}], slots)[0]['src'], 'new')
        self.assertEqual(crop({'width': 1200, 'height': 630}, 312), '630x630+285+0')
        self.assertEqual(crop({'width': 1200, 'height': 630, 'zoom': 2, 'x': 1, 'y': 0}, 312), '315x315+885+0')


if __name__ == '__main__':
    unittest.main()
