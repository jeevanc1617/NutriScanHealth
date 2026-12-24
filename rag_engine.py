import re
import logging
from models import FoodSafetyKnowledge

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def analyze_prescription(prescription_text):
    """
    Analyzes a prescription text to identify medications and medical conditions
    Returns a dictionary of restrictions
    """
    try:
        # Convert text to lowercase for easier matching
        text = prescription_text.lower()
        
        # Extract information
        medications = extract_medications(text)
        conditions = extract_conditions(text)
        allergies = extract_allergies(text)
        
        # Get food restrictions for each medication
        medication_restrictions = []
        for med in medications:
            risky_foods = FoodSafetyKnowledge.get_risky_foods_for_medication(med)
            if risky_foods:
                medication_restrictions.extend(risky_foods)
        
        # Get food restrictions for each condition
        condition_restrictions = []
        for condition in conditions:
            foods_to_avoid = FoodSafetyKnowledge.get_foods_to_avoid_for_condition(condition)
            if foods_to_avoid:
                condition_restrictions.extend(foods_to_avoid)
        
        # Combine all restrictions
        all_restrictions = list(set(medication_restrictions + condition_restrictions + allergies))
        
        return {
            "medications": medications,
            "conditions": conditions,
            "allergies": allergies,
            "restrictions": all_restrictions
        }
    
    except Exception as e:
        logger.error(f"Error analyzing prescription: {str(e)}")
        return {
            "medications": [],
            "conditions": [],
            "allergies": [],
            "restrictions": []
        }

def extract_medications(text):
    """
    Extract medication names from prescription text
    """
    medications = []
    
    # Common medications (simplified list)
    common_meds = [
        "warfarin", "coumadin", "atorvastatin", "lipitor", "simvastatin", "zocor", 
        "lisinopril", "prinivil", "zestril", "metformin", "glucophage", "amlodipine", 
        "norvasc", "metoprolol", "lopressor", "toprol", "losartan", "cozaar", 
        "albuterol", "proventil", "ventolin", "omeprazole", "prilosec", "gabapentin", 
        "neurontin", "hydrochlorothiazide", "levothyroxine", "synthroid", "amoxicillin",
        "penicillin", "aspirin", "ibuprofen", "acetaminophen", "tylenol", "advil",
        "insulin", "prednisone", "fluoxetine", "prozac", "sertraline", "zoloft",
        "furosemide", "lasix", "citalopram", "celexa", "montelukast", "singulair"
    ]
    
    # Check for common medications in the text
    for med in common_meds:
        if med in text:
            medications.append(med)
    
    # Look for patterns like "prescribed medication_name"
    prescribed_pattern = r"prescri\w+\s+(\w+)"
    prescribed_matches = re.findall(prescribed_pattern, text)
    medications.extend(prescribed_matches)
    
    # Look for patterns like "take medication_name"
    take_pattern = r"take\s+(\w+)"
    take_matches = re.findall(take_pattern, text)
    medications.extend(take_matches)
    
    # Look for mg dosages which often accompany medication names
    dosage_pattern = r"(\w+)\s+\d+\s*mg"
    dosage_matches = re.findall(dosage_pattern, text)
    medications.extend(dosage_matches)
    
    # Remove duplicates and common words that aren't medications
    non_meds = ["the", "and", "with", "this", "your", "you", "for", "daily", "once", "twice", "day", "morning", "night"]
    filtered_meds = [med for med in medications if med.lower() not in non_meds and len(med) > 2]
    
    return list(set(filtered_meds))  # Remove duplicates

def extract_conditions(text):
    """
    Extract medical conditions from prescription text
    """
    conditions = []
    
    # Common medical conditions
    common_conditions = [
        "diabetes", "hypertension", "high blood pressure", "high cholesterol", 
        "heart disease", "asthma", "copd", "arthritis", "depression", "anxiety", 
        "thyroid", "hypothyroidism", "hyperthyroidism", "gerd", "acid reflux",
        "migraine", "allergies", "gout", "kidney disease", "liver disease",
        "osteoporosis", "cancer", "epilepsy", "seizures", "parkinsons", 
        "alzheimers", "celiac", "gluten", "lactose intolerance", "ibs",
        "crohns", "colitis", "fibromyalgia", "lupus", "psoriasis", "eczema"
    ]
    
    # Check for common conditions in the text
    for condition in common_conditions:
        if condition in text:
            conditions.append(condition)

    # Additional robust patterns for diabetes and common abbreviations
    try:
        diabetes_patterns = [
            r"\bdiabet\w*\b",           # diabetes, diabetic
            r"\b(t1dm|t2dm|dm)\b",      # abbreviations
            r"\btype\s*2\s*diabet\w*\b",
            r"\btype\s*1\s*diabet\w*\b"
        ]
        if any(re.search(p, text, re.IGNORECASE) for p in diabetes_patterns):
            conditions.append("diabetes")
    except Exception:
        pass

    # Hypertension / High Blood Pressure
    try:
        htn_patterns = [
            r"\bhypertension\b",
            r"\bhigh\s*blood\s*pressure\b",
            r"\bhbp\b"
        ]
        if any(re.search(p, text, re.IGNORECASE) for p in htn_patterns):
            # Add both canonical forms to improve matching flexibility
            conditions.append("hypertension")
            conditions.append("high blood pressure")
    except Exception:
        pass

    # Chronic Insomnia
    try:
        insomnia_patterns = [
            r"\bchronic\s+insomnia\b",
            r"\binsomnia\b",
            r"\bsleep\s+disorder\b"
        ]
        if any(re.search(p, text, re.IGNORECASE) for p in insomnia_patterns):
            conditions.append("chronic insomnia")
    except Exception:
        pass

    # Acute Diarrhea
    try:
        diarrhea_patterns = [
            r"\bacute\s+diarrh?ea\b",
            r"\bdiarrh?ea\b"
        ]
        if re.search(diarrhea_patterns[0], text, re.IGNORECASE):
            conditions.append("acute diarrhea")
        elif re.search(diarrhea_patterns[1], text, re.IGNORECASE):
            conditions.append("diarrhea")
    except Exception:
        pass

    # Cough
    try:
        if re.search(r"\bcough(ing)?\b", text, re.IGNORECASE):
            conditions.append("cough")
    except Exception:
        pass

    # Obesity
    try:
        obesity_patterns = [r"\bobesity\b", r"\bobese\b"]
        if any(re.search(p, text, re.IGNORECASE) for p in obesity_patterns):
            conditions.append("obesity")
    except Exception:
        pass

    # Gluten Sensitivity
    try:
        gluten_patterns = [
            r"\bgluten\s*sensitivity\b",
            r"\bgluten\s*intolerance\b",
            r"\bnon\-?celiac\s+gluten\s+sensitivity\b"
        ]
        if any(re.search(p, text, re.IGNORECASE) for p in gluten_patterns):
            conditions.append("gluten sensitivity")
    except Exception:
        pass
    
    # Look for patterns like "diagnosed with condition"
    diagnosed_pattern = r"diagnos\w+\s+with\s+(\w+(\s+\w+)?)"
    diagnosed_matches = re.findall(diagnosed_pattern, text)
    if diagnosed_matches:
        conditions.extend([match[0] for match in diagnosed_matches])
    
    # Look for patterns like "treat condition"
    treat_pattern = r"treat\w+\s+(\w+(\s+\w+)?)"
    treat_matches = re.findall(treat_pattern, text)
    if treat_matches:
        conditions.extend([match[0] for match in treat_matches])
    
    return list(set(conditions))  # Remove duplicates

def extract_allergies(text):
    """
    Extract food allergies from prescription text
    """
    allergies = []
    
    # Common food allergies
    common_allergies = FoodSafetyKnowledge.ALLERGIES
    
    # Check for common allergies in the text
    for allergy in common_allergies:
        allergy_pattern = rf"allerg\w+\s+to\s+{allergy}"
        if re.search(allergy_pattern, text) or f"allergic to {allergy}" in text:
            allergies.append(allergy)
    
    # Look for patterns like "allergic to food"
    allergic_pattern = r"allerg\w+\s+to\s+(\w+(\s+\w+)?)"
    allergic_matches = re.findall(allergic_pattern, text)
    if allergic_matches:
        allergies.extend([match[0] for match in allergic_matches])
    
    return list(set(allergies))  # Remove duplicates

def check_food_safety(food_name, food_info, restrictions):
    """
    Check if a food is safe based on the user's restrictions
    Returns a dictionary with safety information
    """
    try:
        is_safe = True
        unsafe_ingredients = []
        explanation = []

        # Helper: whole-word match
        def contains_term(text: str, term: str) -> bool:
            text_l = (text or "").lower()
            term_l = (term or "").lower()
            if not term_l:
                return False
            return re.search(r"\b" + re.escape(term_l) + r"\b", text_l) is not None

        # Get ingredients from food info
        ingredients = food_info.get("ingredients", [])
        food_description = food_info.get("description", "")
        
        # If no ingredients found, try to extract from description
        if not ingredients and food_description:
            from web_scraper import extract_ingredients_from_text
            potential_ingredients = extract_ingredients_from_text(food_description)
            ingredients.extend(potential_ingredients)
        
        # Check if the food name itself matches any restriction (whole word)
        for r in restrictions.get("restrictions", []):
            if contains_term(food_name, r):
                is_safe = False
                unsafe_ingredients.append(food_name)
                explanation.append(f"{food_name} is directly listed in your restrictions.")
                break
        
        # Check each ingredient against restrictions
        for ingredient in ingredients:
            for restriction in restrictions.get("restrictions", []):
                if contains_term(ingredient, restriction):
                    is_safe = False
                    unsafe_ingredients.append(ingredient)
                    explanation.append(f"{ingredient} may interact with your health condition or medication.")
        
        # Check if any medications have specific interactions with this food
        for medication in restrictions.get("medications", []):
            risky_foods = FoodSafetyKnowledge.get_risky_foods_for_medication(medication) or []
            for risky_food in risky_foods:
                if contains_term(food_name, risky_food) or any(contains_term(ing, risky_food) for ing in ingredients):
                    is_safe = False
                    unsafe_ingredients.append(risky_food)
                    explanation.append(f"{risky_food} may interact with your medication {medication}.")
        
        # Check for allergies
        for allergy in restrictions.get("allergies", []):
            if contains_term(food_name, allergy) or any(contains_term(ing, allergy) for ing in ingredients):
                is_safe = False
                unsafe_ingredients.append(allergy)
                explanation.append(f"{allergy} is listed in your allergies.")
        
        # Prepare the recommendation
        recommendation = "This food appears to be safe for you to consume." if is_safe else "This food may not be safe for you based on your prescription."
        
        # Remove duplicate explanations and ingredients
        unique_explanations = list(set(explanation))
        unique_ingredients = list(set(unsafe_ingredients))
        
        # Get food benefits and health risks based on safety status
        benefits = food_info.get("benefits", [])
        health_risks = food_info.get("health_risks", [])
        nutrients = food_info.get("nutrients", {})

        # Quick improvements: nutrient thresholds and name heuristics
        try:
            name_l = (food_name or "").lower()
            sugar_g = float(nutrients.get("sugar", 0) or 0)
            sodium_mg = float(nutrients.get("sodium", 0) or 0)
            caffeine_mg = float(nutrients.get("caffeine_mg", 0) or 0)
            calories = float(nutrients.get("calories", 0) or 0)
            fat_g = float(nutrients.get("fat", 0) or 0)

            # Heuristic: infer added sugar from product name
            sweet_keywords = ["sweetened", "with sugar", "syrup", "frapp", "frappuccino", "mocha", "latte", "milkshake"]
            if any(k in name_l for k in sweet_keywords):
                if "sugar" not in [i.lower() for i in ingredients]:
                    ingredients.append("sugar")
                # If sugar not provided, assume a typical added sugar load
                if sugar_g < 10:
                    sugar_g += 20

            # Helper for ingredient presence
            def has_ing(term: str) -> bool:
                return any(contains_term(ing, term) for ing in ingredients) or contains_term(name_l, term)

            conds = [c.lower() for c in restrictions.get("conditions", [])]
            # Diabetes
            if any(c in conds for c in ["diabetes"]):
                if sugar_g >= 10 or has_ing("sugar") or has_ing("syrup") or has_ing("honey"):
                    is_safe = False
                    explanation.append(f"Sugar {int(sugar_g)}g/serving is high for diabetes.")
                    unsafe_ingredients.append("sugar")

            # Hypertension / High Blood Pressure
            if any(c in conds for c in ["hypertension", "high blood pressure"]):
                if sodium_mg >= 400:
                    is_safe = False
                    explanation.append(f"Sodium {int(sodium_mg)}mg/serving is high for hypertension.")
                    unsafe_ingredients.append("sodium")

            # Chronic Insomnia
            if any(c in conds for c in ["chronic insomnia", "insomnia"]):
                if caffeine_mg >= 50 or has_ing("caffeine") or has_ing("coffee") or has_ing("energy drink") or has_ing("tea"):
                    is_safe = False
                    explanation.append(f"Caffeine {int(caffeine_mg)}mg may worsen insomnia.")
                    unsafe_ingredients.append("caffeine")

            # Acute Diarrhea / Diarrhea
            if any(c in conds for c in ["acute diarrhea", "diarrhea"]):
                if caffeine_mg >= 50 or has_ing("dairy") or has_ing("milk") or has_ing("cheese") or fat_g >= 10:
                    is_safe = False
                    reason = []
                    if caffeine_mg >= 50:
                        reason.append(f"caffeine {int(caffeine_mg)}mg")
                    if fat_g >= 10:
                        reason.append(f"fat {int(fat_g)}g")
                    if has_ing("dairy") or has_ing("milk") or has_ing("cheese"):
                        reason.append("dairy")
                    explanation.append("May worsen diarrhea: " + ", ".join(reason) + ".")
                    unsafe_ingredients.extend(["caffeine"]) 

            # Cough
            if any(c in conds for c in ["cough"]):
                cough_keywords = ["ice cream", "iced", "cold", "fried", "spicy"]
                if any(k in name_l for k in cough_keywords) or any(any(k in ing.lower() for k in ["fried", "spicy"]) for ing in ingredients):
                    is_safe = False
                    explanation.append("May aggravate cough (cold/fried/spicy).")

            # Obesity
            if any(c in conds for c in ["obesity"]):
                if calories >= 300 or sugar_g >= 20:
                    is_safe = False
                    explanation.append(f"High energy load (calories {int(calories)} or sugar {int(sugar_g)}g).")

        except Exception:
            # Fail-safe: do not block decisions if nutrient logic errors
            pass
        
        return {
            "is_safe": is_safe,
            "unsafe_ingredients": unique_ingredients,
            "recommendation": recommendation,
            "explanation": unique_explanations,
            "benefits": benefits,
            "health_risks": health_risks,
            "nutrients": nutrients,
            "food_info": food_info
        }
    
    except Exception as e:
        logger.error(f"Error checking food safety: {str(e)}")
        return {
            "is_safe": False,
            "unsafe_ingredients": [],
            "recommendation": "Could not determine if this food is safe. Please consult with your doctor or pharmacist.",
            "explanation": ["An error occurred during analysis. Please try again or consult a healthcare professional."],
            "benefits": food_info.get("benefits", []),
            "health_risks": food_info.get("health_risks", []),
            "nutrients": food_info.get("nutrients", {}),
            "food_info": food_info
        }
