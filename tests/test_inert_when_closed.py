"""With the palette closed, Noodle stays quiet: a document switch reloads nothing."""
import unittest
from tests import fusion_stub
fusion_stub.install()

from backend.handlers.persistence_handler import PersistenceHandler  # noqa: E402


class _Doc:
    def __init__(self, name):
        self.name = name


class _Core:
    def __init__(self, palette_open, doc_name):
        self.palette_open = palette_open
        self.fusion_app = type('App', (), {'activeDocument': _Doc(doc_name)})()
        self.design = None
        self.base_feature = None

    def _check_design(self):
        pass


def make(palette_open, doc_name, last_id=None):
    handler = PersistenceHandler.__new__(PersistenceHandler)
    handler.app = fusion_stub.FakeApp()
    handler.core = _Core(palette_open, doc_name)
    handler.context = {}
    handler._last_document_id = last_id
    handler.reloads = 0
    handler._document_key = lambda design: None
    handler._document_switch = lambda data: setattr(handler, 'reloads', handler.reloads + 1)
    return handler


class DocumentSwitchTests(unittest.TestCase):
    def test_a_switch_with_the_palette_closed_reloads_nothing_but_is_remembered(self):
        handler = make(palette_open=False, doc_name='B', last_id='name:A')
        handler._on_document_activated(None)
        self.assertEqual(handler.reloads, 0)
        self.assertEqual(handler._last_document_id, 'name:B', 'a later switch back to A is still a switch')

    def test_a_switch_with_the_palette_open_reloads_it(self):
        handler = make(palette_open=True, doc_name='B', last_id='name:A')
        handler._on_document_activated(None)
        self.assertEqual(handler.reloads, 1)


if __name__ == '__main__':
    unittest.main()
