def get_vat_rate(task_name, city="Marseille"):
    """
    Get VAT rates based on French tax regulations and task type
    """
    # French VAT rates by task category
    vat_rates = {
        # Reduced rate (5.5%) for energy renovation and accessibility
        "redo plumbing for shower": 5.5,
        "replace toilet": 5.5,
        "install vanity": 5.5,
        
        # Standard rate (20%) for general renovation
        "remove old tiles": 20.0,
        "repaint walls": 20.0,
        "lay new ceramic floor tiles": 20.0
    }
    
    # Default to standard rate if task not found
    return vat_rates.get(task_name, 20.0)

def get_vat_breakdown(task_name, base_price, city="Marseille"):
    """
    Get detailed VAT breakdown for transparency
    """
    vat_rate = get_vat_rate(task_name, city)
    vat_amount = (vat_rate / 100) * base_price
    
    return {
        "vat_rate": vat_rate,
        "vat_amount": round(vat_amount, 2),
        "category": "reduced" if vat_rate < 20 else "standard",
        "explanation": get_vat_explanation(task_name, vat_rate)
    }

def get_vat_explanation(task_name, vat_rate):
    """
    Provide explanation for VAT rate applied
    """
    if vat_rate == 5.5:
        return "Reduced VAT rate applies to plumbing and sanitary installations for accessibility"
    elif vat_rate == 20.0:
        return "Standard VAT rate applies to general renovation and decorative work"
    else:
        return "Standard VAT rate applies"
