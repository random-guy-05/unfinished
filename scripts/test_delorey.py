import unittest

from process_delorey import heart_donors


class SampleMetadataTests(unittest.TestCase):
    def test_filter_whole_records(self):
        metadata = """^SAMPLE
tissue: heart
cellbender counts
sampleID: H-1
donor: D45
^SAMPLE
tissue: lung
cellbender counts
sampleID: L-1
donor: D99"""
        self.assertEqual(heart_donors(metadata), {"H-1": "D45"})

    def test_missing_donor(self):
        with self.assertRaisesRegex(ValueError, "donor"):
            heart_donors("^SAMPLE\ntissue: heart\ncellbender counts\nsampleID: H-1")
