import json
import re
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

def load_data():
    with open('dataset.json', 'r') as f:
        return json.load(f)

def evaluate_energy(preference, rating):
    if preference == 'low':
        return rating >= 1
    elif preference == 'medium':
        return rating >= 3
    elif preference == 'high':
        return rating >= 4
    return False

def get_recommendations(budget, purpose, family_size, room_size, energy_preference, brand_preference=""):
    appliances = load_data()
    recommendations = []

    for item in appliances:
        if purpose and item['purpose'] != purpose:
            continue
            
        matches_family = (item['family_size'] == family_size or item['family_size'] == 'any' or not family_size)
        matches_room = (item['room_size'] == room_size or item['room_size'] == 'any' or not room_size)
        matches_energy = evaluate_energy(energy_preference or 'medium', item['energy_rating'])
        matches_brand = (brand_preference and item['brand'].lower() == brand_preference)
        
        # Calculate percentages
        budget_match = 0
        if item['price'] <= budget:
            budget_match = 100
        elif item['price'] <= budget * 1.15:
            budget_match = int(100 - ((item['price'] - budget) / budget) * 100)
        else:
            continue # Discard if over budget by more than 15%
            
        energy_match = 100 if matches_energy else max(0, 100 - (5 - item['energy_rating']) * 20)
        
        suitability_score = 0
        if matches_family: suitability_score += 50
        if matches_room: suitability_score += 50
        
        final_score = int((budget_match * 0.4) + (energy_match * 0.3) + (suitability_score * 0.3))
        if matches_brand:
            final_score = min(100, final_score + 10)

        # Generate reason
        reasons = []
        if budget_match == 100: reasons.append("fits your budget perfectly")
        elif budget_match >= 80: reasons.append("is slightly over budget but offers great value")
        
        if matches_energy: reasons.append("is highly energy efficient")
        if matches_family and family_size: reasons.append("is suitable for your family size")
        
        if not reasons: reasons.append("is a good overall match")
        
        reason_str = "This appliance is recommended because it " + ", ".join(reasons) + "."
        
        recommendations.append({
            'appliance': item,
            'scores': {
                'budget': budget_match,
                'energy': energy_match,
                'suitability': suitability_score,
                'final': final_score
            },
            'reason': reason_str
        })

    recommendations.sort(key=lambda x: x['scores']['final'], reverse=True)
    return recommendations[:3]

def parse_chat_message(message):
    message = message.lower()
    
    # Extract Budget
    budget = 0
    budget_match = re.search(r'(?:under|budget|for|around)\s*(?:rs\.?|₹|inr)?\s*(\d+)(k)?', message)
    if budget_match:
        val = int(budget_match.group(1))
        if budget_match.group(2) == 'k':
            val *= 1000
        budget = val
    else:
        # Find largest number as fallback
        nums = [int(n) for n in re.findall(r'\d+', message) if int(n) > 1000]
        if nums:
            budget = max(nums)
            
    if budget == 0: budget = 50000 # default if not found

    # Extract Purpose
    purpose = ""
    if any(w in message for w in ['ac', 'air conditioner', 'fan', 'cooling']): purpose = 'cooling'
    elif any(w in message for w in ['fridge', 'refrigerator']): purpose = 'preserving'
    elif any(w in message for w in ['washing machine', 'washer', 'cleaning']): purpose = 'cleaning'
    elif any(w in message for w in ['microwave', 'oven', 'cooking']): purpose = 'cooking'
    elif any(w in message for w in ['purifier', 'water', 'air purifier']): purpose = 'purifying'
    elif any(w in message for w in ['geyser', 'heater', 'heating']): purpose = 'heating'
    
    # Extract Family Size
    family_size = ""
    if re.search(r'family of [1-2]|single|bachelor|couple', message): family_size = 'small'
    elif re.search(r'family of [3-4]', message): family_size = 'medium'
    elif re.search(r'family of [5-9]|large family', message): family_size = 'large'
    
    # Extract Energy
    energy_preference = "medium"
    if '5 star' in message or 'efficient' in message or 'high' in message: energy_preference = 'high'
    elif 'budget' in message and 'cheap' in message: energy_preference = 'low'
    
    return {
        'budget': budget,
        'purpose': purpose,
        'family_size': family_size,
        'room_size': '',
        'energy_preference': energy_preference
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.json
    budget = int(data.get('budget', 50000))
    purpose = data.get('purpose', '').lower()
    family_size = data.get('family_size', '').lower()
    room_size = data.get('room_size', '').lower()
    energy_preference = data.get('energy_preference', '').lower()
    brand_preference = data.get('brand_preference', '').lower()

    top_3 = get_recommendations(budget, purpose, family_size, room_size, energy_preference, brand_preference)
    return jsonify(top_3)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    
    parsed_params = parse_chat_message(message)
    
    if not parsed_params['purpose']:
        return jsonify({"error": "I couldn't identify what kind of appliance you're looking for (e.g., AC, fridge, washing machine). Could you specify?"})
        
    top_3 = get_recommendations(
        parsed_params['budget'], 
        parsed_params['purpose'], 
        parsed_params['family_size'], 
        parsed_params['room_size'], 
        parsed_params['energy_preference']
    )
    
    return jsonify({
        "parsed": parsed_params,
        "recommendations": top_3
    })

if __name__ == '__main__':
    app.run(debug=True, port=5001)
