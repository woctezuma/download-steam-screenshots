import hashlib
import json
import pathlib
import unittest

DATA_FOLDER = pathlib.Path(__file__).parent / 'features_for_screenshots'
FEATURE_FILES = ['unique_games.json', 'unique_games.avg.json', 'unique_games.max.json']


def load_features(filename):
    with open(DATA_FOLDER / filename) as f:
        return json.load(f)


def load_frozen_app_ids():
    with open(DATA_FOLDER / 'frozen_app_ids.txt') as f:
        return f.read().split()


class TestFrozenAppIds(unittest.TestCase):
    def test_non_empty(self):
        self.assertTrue(load_frozen_app_ids())

    def test_all_digits(self):
        self.assertTrue(all(app_id.isdigit() for app_id in load_frozen_app_ids()))

    def test_unique(self):
        app_ids = load_frozen_app_ids()
        self.assertEqual(len(app_ids), len(set(app_ids)))

    def test_sorted_numerically(self):
        app_ids = load_frozen_app_ids()
        self.assertEqual(app_ids, sorted(app_ids, key=int))


class TestFeatureFiles(unittest.TestCase):
    def test_valid_schema(self):
        for filename in FEATURE_FILES:
            with self.subTest(filename=filename):
                features = load_features(filename)
                self.assertTrue(features)
                for query_app_id, entry in features.items():
                    self.assertTrue(query_app_id.isdigit())
                    self.assertEqual(set(entry), {'app_id', 'similarity'})
                    self.assertTrue(entry['app_id'].isdigit())
                    self.assertNotEqual(entry['app_id'], query_app_id)
                    self.assertIsInstance(entry['similarity'], float)
                    self.assertGreaterEqual(entry['similarity'], 0.0)
                    self.assertLessEqual(entry['similarity'], 1.0)

    def test_same_queries_in_all_files(self):
        key_sets = [set(load_features(filename)) for filename in FEATURE_FILES]
        self.assertTrue(all(keys == key_sets[0] for keys in key_sets))

    def test_queries_match_frozen_app_ids(self):
        frozen_app_ids = set(load_frozen_app_ids())
        for filename in FEATURE_FILES:
            with self.subTest(filename=filename):
                self.assertEqual(set(load_features(filename)), frozen_app_ids)


class TestManifest(unittest.TestCase):
    def test_manifest_matches_data_files(self):
        with open(DATA_FOLDER / 'manifest.json') as f:
            manifest = json.load(f)
        listed_files = {entry['path'] for entry in manifest['files']}
        expected_files = set(FEATURE_FILES) | {'frozen_app_ids.txt'}
        self.assertEqual(listed_files, expected_files)
        for entry in manifest['files']:
            with self.subTest(path=entry['path']):
                path = DATA_FOLDER / entry['path']
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(digest, entry['sha256'])
                if entry['path'].endswith('.json'):
                    self.assertEqual(len(load_features(entry['path'])), entry['entries'])
                else:
                    self.assertEqual(len(load_frozen_app_ids()), entry['entries'])


if __name__ == '__main__':
    unittest.main()
