"""Service image contract: schema-level regression, not Kubernetes admission."""
import unittest
from pathlib import Path

import jsonschema
import yaml


XRD = Path(__file__).resolve().parents[2] / 'crossplane/xrds/application.yaml'


class ServiceImageContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = yaml.safe_load(XRD.read_text())
        cls.schema = source['spec']['versions'][0]['schema']['openAPIV3Schema']
        cls.service = cls.schema['properties']['spec']['properties']['services']['items']

    def accepts(self, **fields):
        value = {'name': 'api', 'port': 8080, **fields}
        return not list(jsonschema.Draft7Validator(self.service).iter_errors(value))

    def test_explicit_build_accepts_omitted_and_ignored_string_images(self):
        for fields in ({}, {'image': ''}, {'image': ' '}, {'image': 'image:v1'}):
            with self.subTest(fields=fields):
                self.assertTrue(self.accepts(build={'enabled': True}, **fields))

    def test_external_requires_nonempty_image_without_ascii_whitespace(self):
        for image in ('', ' ', 'a\tb', 'a\nb', 'a\vb', 'a\fb', 'a\rb'):
            with self.subTest(image=image):
                self.assertFalse(self.accepts(image=image))
        self.assertFalse(self.accepts())
        self.assertTrue(self.accepts(image='registry.example/app:v1'))
        self.assertTrue(self.accepts(image='image\u00a0tag'))

    def test_disabled_and_omitted_enabled_are_external(self):
        self.assertFalse(self.accepts(build={}))
        self.assertFalse(self.accepts(build={'enabled': False}))
        self.assertTrue(self.accepts(build={}, image='valid:v1'))
        self.assertTrue(self.accepts(build={'enabled': False}, image='valid:v1'))


if __name__ == '__main__':
    unittest.main()
