"""A picked curve's label follows the curve: renaming its sketch shows on the next load."""
import unittest
from tests import fusion_stub

fusion_stub.all_node_classes()

from backend.handlers.persistence_handler import PersistenceHandler  # noqa: E402


class FakeDesign:
    def __init__(self, entities):
        self.entities = entities

    def findEntityByToken(self, token):
        return [self.entities[token]] if token in self.entities else []


class FakeSelection:
    """Builds a label from the curve as it is now, like SelectionHandler._try_extract_curve."""
    def _try_extract_curve(self, entity):
        return {'entity_token': 'other', 'display_name': 'SketchFittedSpline (%s)' % entity['sketch'],
                'sketch_name': entity['sketch'], 'curve_type': 'sketch_curve'}


def make_handler(entities):
    handler = PersistenceHandler.__new__(PersistenceHandler)
    handler.app = fusion_stub.FakeApp()
    handler.core = type('Core', (), {'handlers': {'selection': FakeSelection()}})()
    handler._active_design = lambda: FakeDesign(entities)
    return handler


def curve(token, sketch):
    return {'entity_token': token, 'curve_type': 'sketch_curve', 'sketch_name': sketch,
            'display_name': 'SketchFittedSpline (%s)' % sketch}


def response(*values):
    return {'reactFlowStates': [{'nodes': [
        {'id': 'n%d' % k, 'data': {'currentInputs': {'curve': v, 'value': 10}}} for k, v in enumerate(values)]}]}


class SelectionNameTests(unittest.TestCase):
    def test_a_renamed_sketch_shows_its_new_name(self):
        handler = make_handler({'tok': {'sketch': 'splineSketch-2'}})
        result = handler._refresh_selection_names(response(curve('tok', 'splineSketch')))
        value = result['reactFlowStates'][0]['nodes'][0]['data']['currentInputs']['curve']
        self.assertEqual(value['display_name'], 'SketchFittedSpline (splineSketch-2)')
        self.assertEqual(value['sketch_name'], 'splineSketch-2')
        self.assertEqual(value['entity_token'], 'tok')      # the pick itself is kept

    def test_a_curve_that_is_gone_keeps_what_was_stored(self):
        handler = make_handler({})
        result = handler._refresh_selection_names(response(curve('gone', 'splineSketch')))
        value = result['reactFlowStates'][0]['nodes'][0]['data']['currentInputs']['curve']
        self.assertEqual(value['display_name'], 'SketchFittedSpline (splineSketch)')

    def test_other_inputs_are_left_alone(self):
        handler = make_handler({'tok': {'sketch': 'new'}})
        result = handler._refresh_selection_names(response(curve('tok', 'old')))
        self.assertEqual(result['reactFlowStates'][0]['nodes'][0]['data']['currentInputs']['value'], 10)


if __name__ == '__main__':
    unittest.main()
