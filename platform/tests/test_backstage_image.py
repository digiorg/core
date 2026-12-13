#!/usr/bin/env python3
"""Backstage must run the customized core-portal image, not the scaffold (#279).

``ghcr.io/digiorg/core-portal:48d262e`` is core-portal's **initial commit**
(2026-04-18) — the stock Backstage scaffold, before the DigiOrg theme
(commit ``9077fa3``) and the TeraSky Crossplane plugins (commits ``42bc40e``/
``c74fe7c``/``b77e94a``) were added. Pinning it explained why the deployed UI
looked unstyled/uncustomized.

The current Issue #389 producer candidate ``1f534286d9ff353a9e83efc6d9a9de07a29d7b96``
was merged in core-portal PR #15 as ``73f9bde891d6708692698e6d339e30c178b146a5``
and published by push run 49132561194. On 2026-12-13 the GHCR OCI index and
linux/amd64 and linux/arm64 manifest/config digests were verified; both image
revision labels identify that canonical merge.

Pure python3 + PyYAML, no cluster/network access::

    python3 platform/tests/test_backstage_image.py
"""
import os
import re
import unittest

import yaml

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEPLOYMENT = os.path.join(REPO_ROOT, "platform", "base", "backstage", "deployment.yaml")
VERSIONS_DOC = os.path.join(REPO_ROOT, "docs", "guides", "platform-versions.md")

# GHCR OCI index and linux/amd64 + linux/arm64 manifest/config digests
# verified 2026-12-13 against PR #15's canonical merge and publish run.
EXPECTED_IMAGE = (
    "ghcr.io/digiorg/core-portal:73f9bde"
    "@sha256:851c8ef959b72dad8041d1f272b87b459ffc471867943789c86f50d8f34f3953"
)
INITIAL_SCAFFOLD_COMMIT = "48d262e"
PRODUCT_COMMIT = "1f534286d9ff353a9e83efc6d9a9de07a29d7b96"
MERGE_COMMIT = "73f9bde891d6708692698e6d339e30c178b146a5"
PUBLISH_RUN = "49132561194"


def _backstage_container():
    with open(DEPLOYMENT, encoding="utf-8") as fh:
        deployment = yaml.safe_load(fh)
    containers = deployment["spec"]["template"]["spec"]["containers"]
    return next(c for c in containers if c["name"] == "backstage")


class BackstageImageProvenanceTest(unittest.TestCase):
    def test_pinned_to_current_customized_release_with_digest(self):
        image = _backstage_container()["image"]
        self.assertEqual(image, EXPECTED_IMAGE)

    def test_not_pinned_to_initial_scaffold_commit(self):
        image = _backstage_container()["image"]
        self.assertNotIn(INITIAL_SCAFFOLD_COMMIT, image)

    def test_not_floating(self):
        image = _backstage_container()["image"]
        tag = image.split("@")[0].split(":")[-1]
        self.assertNotIn(tag, ("latest", "main", "master"))
        self.assertRegex(image, r"@sha256:[0-9a-f]{64}$")

    def test_versions_doc_updated(self):
        with open(VERSIONS_DOC, encoding="utf-8") as fh:
            doc = fh.read()
        self.assertIn("core-portal", doc)
        self.assertNotIn("core-portal` | 48d262e", doc)
        for provenance in (
            EXPECTED_IMAGE,
            "Issue #301",
            "PR #12",
            "Issue #386",
            "PR #14",
            "Issue #389",
            "PR #15",
            "801c76a03511d42ff3af83aee8c27ec5dbff8316",
            "adc549786826c0d09877ed73719a1993f6e41a6d",
            "46154664357",
            "2026-12-13",
            PRODUCT_COMMIT,
            MERGE_COMMIT,
            PUBLISH_RUN,
            "2026-08-08",
            "2026-11-28",
        ):
            self.assertIn(provenance, doc)


if __name__ == "__main__":
    unittest.main(verbosity=2)
