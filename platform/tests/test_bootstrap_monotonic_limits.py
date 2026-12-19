#!/usr/bin/env python3
"""Exercise the maintained bootstrap limit phase with real Nu and fake Docker."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SETUP = ROOT / "scripts/local-setup.nu"
NU = os.environ.get("NU_BIN") or shutil.which("nu")
NODE = "digiorg-core-dev-control-plane"
KEYS = ("vm.max_map_count", "fs.inotify.max_user_instances", "fs.inotify.max_user_watches")
MINIMA = (262144, 8192, 1048576)


def phase_source():
    text = SETUP.read_text()
    start = text.index('    let kind_node = $"($CLUSTER_NAME)-control-plane"', text.index('def "main bootstrap"'))
    end = text.index('    print $"(ansi green)✓ KinD node runtime limits configured', start)
    return text[start:end]


class BootstrapLimitsTest(unittest.TestCase):
    def run_phase(self, values, failure=""):
        self.assertIsNotNone(NU, "pinned Nushell must be available")
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "docker.log"
            log.touch()
            script = Path(tmp) / "phase.nu"
            stub = Path(tmp) / "docker"
            stub.write_text('''#!/bin/sh
printf '%s\\n' "$*" >> "$DOCKER_LOG"
[ "$1" = exec ] && [ "$2" = digiorg-core-dev-control-plane ] && [ "$3" = sysctl ] || exit 91
case "$4:$5" in
  -n:vm.max_map_count) value=$VM ;;
  -n:fs.inotify.max_user_instances) value=$INSTANCES ;;
  -n:fs.inotify.max_user_watches) value=$WATCHES ;;
  -w:vm.max_map_count=262144|-w:fs.inotify.max_user_instances=8192|-w:fs.inotify.max_user_watches=1048576) value=written ;;
  *) exit 92 ;;
esac
[ "$FAILURE" = "$4:$5" ] && exit 93
printf '%s\\n' "$value"
''')
            stub.chmod(0o755)
            script.write_text('let CLUSTER_NAME = "digiorg-core-dev"\n' + phase_source())
            env = dict(os.environ, DOCKER_LOG=str(log), PATH=tmp, FAILURE=failure,
                       VM=str(values[0]), INSTANCES=str(values[1]), WATCHES=str(values[2]))
            result = subprocess.run([NU, str(script)], env=env, text=True, capture_output=True)
            return result, log.read_text().splitlines()

    def assert_case(self, values, expected_writes):
        result, calls = self.run_phase(values)
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = []
        for key, minimum, write in zip(KEYS, MINIMA, expected_writes):
            expected.append(f"exec {NODE} sysctl -n {key}")
            if write:
                expected.append(f"exec {NODE} sysctl -w {key}={minimum}")
        self.assertEqual(calls, expected)

    def test_existing_higher_vm_is_never_lowered(self):
        self.assert_case((1048576, 128, 504999), (False, True, True))

    def test_below_minimum_raises_each_key(self):
        self.assert_case((1, 2, 3), (True, True, True))

    def test_equal_values_never_written(self):
        self.assert_case(MINIMA, (False, False, False))

    def test_above_values_never_written(self):
        self.assert_case(tuple(x + 1 for x in MINIMA), (False, False, False))

    def test_malformed_value_fails_before_write_or_later_keys(self):
        for value in ("", "-1", "12x", "1.5", "999999999999999999999999999999999999"):
            with self.subTest(value=value):
                result, calls = self.run_phase((value, 1, 1))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(calls, [f"exec {NODE} sysctl -n {KEYS[0]}"])

    def test_read_failure_stops_without_write(self):
        result, calls = self.run_phase((1, 1, 1), f"-n:{KEYS[0]}")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls, [f"exec {NODE} sysctl -n {KEYS[0]}"])

    def test_write_failure_stops_before_later_keys(self):
        result, calls = self.run_phase((1, 1, 1), f"-w:{KEYS[0]}={MINIMA[0]}")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls, [f"exec {NODE} sysctl -n {KEYS[0]}", f"exec {NODE} sysctl -w {KEYS[0]}={MINIMA[0]}"])


if __name__ == "__main__":
    unittest.main()
