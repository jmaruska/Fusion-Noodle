"""Picks follow what they picked: renamed sketches and bodies show their new names on the next
load, and older body picks that hold only names gain a token."""
import unittest
from tests import fusion_stub

fusion_stub.all_node_classes()

from backend.handlers.persistence_handler import PersistenceHandler  # noqa: E402


class FakeBody:
    def __init__(self, name, token):
        self.name, self.entityToken = name, token


class FakeComponent:
    def __init__(self, name, bodies):
        self.name, self.bRepBodies = name, bodies


class FakeDesign:
    def __init__(self, entities, components=()):
        self.entities, self.allComponents = entities, list(components)

    def findEntityByToken(self, token):
        return [self.entities[token]] if token in self.entities else []


class FakeSelection:
    """Builds labels from the entity as it is now, like SelectionHandler's extractors."""
    def _try_extract_curve(self, entity):
        return {'entity_token': 'other', 'display_name': 'SketchFittedSpline (%s)' % entity['sketch'],
                'sketch_name': entity['sketch'], 'curve_type': 'sketch_curve'}

    def _extract_point_info(self, entity):
        return {'entity_token': 'synthetic', 'point_token': 'other', 'point_name': 'Point in %s' % entity['sketch'],
                'display_name': 'Sketch Point (%s)' % entity['sketch'], 'x': 1.0}

    def _extract_surface_info(self, entity):
        return {'entity_token': 99, 'face_token': 'other', 'display_name': 'Face on %s' % entity['body'],
                'body_name': entity['body'], 'component_name': 'Root', 'surface_type': 'Plane', 'area': 4.0}

    def _extract_body_info(self, body):
        return {'entity_token': 'Root::%s' % body.name, 'body_token': body.entityToken, 'display_name': body.name,
                'body_name': body.name, 'volume': 8.0, 'face_count': 6, 'component_name': 'Root'}


def make_handler(design):
    handler = PersistenceHandler.__new__(PersistenceHandler)
    handler.app = fusion_stub.FakeApp()
    handler.core = type('Core', (), {'handlers': {'selection': FakeSelection()}})()
    handler._active_design = lambda: design
    return handler


def refreshed(handler, value):
    response = {'reactFlowStates': [{'nodes': [{'id': 'n', 'data': {'currentInputs': {'pick': value, 'value': 10}}}]}]}
    inputs = handler._refresh_selection_names(response)['reactFlowStates'][0]['nodes'][0]['data']['currentInputs']
    return inputs['pick'], inputs


def curve(token, sketch):
    return {'entity_token': token, 'curve_type': 'sketch_curve', 'sketch_name': sketch,
            'display_name': 'SketchFittedSpline (%s)' % sketch}


class SelectionNameTests(unittest.TestCase):
    def test_a_renamed_sketch_shows_its_new_name(self):
        value, _ = refreshed(make_handler(FakeDesign({'tok': {'sketch': 'splineSketch-2'}})), curve('tok', 'splineSketch'))
        self.assertEqual(value['display_name'], 'SketchFittedSpline (splineSketch-2)')
        self.assertEqual(value['sketch_name'], 'splineSketch-2')
        self.assertEqual(value['entity_token'], 'tok')      # the pick itself is kept

    def test_a_curve_that_is_gone_keeps_what_was_stored(self):
        value, _ = refreshed(make_handler(FakeDesign({})), curve('gone', 'splineSketch'))
        self.assertEqual(value['display_name'], 'SketchFittedSpline (splineSketch)')

    def test_other_inputs_are_left_alone(self):
        _, inputs = refreshed(make_handler(FakeDesign({'tok': {'sketch': 'new'}})), curve('tok', 'old'))
        self.assertEqual(inputs['value'], 10)

    def test_a_point_shows_its_sketchs_new_name_and_keeps_its_ids(self):
        point = {'entity_token': 'sketch_point_Old_3', 'point_token': 'ptok', 'point_type': 'sketch',
                 'point_name': 'Point in Old', 'display_name': 'Sketch Point (Old)', 'x': 0.0}
        value, _ = refreshed(make_handler(FakeDesign({'ptok': {'sketch': 'New'}})), point)
        self.assertEqual(value['display_name'], 'Sketch Point (New)')
        self.assertEqual((value['entity_token'], value['point_token'], value['x']), ('sketch_point_Old_3', 'ptok', 0.0))

    def test_a_surface_gets_a_readable_label(self):
        face = {'entity_token': 12, 'face_token': 'ftok', 'display_name': 'face12', 'body_name': 'Body1',
                'surface_type': 'Plane'}
        value, _ = refreshed(make_handler(FakeDesign({'ftok': {'body': 'Panel'}})), face)
        self.assertEqual(value['display_name'], 'Face on Panel')
        self.assertEqual((value['entity_token'], value['face_token']), (12, 'ftok'))

    def test_a_renamed_body_is_found_by_its_token(self):
        body = {'entity_token': 'Root::Body1', 'body_token': 'btok', 'display_name': 'Body1', 'body_name': 'Body1',
                'component_name': 'Root', 'volume': 8.0, 'face_count': 6}
        value, _ = refreshed(make_handler(FakeDesign({'btok': FakeBody('Bracket', 'btok')})), body)
        self.assertEqual((value['body_name'], value['display_name'], value['entity_token']),
                         ('Bracket', 'Bracket', 'Root::Bracket'))

    def test_an_older_body_pick_gains_a_token(self):
        body = {'entity_token': 'Root::Body1', 'display_name': 'Body1', 'body_name': 'Body1',
                'component_name': 'Root', 'volume': 8.0, 'face_count': 6}
        design = FakeDesign({}, [FakeComponent('Root', [FakeBody('Body1', 'btok')])])
        value, _ = refreshed(make_handler(design), body)
        self.assertEqual(value['body_token'], 'btok')

    def test_a_failed_extraction_changes_nothing(self):
        handler = make_handler(FakeDesign({'btok': FakeBody('Bracket', 'btok')}))
        handler.core.handlers['selection']._extract_body_info = lambda body: {'entity_token': 'unknown', 'display_name': 'Unknown Body'}
        body = {'entity_token': 'Root::Body1', 'body_token': 'btok', 'display_name': 'Body1', 'body_name': 'Body1',
                'component_name': 'Root', 'volume': 8.0, 'face_count': 6}
        value, _ = refreshed(handler, body)
        self.assertEqual(value['display_name'], 'Body1')


if __name__ == '__main__':
    unittest.main()
