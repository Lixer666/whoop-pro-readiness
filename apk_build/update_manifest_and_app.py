import json

with open('/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/master_dashboard_data_v3.json') as f:
    master_data = json.load(f)

# Extract correct chart arrays
day_dual = master_data['charts']['day_dual']
workout_dual = master_data['workout_advanced']['chart_dual_strain']
hypno = master_data['sleep']['hypnogram']

overview_labels = day_dual['labels']
overview_hr = day_dual['hr']

workout_labels = workout_dual['labels']
workout_hr = workout_dual['hr']

sleep_labels = [p['t'] for p in hypno]
sleep_stages = [p['lvl'] for p in hypno]
sleep_colors = [p['color'] for p in hypno]
sleep_hr = [p['hr'] for p in hypno]

# Inject directly into data
master_data['charts']['overview_labels'] = overview_labels
master_data['charts']['overview_hr'] = overview_hr
master_data['charts']['workout_labels'] = workout_labels
master_data['charts']['workout_hr'] = workout_hr
master_data['charts']['sleep_labels'] = sleep_labels
master_data['charts']['sleep_stages'] = sleep_stages
master_data['charts']['sleep_colors'] = sleep_colors
master_data['charts']['sleep_hr'] = sleep_hr

with open('/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/master_dashboard_data_v3.json', 'w') as f:
    json.dump(master_data, f, ensure_ascii=False)

print("Updated master_dashboard_data_v3.json with extracted chart arrays.")
