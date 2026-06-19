import re

def validate_input(field, value):
    value = value.strip()
    
    if field == "name":
        if len(value) < 2:
            return False, "Name is too short. Please enter your full name."
        if any(char.isdigit() for char in value):
            return False, "Name should not contain numbers. Please enter a valid name."
        return True, ""
    
    elif field == "email":
        pattern = r'^[\w\.-]+@[\w\.-]+\.\w{2,}$'
        if not re.match(pattern, value):
            return False, "Invalid email address. Please enter a valid email (e.g. name@gmail.com)."
        return True, ""
    
    elif field == "phone":
        digits_only = re.sub(r'[\s\-\+]', '', value)
        if not digits_only.isdigit():
            return False, "Phone number should contain only digits. Please try again."
        if len(digits_only) < 10 or len(digits_only) > 13:
            return False, "Phone number should be between 10 and 13 digits. Please try again."
        return True, ""
    
    elif field == "location":
        if len(value) < 3:
            return False, "Location is too short. Please enter your city and country (e.g. Mumbai, India)."
        return True, ""
    
    elif field == "education":
        if len(value) < 5:
            return False, "Please provide more details about your education (degree, institution, year)."
        return True, ""
    
    elif field == "linkedin":
        if value.lower() in ["no", "none", "n/a", "skip", "-", ""]:
            return True, ""
        if "linkedin.com" not in value.lower():
            return False, "Please enter a valid LinkedIn URL (e.g. https://linkedin.com/in/yourname) or type 'no' to skip."
        return True, ""
    
    else:
        if len(value) < 1:
            return False, "This field cannot be empty. Please provide an answer."
        return True, ""

def detect_field(question):
    question_lower = question.lower()
    
    if "phone" in question_lower or "mobile" in question_lower:
        return "phone"
    elif "email" in question_lower:
        return "email"
    elif "full name" in question_lower or "your name" in question_lower:
        return "name"
    elif (
        "location" in question_lower or 
        "city" in question_lower or 
        "country" in question_lower or 
        "based" in question_lower or 
        "located" in question_lower or
        "where do you" in question_lower or
        "where are you" in question_lower
    ):
        return "location"
    elif "education" in question_lower or "degree" in question_lower:
        return "education"
    elif "linkedin" in question_lower:
        return "linkedin"
    else:
        return "general"