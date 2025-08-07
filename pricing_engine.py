import json
import os
import re
from datetime import datetime
from pricing_logic.material_db import get_material_cost, get_material_breakdown
from pricing_logic.labor_calc import estimate_labor, get_labor_breakdown
from pricing_logic.vat_rules import get_vat_rate, get_vat_breakdown

class BathroomPricingEngine:
    def __init__(self):
        self.feedback_memory = []
        self.confidence_thresholds = {
            "high": 0.8,
            "medium": 0.6,
            "low": 0.4
        }
        
    def parse_transcript(self, transcript):
        """
        Parse voice transcript to extract renovation requirements
        """
        transcript = transcript.lower()
        
        # Extract area
        area_match = re.search(r'(\d+(?:\.\d+)?)\s*m²', transcript)
        area = float(area_match.group(1)) if area_match else 4.0
        
        # Extract city
        cities = ["marseille", "paris", "lyon", "toulouse", "nice"]
        city = "marseille"  # default
        for c in cities:
            if c in transcript:
                city = c
                break
        
        # Extract tasks based on keywords
        task_keywords = {
            "remove old tiles": ["remove", "old", "tiles", "demolition"],
            "redo plumbing for shower": ["redo", "plumbing", "shower", "pipe"],
            "replace toilet": ["replace", "toilet", "wc"],
            "install vanity": ["install", "vanity", "sink", "cabinet"],
            "repaint walls": ["repaint", "paint", "walls"],
            "lay new ceramic floor tiles": ["lay", "new", "ceramic", "floor", "tiles"]
        }
        
        detected_tasks = []
        for task, keywords in task_keywords.items():
            if any(keyword in transcript for keyword in keywords):
                detected_tasks.append(task)
        
        # If no tasks detected, use default bathroom renovation tasks
        if not detected_tasks:
            detected_tasks = [
                "remove old tiles",
                "redo plumbing for shower", 
                "replace toilet",
                "install vanity",
                "repaint walls",
                "lay new ceramic floor tiles"
            ]
        
        # Extract budget consciousness
        budget_conscious = any(word in transcript for word in ["budget", "cheap", "affordable", "economical"])
        
        return {
            "area_m2": area,
            "city": city.title(),
            "tasks": detected_tasks,
            "budget_conscious": budget_conscious,
            "parsed_at": datetime.now().isoformat()
        }
    
    def calculate_margin(self, base_price, task_name, budget_conscious=False):
        """
        Calculate appropriate margin based on task complexity and budget constraints
        """
        # Base margins by task complexity
        base_margins = {
            "remove old tiles": 0.15,  # Low complexity
            "redo plumbing for shower": 0.25,  # High complexity
            "replace toilet": 0.20,  # Medium complexity
            "install vanity": 0.20,  # Medium complexity
            "repaint walls": 0.15,  # Low complexity
            "lay new ceramic floor tiles": 0.22  # Medium-high complexity
        }
        
        margin_rate = base_margins.get(task_name, 0.20)
        
        # Adjust for budget consciousness
        if budget_conscious:
            margin_rate *= 0.8  # Reduce margin for budget-conscious clients
        
        return round(base_price * margin_rate, 2)
    
    def calculate_confidence_score(self, task_name, labor_cost, material_cost, area_m2, city):
        """
        Calculate confidence score based on various factors
        """
        confidence = 1.0
        
        # Reduce confidence for edge cases
        if area_m2 < 2 or area_m2 > 20:
            confidence *= 0.8
        
        # Reduce confidence for unknown cities
        known_cities = ["marseille", "paris", "lyon", "toulouse", "nice"]
        if city.lower() not in known_cities:
            confidence *= 0.9
        
        # Reduce confidence for very low or high costs
        total_cost = labor_cost + material_cost
        if total_cost < 50:
            confidence *= 0.7
        elif total_cost > 2000:
            confidence *= 0.8
        
        # Boost confidence for standard tasks
        standard_tasks = ["replace toilet", "install vanity", "repaint walls"]
        if task_name in standard_tasks:
            confidence *= 1.1
        
        return min(round(confidence, 2), 1.0)
    
    def generate_quote(self, transcript):
        """
        Generate comprehensive renovation quote from transcript
        """
        # Parse transcript
        parsed_data = self.parse_transcript(transcript)
        
        task_quotes = []
        total_labor = 0
        total_materials = 0
        total_margin = 0
        total_vat = 0
        confidence_scores = []
        
        for task in parsed_data["tasks"]:
            # Calculate costs
            labor_cost, duration_days = estimate_labor(
                task, 
                parsed_data["area_m2"], 
                parsed_data["city"]
            )
            material_cost = get_material_cost(
                task, 
                parsed_data["area_m2"], 
                parsed_data["city"]
            )
            
            # Calculate VAT
            vat_breakdown = get_vat_breakdown(task, labor_cost + material_cost, parsed_data["city"])
            
            # Calculate margin
            base_price = labor_cost + material_cost
            margin = self.calculate_margin(
                base_price, 
                task, 
                parsed_data["budget_conscious"]
            )
            
            # Calculate total price
            subtotal = base_price + margin
            vat_amount = vat_breakdown["vat_amount"]
            total_price = subtotal + vat_amount
            
            # Calculate confidence
            confidence = self.calculate_confidence_score(
                task, labor_cost, material_cost, 
                parsed_data["area_m2"], parsed_data["city"]
            )
            
            # Build task quote
            task_quote = {
                "task_name": task,
                "labor_cost": round(labor_cost, 2),
                "material_cost": round(material_cost, 2),
                "estimated_duration": f"{duration_days:.1f} day(s)",
                "vat_rate": vat_breakdown["vat_rate"],
                "vat_amount": vat_amount,
                "margin": margin,
                "subtotal": round(subtotal, 2),
                "total_price": round(total_price, 2),
                "confidence_score": confidence,
                "complexity": self.get_task_complexity(task),
                "skill_required": self.get_skill_level(task)
            }
            
            task_quotes.append(task_quote)
            
            # Accumulate totals
            total_labor += labor_cost
            total_materials += material_cost
            total_margin += margin
            total_vat += vat_amount
            confidence_scores.append(confidence)
        
        # Calculate global confidence
        global_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.8
        
        # Build final quote
        quote = {
            "quote_id": f"BATH-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "zone": "Bathroom",
            "city": parsed_data["city"],
            "area_m2": parsed_data["area_m2"],
            "budget_conscious": parsed_data["budget_conscious"],
            "tasks": task_quotes,
            "summary": {
                "total_labor": round(total_labor, 2),
                "total_materials": round(total_materials, 2),
                "total_margin": round(total_margin, 2),
                "total_vat": round(total_vat, 2),
                "grand_total": round(total_labor + total_materials + total_margin + total_vat, 2)
            },
            "global_confidence_score": round(global_confidence, 2),
            "confidence_flag": global_confidence < self.confidence_thresholds["medium"],
            "confidence_level": self.get_confidence_level(global_confidence),
            "estimated_total_duration": f"{sum(float(t['estimated_duration'].split()[0]) for t in task_quotes):.1f} days",
            "pricing_notes": self.generate_pricing_notes(parsed_data, global_confidence)
        }
        
        return quote
    
    def get_task_complexity(self, task_name):
        """Get task complexity level"""
        complexities = {
            "remove old tiles": "low",
            "redo plumbing for shower": "high",
            "replace toilet": "medium",
            "install vanity": "medium",
            "repaint walls": "low",
            "lay new ceramic floor tiles": "medium"
        }
        return complexities.get(task_name, "medium")
    
    def get_skill_level(self, task_name):
        """Get required skill level for task"""
        skill_levels = {
            "remove old tiles": "apprentice",
            "redo plumbing for shower": "expert",
            "replace toilet": "journeyman",
            "install vanity": "journeyman",
            "repaint walls": "apprentice",
            "lay new ceramic floor tiles": "journeyman"
        }
        return skill_levels.get(task_name, "journeyman")
    
    def get_confidence_level(self, score):
        """Convert confidence score to level"""
        if score >= self.confidence_thresholds["high"]:
            return "high"
        elif score >= self.confidence_thresholds["medium"]:
            return "medium"
        else:
            return "low"
    
    def generate_pricing_notes(self, parsed_data, confidence):
        """Generate human-readable pricing notes"""
        notes = []
        
        if parsed_data["budget_conscious"]:
            notes.append("Pricing optimized for budget-conscious client with reduced margins")
        
        if confidence < self.confidence_thresholds["medium"]:
            notes.append("Lower confidence score - recommend on-site inspection for accurate pricing")
        
        if parsed_data["area_m2"] < 3:
            notes.append("Small bathroom - some tasks may have minimum pricing thresholds")
        
        notes.append(f"City-specific pricing applied for {parsed_data['city']}")
        notes.append("VAT rates applied according to French tax regulations")
        
        return notes
    
    def save_quote(self, quote, filename="sample_quote.json"):
        """Save quote to JSON file"""
        os.makedirs("output", exist_ok=True)
        filepath = os.path.join("output", filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(quote, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def add_feedback(self, quote_id, accepted, actual_price=None, notes=""):
        """Add feedback to improve future pricing (optional feature)"""
        feedback = {
            "quote_id": quote_id,
            "accepted": accepted,
            "actual_price": actual_price,
            "notes": notes,
            "timestamp": datetime.now().isoformat()
        }
        self.feedback_memory.append(feedback)
        
        # Note: Feedback persistence is optional and not part of core requirements
        # This method stores feedback in memory for the current session only

# Example usage
if __name__ == "__main__":
    # Sample transcript
    TRANSCRIPT = """
    Client wants to renovate a small 4m² bathroom. They'll remove the old tiles, 
    redo the plumbing for the shower, replace the toilet, install a vanity, 
    repaint the walls, and lay new ceramic floor tiles. Budget-conscious. 
    Located in Marseille.
    """
    
    # Initialize engine
    engine = BathroomPricingEngine()
    
    # Generate quote
    quote = engine.generate_quote(TRANSCRIPT)
    
    # Save quote
    filepath = engine.save_quote(quote)
    
    print(f"Quote generated and saved to: {filepath}")
    print(f"Total price: €{quote['summary']['grand_total']:.2f}")
    print(f"Confidence: {quote['confidence_level']} ({quote['global_confidence_score']:.2f})")
