"""
Basic tests for the building energy calculation objects.
"""

import unittest
from objects import Elements, Element, Materials, Building, Projects


class TestElements(unittest.TestCase):
    """Test the Elements class functionality."""

    def setUp(self):
        self.elements = Elements()

    def test_add_element(self):
        """Test adding an element."""
        self.elements.add_element("test_wall", "wall")
        self.assertIn("test_wall", self.elements.elements)
        self.assertEqual(self.elements.elements["test_wall"].type, "wall")

    def test_add_element_empty_name(self):
        """Test that empty names are rejected."""
        with self.assertRaises(Exception):
            self.elements.add_element("", "wall")

    def test_remove_element(self):
        """Test removing an element."""
        self.elements.add_element("test_wall", "wall")
        self.elements.remove_element("test_wall")
        self.assertNotIn("test_wall", self.elements.elements)


class TestElement(unittest.TestCase):
    """Test the Element class functionality."""

    def test_calculate_transmittance_wall(self):
        """Test thermal transmittance calculation for walls."""
        element = Element("test_wall", "wall")
        element.add_layer("brick", 0.2, 0.8)  # 20cm brick, λ=0.8 W/mK
        element.add_layer("insulation", 0.15, 0.04)  # 15cm insulation, λ=0.04 W/mK

        # Current implementation: R_total = R_si + sum(R_layers) = 0.17 + 0.25 + 3.75 = 4.17
        # U = 1/R_total ≈ 0.2398
        # Note: External resistance (R_se) is not included in current implementation
        expected_u = 1 / (0.17 + 0.2/0.8 + 0.15/0.04)  # 4.17
        self.assertAlmostEqual(element.transmittance, expected_u, places=3)

    def test_locked_element(self):
        """Test that locked elements cannot have layers added."""
        element = Element("window", "pre-configured", 2.1)  # Pre-made element
        with self.assertRaises(Exception):
            element.add_layer("glass", 0.01, 0.8)


class TestBuilding(unittest.TestCase):
    """Test the Building class functionality."""

    def test_add_room(self):
        """Test adding a room to a building."""
        building = Building("test_building", 15.0, -10.0)
        room = building.add_room("living_room", 0.5, 50.0, False, 25.0, 20.0)

        self.assertIn("living_room", building.rooms)
        self.assertEqual(room.name, "living_room")
        self.assertEqual(room.volume, 50.0)

    def test_add_room_empty_name(self):
        """Test that empty room names are rejected."""
        building = Building("test_building", 15.0, -10.0)
        with self.assertRaises(Exception):
            building.add_room("", 0.5, 50.0, False, 25.0, 20.0)


if __name__ == '__main__':
    unittest.main()