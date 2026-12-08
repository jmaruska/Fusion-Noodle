"""The 2D grid's plane: X follows world X where it can, so a Z-up grid doesn't turn its instances."""
import unittest
from tests import fusion_stub

NODES = fusion_stub.all_node_classes()
Grid = NODES['array_2d_grid']


def axes(x, y, z):
    return tuple(tuple(round(c, 6) + 0.0 for c in v) for v in Grid._grid_axes({'x': x, 'y': y, 'z': z}))


class GridAxesTests(unittest.TestCase):
    def test_z_up_is_the_world_frame(self):
        self.assertEqual(axes(0, 0, 1), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))

    def test_y_normal_keeps_x_along_world_x(self):
        self.assertEqual(axes(0, 1, 0), ((1, 0, 0), (0, 0, -1), (0, 1, 0)))

    def test_x_normal_uses_world_y(self):
        self.assertEqual(axes(1, 0, 0), ((0, 1, 0), (0, 0, 1), (1, 0, 0)))

    def test_axes_are_right_handed_and_unit_for_a_tilted_normal(self):
        x, y, z = Grid._grid_axes({'x': 0.3, 'y': -0.5, 'z': 0.8})
        cross = (x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0])
        for a, b in zip(cross, z):
            self.assertAlmostEqual(a, b)
        for v in (x, y):
            self.assertAlmostEqual(sum(c * c for c in v), 1.0)


if __name__ == '__main__':
    unittest.main()
