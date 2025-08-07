import unittest
import json
import os
import sys

# Add the parent directory to the Python path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pricing_logic.labor_calc import estimate_labor, get_labor_breakdown
from pricing_logic.material_db import get_material_cost, get_material_breakdown
from pricing_logic.vat_rules import get_vat_rate, get_vat_breakdown
from pricing_engine import BathroomPricingEngine

class TestPricingLogic(unittest.TestCase):
    def setUp(self):
        self.engine = BathroomPricingEngine()
        
    def test_labor_calculation(self):
        """Test labor cost calculation with different cities"""
        # Test Marseille (base city)
        cost, duration = estimate_labor("redo plumbing for shower", 4, "Marseille")
        self.assertGreater(cost, 0)
        self.assertGreater(duration, 0)
        
        # Test Paris (higher cost city)
        cost_paris, duration_paris = estimate_labor("redo plumbing for shower", 4, "Paris")
        self.assertGreater(cost_paris, cost)  # Paris should be more expensive
        
    def test_material_costs(self):
        """Test material cost calculation"""
        # Test basic material cost
        cost = get_material_cost("replace toilet", 4, "Marseille")
        self.assertGreater(cost, 0)
        
        # Test city variation
        cost_paris = get_material_cost("replace toilet", 4, "Paris")
        self.assertGreater(cost_paris, cost)  # Paris should be more expensive
        
    def test_vat_calculation(self):
        """Test VAT rate calculation"""
        # Test reduced VAT for plumbing
        rate = get_vat_rate("redo plumbing for shower", "Marseille")
        self.assertEqual(rate, 5.5)
        
        # Test standard VAT for painting
        rate_paint = get_vat_rate("repaint walls", "Marseille")
        self.assertEqual(rate_paint, 20.0)
        
    def test_transcript_parsing(self):
        """Test transcript parsing functionality"""
        transcript = """
        Client wants to renovate a small 4m² bathroom. They'll remove the old tiles, 
        redo the plumbing for the shower, replace the toilet, install a vanity, 
        repaint the walls, and lay new ceramic floor tiles. Budget-conscious. 
        Located in Marseille.
        """
        
        parsed = self.engine.parse_transcript(transcript)
        
        self.assertEqual(parsed["area_m2"], 4.0)
        self.assertEqual(parsed["city"], "Marseille")
        self.assertTrue(parsed["budget_conscious"])
        self.assertIn("remove old tiles", parsed["tasks"])
        self.assertIn("redo plumbing for shower", parsed["tasks"])
        
    def test_quote_generation(self):
        """Test complete quote generation"""
        transcript = """
        Renovate 6m² bathroom in Paris. Need to replace toilet and install vanity. 
        Budget is tight.
        """
        
        quote = self.engine.generate_quote(transcript)
        
        # Check required fields
        self.assertIn("quote_id", quote)
        self.assertIn("zone", quote)
        self.assertIn("city", quote)
        self.assertIn("area_m2", quote)
        self.assertIn("tasks", quote)
        self.assertIn("summary", quote)
        self.assertIn("global_confidence_score", quote)
        
        # Check summary totals
        summary = quote["summary"]
        self.assertIn("total_labor", summary)
        self.assertIn("total_materials", summary)
        self.assertIn("total_margin", summary)
        self.assertIn("total_vat", summary)
        self.assertIn("grand_total", summary)
        
        # Check that totals are positive
        self.assertGreater(summary["grand_total"], 0)
        self.assertGreater(quote["global_confidence_score"], 0)
        
    def test_confidence_scoring(self):
        """Test confidence score calculation"""
        # Test normal case
        confidence = self.engine.calculate_confidence_score(
            "replace toilet", 300, 250, 4, "Marseille"
        )
        self.assertGreater(confidence, 0.5)
        self.assertLessEqual(confidence, 1.0)
        
        # Test edge case (very small area)
        confidence_small = self.engine.calculate_confidence_score(
            "replace toilet", 300, 250, 1, "Marseille"
        )
        self.assertLess(confidence_small, confidence)  # Should be lower confidence
        
    def test_margin_calculation(self):
        """Test margin calculation with budget constraints"""
        # Test normal margin
        margin = self.engine.calculate_margin(1000, "replace toilet", False)
        self.assertGreater(margin, 0)
        
        # Test budget-conscious margin (should be lower)
        margin_budget = self.engine.calculate_margin(1000, "replace toilet", True)
        self.assertLess(margin_budget, margin)
        
    def test_quote_saving(self):
        """Test quote saving functionality"""
        transcript = "Renovate 4m² bathroom in Lyon. Replace toilet."
        quote = self.engine.generate_quote(transcript)
        
        filepath = self.engine.save_quote(quote, "test_quote.json")
        
        # Check file exists
        self.assertTrue(os.path.exists(filepath))
        
        # Check file content
        with open(filepath, "r") as f:
            saved_quote = json.load(f)
        
        self.assertEqual(saved_quote["quote_id"], quote["quote_id"])
        
        # Clean up
        os.remove(filepath)
        
    def test_feedback_system(self):
        """Test feedback memory system"""
        quote_id = "BATH-20231201-120000"
        
        # Add feedback
        self.engine.add_feedback(quote_id, True, 1500, "Client accepted with minor adjustments")
        
        # Check feedback was added
        self.assertEqual(len(self.engine.feedback_memory), 1)
        feedback = self.engine.feedback_memory[0]
        self.assertEqual(feedback["quote_id"], quote_id)
        self.assertTrue(feedback["accepted"])
        self.assertEqual(feedback["actual_price"], 1500)
        
    def test_city_pricing_variations(self):
        """Test that different cities have different pricing"""
        cities = ["Marseille", "Paris", "Lyon", "Toulouse", "Nice"]
        base_costs = {}
        
        for city in cities:
            labor_cost, _ = estimate_labor("replace toilet", 4, city)
            material_cost = get_material_cost("replace toilet", 4, city)
            base_costs[city] = labor_cost + material_cost
        
        # Paris should be most expensive
        self.assertGreater(base_costs["Paris"], base_costs["Marseille"])
        
        # Lyon should be more expensive than Marseille
        self.assertGreater(base_costs["Lyon"], base_costs["Marseille"])
        
    def test_task_complexity_and_skill_levels(self):
        """Test task complexity and skill level assignments"""
        # Test high complexity task
        complexity = self.engine.get_task_complexity("redo plumbing for shower")
        self.assertEqual(complexity, "high")
        
        skill_level = self.engine.get_skill_level("redo plumbing for shower")
        self.assertEqual(skill_level, "expert")
        
        # Test low complexity task
        complexity = self.engine.get_task_complexity("repaint walls")
        self.assertEqual(complexity, "low")
        
        skill_level = self.engine.get_skill_level("repaint walls")
        self.assertEqual(skill_level, "apprentice")

if __name__ == '__main__':
    unittest.main()
