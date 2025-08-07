def estimate_labor(task_name, area_m2, city="Marseille"):
    """
    Estimate labor costs and duration with city-based pricing variations
    """
    # City-based hourly rates and multipliers
    city_data = {
        "marseille": {"base_rate": 45, "multiplier": 1.0},
        "paris": {"base_rate": 65, "multiplier": 1.4},
        "lyon": {"base_rate": 55, "multiplier": 1.2},
        "toulouse": {"base_rate": 50, "multiplier": 1.1},
        "nice": {"base_rate": 60, "multiplier": 1.3}
    }
    
    city_info = city_data.get(city.lower(), {"base_rate": 50, "multiplier": 1.0})
    base_rate = city_info["base_rate"]
    city_multiplier = city_info["multiplier"]
    
    # Task complexity and estimated hours
    task_estimates = {
        "remove old tiles": {
            "base_hours": 2,
            "area_factor": 0.5,  # More area = more time
            "complexity": "low",
            "skill_level": "apprentice"
        },
        "redo plumbing for shower": {
            "base_hours": 8,
            "area_factor": 0.1,  # Minimal area impact
            "complexity": "high",
            "skill_level": "expert"
        },
        "replace toilet": {
            "base_hours": 3,
            "area_factor": 0.0,  # No area impact
            "complexity": "medium",
            "skill_level": "journeyman"
        },
        "install vanity": {
            "base_hours": 4,
            "area_factor": 0.0,  # No area impact
            "complexity": "medium",
            "skill_level": "journeyman"
        },
        "repaint walls": {
            "base_hours": 3,
            "area_factor": 0.3,  # Area affects time
            "complexity": "low",
            "skill_level": "apprentice"
        },
        "lay new ceramic floor tiles": {
            "base_hours": 6,
            "area_factor": 0.4,  # Area significantly affects time
            "complexity": "medium",
            "skill_level": "journeyman"
        }
    }
    
    task_info = task_estimates.get(task_name, {
        "base_hours": 2,
        "area_factor": 0.0,
        "complexity": "low",
        "skill_level": "apprentice"
    })
    
    # Calculate hours based on area and complexity
    base_hours = task_info["base_hours"]
    area_hours = task_info["area_factor"] * area_m2
    total_hours = base_hours + area_hours
    
    # Apply skill level multiplier
    skill_multipliers = {
        "apprentice": 0.8,
        "journeyman": 1.0,
        "expert": 1.3
    }
    skill_multiplier = skill_multipliers.get(task_info["skill_level"], 1.0)
    
    # Calculate total labor cost
    adjusted_hours = total_hours * skill_multiplier
    labor_cost = adjusted_hours * base_rate * city_multiplier
    
    # Convert to days (8 hours per day)
    duration_days = adjusted_hours / 8
    
    return round(labor_cost, 2), round(duration_days, 1)

def get_labor_breakdown(task_name, area_m2, city="Marseille"):
    """
    Get detailed labor breakdown for transparency
    """
    labor_cost, duration = estimate_labor(task_name, area_m2, city)
    
    city_data = {
        "marseille": {"base_rate": 45},
        "paris": {"base_rate": 65},
        "lyon": {"base_rate": 55},
        "toulouse": {"base_rate": 50},
        "nice": {"base_rate": 60}
    }
    
    hourly_rate = city_data.get(city.lower(), {"base_rate": 50})["base_rate"]
    
    return {
        "hourly_rate": hourly_rate,
        "estimated_hours": round(labor_cost / hourly_rate, 1),
        "duration_days": duration,
        "city_multiplier": city_data.get(city.lower(), {"base_rate": 50})["base_rate"] / 50
    }
