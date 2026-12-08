"""Bodies are named again after the Base Feature edit: Fusion drops copied bodies' names at finishEdit."""
import unittest
from tests import fusion_stub

fusion_stub.all_node_classes()

from backend.handlers.graph_handler import GraphHandler  # noqa: E402


class FakeBody:
    def __init__(self, name):
        self.name = name


class FakeBodies:
    def __init__(self, names):
        self.items = [FakeBody(n) for n in names]

    def item(self, index):
        return self.items[index]

    @property
    def count(self):
        return len(self.items)


def make_handler():
    handler = GraphHandler.__new__(GraphHandler)
    handler.app = fusion_stub.FakeApp()
    return handler


class NamesAfterEditTests(unittest.TestCase):
    def test_bodies_get_their_names_back_by_position(self):
        bf = type('BF', (), {})()
        bf.bodies = FakeBodies(['Body2', 'Body3', 'box_1_000'])
        make_handler()._apply_names_after_edit(bf, [(0, 'body_instance_1_Body1'), (1, 'materializer_2_Body1_000')])
        self.assertEqual([b.name for b in bf.bodies.items], ['body_instance_1_Body1', 'materializer_2_Body1_000', 'box_1_000'])

    def test_a_missing_body_is_skipped(self):
        bf = type('BF', (), {})()
        bf.bodies = FakeBodies(['Body2'])
        make_handler()._apply_names_after_edit(bf, [(5, 'gone'), (0, 'kept')])
        self.assertEqual(bf.bodies.items[0].name, 'kept')


if __name__ == '__main__':
    unittest.main()
