#!/usr/bin/env python3
"""Backstage must run the customized core-portal image, not the scaffold (#279).

``ghcr.io/digiorg/core-portal:48d262e`` is core-portal's **initial commit**
(2026-04-18) — the stock Backstage scaffold, before the DigiOrg theme
(commit ``9077fa3``) and the TeraSky Crossplane plugins (commits ``42bc40e``/
``c74fe7c``/``b77e94a``) were added. Pinning it explained why the deployed UI
looked unstyled/uncustomized.

The Issue #391 S6 producer candidate ``90b3e0bf8a9272475d5584fbdc887e5da467641c``
was merged in core-portal PR #16 as ``f48523c4c53166fa7ad2f0214828b81160f44cf0``
and published by push run 50160262270. The GHCR OCI index and linux/amd64
and linux/arm64 manifest/config digests were verified; both image revision
labels identify that canonical merge.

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
# verified against PR #17's canonical merge and publish run.
EXPECTED_IMAGE = (
    "ghcr.io/digiorg/core-portal:83629df"
    "@sha256:712b8a5a0773c6e1baaca61831fd8de44f729f0f64fe4aa0728b7c32b6545c01"
)
INITIAL_SCAFFOLD_COMMIT = "48d262e"
PRODUCT_COMMIT = "c0add7f3b1efb5fb6e9753e484bae3491aa8550d"
MERGE_COMMIT = "83629df5b1675458a0e68a72968779225457e8fa"
PUBLISH_RUN = "50548451463"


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
        current_rows = [line for line in doc.splitlines() if line.startswith("| `ghcr.io/digiorg/core-portal` |")]
        self.assertEqual(len(current_rows), 1)
        self.assertIn(f"`{EXPECTED_IMAGE}`", current_rows[0])
        for provenance in (
            EXPECTED_IMAGE,
            "Issue #301",
            "PR #12",
            "Issue #386",
            "PR #14",
            "Issue #389",
            "PR #15",
            "Issue #391",
            "PR #16",
            "PR #17",
            "90b3e0bf8a9272475d5584fbdc887e5da467641c",
            "f48523c4c53166fa7ad2f0214828b81160f44cf0",
            "50160262270",
            "ghcr.io/digiorg/core-portal:f48523c@sha256:7c50433c5631a51fbc6ee5a69418a8fadf94350a0cbf787dd83770be5747cd2f",
            "1f534286d9ff353a9e83efc6d9a9de07a29d7b96",
            "73f9bde891d6708692698e6d339e30c178b146a5",
            "49132561194",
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
