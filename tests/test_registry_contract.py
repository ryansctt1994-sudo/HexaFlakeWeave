"""Derived contract regressions; execute via the fail-closed full smoke runner."""
from dataclasses import replace
from itertools import repeat
import unittest

from src.registry import (FlatRegistry, MicroRegistry, MAX_EDGES, MAX_LOOKUP,
                          address_to_code, code_to_address, fixture)


class RegistryContract(unittest.TestCase):
    def setUp(self):
        self.rows = fixture(64)

    def test_noncanonical_digits_and_depth(self):
        for addr in ((1, (True, 0)), (1, (1.0, 0)), (1, ([], 0))):
            with self.subTest(addr=addr), self.assertRaises(ValueError):
                address_to_code(addr)
        with self.assertRaises(ValueError):
            address_to_code((1, (1, 0)), True)

    def test_noninteger_relation_ids(self):
        for registry in (FlatRegistry, MicroRegistry):
            for alias in (True, 1.0):
                rows = list(self.rows)
                rows[1] = replace(rows[1], relation_id=alias)
                with self.subTest(registry=registry, alias=alias), self.assertRaises(ValueError):
                    registry(rows)

    def test_invalid_key_before_hashing(self):
        for registry in (FlatRegistry, MicroRegistry):
            row = replace(self.rows[0], source=(4, ([], 0), *((0, 0),)*3))
            with self.assertRaises(ValueError):
                registry((row,))

    def test_bounded_iterators(self):
        for registry in (FlatRegistry, MicroRegistry):
            seen = []
            def oversized():
                for i in range(MAX_EDGES + 2):
                    seen.append(i)
                    yield self.rows[0]
            with self.assertRaisesRegex(ValueError, 'BAD_REGISTRY_SIZE_OR_TYPE'):
                registry(oversized())
            self.assertEqual(len(seen), MAX_EDGES + 1)
            reg = registry(self.rows)
            with self.assertRaisesRegex(ValueError, 'INVALID_LOOKUP_COUNT'):
                reg.resolve(repeat(self.rows[0].key, MAX_LOOKUP + 1))

    def test_lookup_rejects_aliases(self):
        for registry in (FlatRegistry, MicroRegistry):
            reg = registry(self.rows)
            source, target, channel = self.rows[1].key
            for key in ((source, target, True), (source, target, float(channel)),
                        ((4, (False, 0), *source[2:]), target, channel)):
                with self.subTest(key=key), self.assertRaises(ValueError):
                    reg.resolve([key])
            with self.assertRaises(KeyError):
                reg.resolve([(source, target, 10000)])
            self.assertEqual(reg.resolve([self.rows[1].key]), [1])

    def test_invalid_prefix(self):
        f, m = FlatRegistry(self.rows), MicroRegistry(self.rows)
        for call in (f.subtree_sorted, f.subtree_scan, m.subtree):
            for invalid in ((), None, (1, (True, 0))):
                with self.assertRaises(ValueError):
                    call(invalid)
            self.assertEqual(call((0,)), list(range(64)))

    def test_extra_identity_entry_detected(self):
        reg = MicroRegistry(self.rows)
        reg.identity[(code_to_address(0), code_to_address(1), 10000)] = 0
        with self.assertRaisesRegex(ValueError, 'IDENTITY_INDEX_CORRUPTED'):
            reg.check_consistency()
