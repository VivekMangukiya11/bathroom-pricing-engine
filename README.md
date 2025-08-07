# 🚿 Bathroom Pricing Engine

A smart pricing engine that transforms voice transcripts into structured renovation quotes using modular Python logic.

## 🚀 How to Run the Code

### Prerequisites
- Python 3.7+
- No external dependencies required

### Quick Start
```bash
# Generate a quote from transcript
python pricing_engine.py

# Run tests
python tests/test_logic.py

# Run tests with verbose output
python -m unittest discover tests -v
```

### Usage Example
```python
from pricing_engine import BathroomPricingEngine

engine = BathroomPricingEngine()
transcript = "Renovate 4m² bathroom in Marseille. Replace toilet and install vanity."
quote = engine.generate_quote(transcript)
```

## 📊 Schema of Output JSON

The engine generates structured quotes with this schema:

```json
{
  "quote_id": "BATH-20231201-120000",
  "generated_at": "2023-12-01T12:00:00",
  "zone": "Bathroom",
  "city": "Marseille",
  "area_m2": 4.0,
  "budget_conscious": true,
  "tasks": [
    {
      "task_name": "replace toilet",
      "labor_cost": 135.0,
      "material_cost": 250.0,
      "estimated_duration": "0.4 day(s)",
      "vat_rate": 5.5,
      "vat_amount": 21.18,
      "margin": 77.0,
      "subtotal": 462.0,
      "total_price": 483.18,
      "confidence_score": 0.95,
      "complexity": "medium",
      "skill_required": "journeyman"
    }
  ],
  "summary": {
    "total_labor": 135.0,
    "total_materials": 250.0,
    "total_margin": 77.0,
    "total_vat": 21.18,
    "grand_total": 483.18
  },
  "global_confidence_score": 0.92,
  "confidence_flag": false,
  "confidence_level": "high",
  "estimated_total_duration": "0.4 days",
  "pricing_notes": [
    "Pricing optimized for budget-conscious client with reduced margins",
    "City-specific pricing applied for Marseille",
    "VAT rates applied according to French tax regulations"
  ]
}
```

## 💰 Explanation of Pricing/Margin Logic

### Labor Costs
- **City-based hourly rates**: Marseille (€45/h), Paris (€65/h), Lyon (€55/h), Toulouse (€50/h), Nice (€60/h)
- **Skill level multipliers**: Apprentice (0.8x), Journeyman (1.0x), Expert (1.3x)
- **Area adjustments**: Tasks scale with bathroom size (e.g., painting, tiling)
- **Complexity factors**: High-complexity tasks (plumbing) require expert skills

### Material Costs
- **City multipliers**: Paris (+30%), Lyon (+10%), Toulouse (+5%), Nice (+15%)
- **Area-based scaling**: Paint and tiles adjust based on bathroom size
- **Quality optimization**: Budget-conscious clients get cost-effective materials

### VAT Rates (French Compliance)
- **5.5%**: Plumbing and sanitary installations (accessibility compliance)
- **20%**: General renovation and decorative work

### Margin Protection Logic
- **Base margins**: 15-25% based on task complexity
- **Budget adjustment**: 20% reduction for budget-conscious clients
- **Contractor protection**: Ensures sustainable margins for professional work

## 📝 Assumptions and Edge Cases Handled

### Assumptions
- Standard French bathroom layout and configuration
- Mid-range quality materials unless specified otherwise
- Licensed contractors with proper insurance
- 8-hour workdays, weather permitting
- Compliance with French building codes and regulations

### Edge Cases Handled
- **Very small bathrooms** (<2m²): Reduced confidence, minimum pricing thresholds
- **Unknown cities**: Fallback to nearest known city pricing
- **Unusual task combinations**: Default to standard renovation package
- **Budget constraints**: Automatic margin adjustments
- **Extreme area sizes**: Confidence scoring adjusts for outliers

## 🔮 How You'd Evolve This System Over Time

### Feedback Loops
- **Quote acceptance tracking**: Learn from accepted/rejected quotes
- **Price adjustment history**: Track actual vs. estimated costs
- **Client satisfaction metrics**: Improve accuracy based on outcomes
- **Seasonal adjustments**: Adapt pricing based on market trends

### Vector Memory
- **pgvector integration**: Store quote embeddings for similarity matching
- **Chroma database**: Semantic search for similar past projects
- **Contextual learning**: Improve estimates based on project similarity
- **Pattern recognition**: Identify common renovation patterns

### Real-time Supplier Updates
- **API integrations**: Connect to Leroy Merlin, Brico Dépôt for live pricing
- **Material availability**: Real-time stock and delivery information
- **Price fluctuations**: Automatic adjustments for material cost changes
- **Regional suppliers**: Local pricing based on actual supplier data

## 🏗️ Architecture

```
bathroom-pricing-engine/
├── pricing_engine.py          # Main engine with transcript parsing
├── pricing_logic/
│   ├── material_db.py         # Material costs with city variations
│   ├── labor_calc.py          # Labor estimation with skill levels
│   └── vat_rules.py           # French VAT compliance
├── data/
│   ├── materials.json         # Material price database
│   └── price_templates.csv    # Task templates
├── output/
│   └── sample_quote.json      # Generated quote output
├── tests/
│   └── test_logic.py          # Comprehensive test suite
├── README.md                  # This documentation
└── LICENSE                    # MIT License
```

## 🧪 Testing

Run the complete test suite:
```bash
python tests/test_logic.py -v
```

**Test Coverage:**
- ✅ Labor calculation with city variations
- ✅ Material cost calculations  
- ✅ VAT compliance
- ✅ Transcript parsing
- ✅ Quote generation
- ✅ Confidence scoring
- ✅ Feedback system
- ✅ City pricing variations

## 📄 License

MIT License - see LICENSE file for details.

---

**Built for Donizo - Making renovation pricing transparent and reliable.** 