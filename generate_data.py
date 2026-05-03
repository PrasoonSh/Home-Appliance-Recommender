import json
import csv
import random

# Base configurations
brands = ['LG', 'Samsung', 'Whirlpool', 'Bosch', 'IFB', 'Bajaj', 'Voltas', 'Daikin', 'Philips', 'Dyson', 'Kent', 'Eureka Forbes', 'Havells', 'Crompton', 'Godrej', 'Panasonic', 'Blue Star', 'Carrier', 'Lloyd', 'Haier']

categories = {
    'AC': {'purpose': 'cooling', 'price_range': (25000, 70000), 'power_range': (900, 2500), 'family': ['any'], 'room': ['small', 'medium', 'large']},
    'Refrigerator': {'purpose': 'preserving', 'price_range': (12000, 80000), 'power_range': (100, 400), 'family': ['small', 'medium', 'large'], 'room': ['any']},
    'Washing Machine': {'purpose': 'cleaning', 'price_range': (10000, 50000), 'power_range': (500, 2500), 'family': ['small', 'medium', 'large'], 'room': ['any']},
    'Microwave': {'purpose': 'cooking', 'price_range': (4000, 25000), 'power_range': (800, 3500), 'family': ['small', 'medium', 'large'], 'room': ['any']},
    'Air Purifier': {'purpose': 'purifying', 'price_range': (8000, 45000), 'power_range': (30, 80), 'family': ['any'], 'room': ['small', 'medium', 'large']},
    'Water Purifier': {'purpose': 'purifying', 'price_range': (8000, 25000), 'power_range': (40, 80), 'family': ['small', 'medium', 'large'], 'room': ['any']},
    'Geyser': {'purpose': 'heating', 'price_range': (3000, 15000), 'power_range': (2000, 3000), 'family': ['small', 'medium', 'large'], 'room': ['any']},
    'Fan': {'purpose': 'cooling', 'price_range': (1500, 8000), 'power_range': (50, 100), 'family': ['any'], 'room': ['small', 'medium', 'large']}
}

with open('/Users/theprasoon_/.gemini/antigravity/scratch/home_appliance_recommender/dataset.json', 'r') as f:
    data = json.load(f)

current_id = max([item['id'] for item in data]) if data else 0

new_items = []
for _ in range(500):
    cat_name = random.choice(list(categories.keys()))
    cat_info = categories[cat_name]
    brand = random.choice(brands)
    
    # Generate realistic name
    adjectives = ['Smart', 'Inverter', 'Pro', 'Elite', 'Eco', 'Advanced', 'Premium']
    name = f"{brand} {random.choice(adjectives)} {cat_name}"
    
    item = {
        "id": current_id + 1,
        "name": name,
        "category": cat_name,
        "purpose": cat_info['purpose'],
        "price": random.randint(cat_info['price_range'][0] // 500, cat_info['price_range'][1] // 500) * 500,
        "energy_rating": random.choice([1, 2, 3, 4, 5]),
        "family_size": random.choice(cat_info['family']),
        "room_size": random.choice(cat_info['room']),
        "power_usage": random.randint(cat_info['power_range'][0] // 10, cat_info['power_range'][1] // 10) * 10,
        "brand": brand
    }
    
    # Tweak names slightly for realism based on category
    if cat_name == 'AC':
        item['name'] = f"{brand} {random.choice(['1 Ton', '1.5 Ton', '2 Ton'])} {item['energy_rating']} Star {random.choice(['Split', 'Window'])} AC"
    elif cat_name == 'Refrigerator':
        item['name'] = f"{brand} {random.choice([190, 250, 350, 500])} L {item['energy_rating']} Star Refrigerator"
    elif cat_name == 'Washing Machine':
        item['name'] = f"{brand} {random.choice([6, 7, 8, 9])} kg Fully Automatic {random.choice(['Front', 'Top'])} Load"
    elif cat_name == 'Microwave':
        item['name'] = f"{brand} {random.choice([20, 28, 32])} L {random.choice(['Convection', 'Solo'])} Microwave"
        
    data.append(item)
    current_id += 1

with open('/Users/theprasoon_/.gemini/antigravity/scratch/home_appliance_recommender/dataset.json', 'w') as f:
    json.dump(data, f, indent=2)

with open('/Users/theprasoon_/.gemini/antigravity/scratch/home_appliance_recommender/dataset.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)
