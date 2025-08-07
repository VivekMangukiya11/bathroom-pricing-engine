import json
import os

def get_material_cost(task_name, area_m2=4, city="Marseille"):
    """
    Get material costs with city-based pricing variations
    """
    # City multipliers for material costs
    city_multipliers = {
        "marseille": 1.0,
        "paris": 1.3,
        "lyon": 1.1,
        "toulouse": 1.05,
        "nice": 1.15
    }
    
    multiplier = city_multipliers.get(city.lower(), 1.0)
    
    # Base material costs per task
    base_prices = {
        "remove old tiles": 0,  # No materials needed for removal
        "redo plumbing for shower": 120,  # Pipes, fittings, shower head
        "replace toilet": 250,  # Toilet bowl, seat, wax ring
        "install vanity": 350,  # Vanity unit, sink, faucet
        "repaint walls": 45,  # Paint, primer, brushes
        "lay new ceramic floor tiles": 180  # Tiles, grout, adhesive
    }
    
    # Area-based adjustments for certain tasks
    area_adjustments = {
        "repaint walls": 0.8,  # Less paint needed for smaller area
        "lay new ceramic floor tiles": 1.0,  # Direct area correlation
        "remove old tiles": 0.7  # Less work for smaller area
    }
    
    base_cost = base_prices.get(task_name, 0)
    area_factor = area_adjustments.get(task_name, 1.0)
    
    # Apply area adjustment and city multiplier
    adjusted_cost = base_cost * area_factor * multiplier
    
    return round(adjusted_cost, 2)

def get_material_breakdown(task_name, area_m2=4):
    """
    Get detailed material breakdown for transparency
    """
    breakdowns = {
        "redo plumbing for shower": {
            "pipes": 40,
            "fittings": 30,
            "shower_head": 50
        },
        "replace toilet": {
            "toilet_bowl": 180,
            "seat": 30,
            "wax_ring": 15,
            "installation_kit": 25
        },
        "install vanity": {
            "vanity_unit": 200,
            "sink": 80,
            "faucet": 70
        },
        "repaint walls": {
            "paint": 25,
            "primer": 15,
            "brushes": 5
        },
        "lay new ceramic floor tiles": {
            "tiles": 120,
            "grout": 20,
            "adhesive": 25,
            "tools": 15
        }
    }
    
    return breakdowns.get(task_name, {})
