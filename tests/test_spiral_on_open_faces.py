"""Surface Spiral on a face that doesn't go all the way round, such as a flat or lofted one."""

import math
import unittest

from tests import fusion_stub

fusion_stub.install()
from backend.utilities.surface_grid_generators import generate_surface_grid_pipeline  # noqa: E402

LENGTH, WIDTH = 10.0, 6.0


class Cylinder:
    """What Fusion's evaluator says about any part of a cylinder: V repeats every 2π."""

    def getParamAnomaly(self):
        return [True, (0.0, 0.0), (2 * math.pi, -math.pi), (), (), (True, False)]


def spiral(v_bounds=(0.0, WIDTH), strands=3, tilt=20.0, bias=1.0, position=0.5, evaluator=object()):
    points = generate_surface_grid_pipeline(
        count_u=8, count_v=strands, surface_evaluator=evaluator, u_bounds=(0.0, LENGTH), v_bounds=v_bounds,
        rotation_degrees=tilt, u_bias=bias, v_bias=bias, pos_v=position, array_type='spiral')
    return [(point[0], point[1]) for point in points]


class SpiralOnOpenFacesTests(unittest.TestCase):
    def test_every_instance_is_there_and_on_the_face(self):
        for tilt in (0.0, 20.0, 45.0, -30.0, 90.0):
            for bias in (0.0, 1.0):
                for position in (0.0, 0.5, 0.8):
                    points = spiral(tilt=tilt, bias=bias, position=position)
                    self.assertEqual(len(points), 24)
                    for u, v in points:
                        self.assertTrue(-1e-9 <= u <= LENGTH + 1e-9 and -1e-9 <= v <= WIDTH + 1e-9, (tilt, bias, u, v))

    def test_strands_run_the_whole_length(self):
        us = [u for u, _ in spiral()]
        self.assertAlmostEqual(min(us), 0.0)
        self.assertAlmostEqual(max(us), LENGTH)

    def test_untilted_strands_are_spaced_evenly_across_with_half_a_gap_at_the_sides(self):
        across = sorted({round(v, 6) for _, v in spiral(tilt=0.0)})
        self.assertEqual(across, [1.0, 3.0, 5.0])

    def test_a_full_cylinder_runs_past_its_seam(self):
        points = spiral(v_bounds=(0.0, 2 * math.pi), tilt=45.0, evaluator=Cylinder())
        self.assertEqual(len(points), 24)
        self.assertGreater(max(v for _, v in points), 2 * math.pi)

    def test_half_a_cylinder_is_open(self):
        for _, v in spiral(v_bounds=(0.0, math.pi), tilt=45.0, evaluator=Cylinder()):
            self.assertTrue(-1e-9 <= v <= math.pi + 1e-9)

    def test_a_flat_face_that_happens_to_be_two_pi_wide_is_open(self):
        for _, v in spiral(v_bounds=(0.0, 2 * math.pi), tilt=45.0):
            self.assertTrue(-1e-9 <= v <= 2 * math.pi + 1e-9)


if __name__ == '__main__':
    unittest.main()
