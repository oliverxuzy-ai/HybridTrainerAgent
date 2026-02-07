"""
Generate a personalized weekly training plan based on HR zones and goals
"""
import json
from datetime import datetime, timedelta


def get_training_parameters():
    """Get training parameters from user"""
    print("\n" + "=" * 70)
    print("TRAINING PLAN GENERATOR")
    print("=" * 70)

    # HR parameters
    print("\n--- Heart Rate Parameters ---")
    while True:
        try:
            resting_hr = float(input("Resting Heart Rate (bpm): ").strip())
            if 30 <= resting_hr <= 100:
                break
            print("Please enter a realistic resting HR (30-100 bpm)")
        except ValueError:
            print("Please enter a valid number")

    while True:
        try:
            max_hr = float(input("Maximum Heart Rate (bpm): ").strip())
            if 150 <= max_hr <= 220 and max_hr > resting_hr:
                break
            print("Please enter a realistic max HR (150-220 bpm, > resting HR)")
        except ValueError:
            print("Please enter a valid number")

    hrr = max_hr - resting_hr

    # Training goals
    print("\n--- Training Goals ---")
    print("What is your primary training goal?")
    print("1. Build aerobic base (mostly easy running)")
    print("2. General fitness (balanced approach)")
    print("3. Race preparation (includes speed work)")
    print("4. Hybrid athlete (running + strength balance)")

    while True:
        goal = input("Select (1-4): ").strip()
        if goal in ['1', '2', '3', '4']:
            break
        print("Please enter 1, 2, 3, or 4")

    goal_map = {
        '1': 'base_building',
        '2': 'general_fitness',
        '3': 'race_prep',
        '4': 'hybrid'
    }
    goal_type = goal_map[goal]

    # Weekly volume
    print("\n--- Current Training Volume ---")
    while True:
        try:
            runs_per_week = int(input("How many runs per week? (3-6): ").strip())
            if 3 <= runs_per_week <= 6:
                break
            print("Please enter a number between 3 and 6")
        except ValueError:
            print("Please enter a valid number")

    while True:
        try:
            weekly_km = float(input("Target weekly running distance (km): ").strip())
            if 10 <= weekly_km <= 100:
                break
            print("Please enter a distance between 10 and 100 km")
        except ValueError:
            print("Please enter a valid number")

    # Strength training
    print("\n--- Strength Training ---")
    while True:
        strength_input = input("Strength training sessions per week? (0-4): ").strip()
        try:
            strength_sessions = int(strength_input)
            if 0 <= strength_sessions <= 4:
                break
            print("Please enter a number between 0 and 4")
        except ValueError:
            print("Please enter a valid number")

    return {
        'resting_hr': resting_hr,
        'max_hr': max_hr,
        'hrr': hrr,
        'goal_type': goal_type,
        'runs_per_week': runs_per_week,
        'weekly_km': weekly_km,
        'strength_sessions': strength_sessions
    }


def calculate_hr_zones(resting_hr, max_hr, hrr):
    """Calculate HR zones using Karvonen method"""
    zones = {
        'Z1': {
            'name': 'Recovery',
            'intensity': (0.50, 0.60),
            'lower': (hrr * 0.50) + resting_hr,
            'upper': (hrr * 0.60) + resting_hr
        },
        'Z2': {
            'name': 'Aerobic/Easy',
            'intensity': (0.60, 0.70),
            'lower': (hrr * 0.60) + resting_hr,
            'upper': (hrr * 0.70) + resting_hr
        },
        'Z3': {
            'name': 'Tempo',
            'intensity': (0.70, 0.80),
            'lower': (hrr * 0.70) + resting_hr,
            'upper': (hrr * 0.80) + resting_hr
        },
        'Z4': {
            'name': 'Threshold',
            'intensity': (0.80, 0.90),
            'lower': (hrr * 0.80) + resting_hr,
            'upper': (hrr * 0.90) + resting_hr
        },
        'Z5': {
            'name': 'VO2max',
            'intensity': (0.90, 1.00),
            'lower': (hrr * 0.90) + resting_hr,
            'upper': max_hr
        }
    }
    return zones


def generate_weekly_plan(params, hr_zones):
    """Generate a weekly training plan"""
    goal = params['goal_type']
    runs_per_week = params['runs_per_week']
    weekly_km = params['weekly_km']
    strength_sessions = params['strength_sessions']

    # Define session types and their characteristics
    session_templates = {
        'easy_short': {
            'name': 'Easy Run',
            'type': 'Easy',
            'zone': 'Z2',
            'distance_pct': 0.15,  # 15% of weekly volume
            'description': 'Conversational pace, nose breathing'
        },
        'easy_medium': {
            'name': 'Easy Run',
            'type': 'Easy',
            'zone': 'Z2',
            'distance_pct': 0.20,
            'description': 'Conversational pace'
        },
        'long_run': {
            'name': 'Long Run',
            'type': 'Long',
            'zone': 'Z2',
            'distance_pct': 0.35,
            'description': 'Build endurance, mostly Z2'
        },
        'tempo': {
            'name': 'Tempo Run',
            'type': 'Workout',
            'zone': 'Z3',
            'distance_pct': 0.20,
            'description': 'Comfortably hard, sustained effort'
        },
        'intervals': {
            'name': 'Interval Workout',
            'type': 'Workout',
            'zone': 'Z4-Z5',
            'distance_pct': 0.15,
            'description': 'High intensity with recovery periods'
        },
        'recovery': {
            'name': 'Recovery Run',
            'type': 'Recovery',
            'zone': 'Z1-Z2',
            'distance_pct': 0.12,
            'description': 'Very easy, active recovery'
        }
    }

    # Define weekly structures based on runs per week
    if runs_per_week == 3:
        if goal == 'hybrid':
            structure = ['easy_medium', 'tempo', 'long_run']
        else:
            structure = ['easy_medium', 'tempo', 'long_run']
    elif runs_per_week == 4:
        if goal == 'base_building':
            structure = ['easy_short', 'easy_medium', 'easy_medium', 'long_run']
        elif goal == 'hybrid':
            structure = ['easy_short', 'easy_medium', 'tempo', 'long_run']
        else:
            structure = ['easy_short', 'easy_medium', 'tempo', 'long_run']
    elif runs_per_week == 5:
        if goal == 'base_building':
            structure = ['easy_short', 'easy_medium', 'easy_medium', 'easy_medium', 'long_run']
        elif goal == 'race_prep':
            structure = ['easy_short', 'easy_medium', 'intervals', 'easy_medium', 'long_run']
        else:
            structure = ['easy_short', 'easy_medium', 'tempo', 'recovery', 'long_run']
    else:  # 6 runs
        if goal == 'race_prep':
            structure = ['easy_short', 'easy_medium', 'intervals', 'easy_medium', 'tempo', 'long_run']
        else:
            structure = ['easy_short', 'easy_medium', 'easy_medium', 'recovery', 'easy_medium', 'long_run']

    # Build the weekly plan
    weekly_plan = []
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    # Distribute running sessions across the week
    # Typical pattern: spread out, hard days not consecutive
    run_days = []
    if runs_per_week == 3:
        run_days = [1, 3, 6]  # Tue, Thu, Sun
    elif runs_per_week == 4:
        run_days = [1, 3, 4, 6]  # Tue, Thu, Fri, Sun
    elif runs_per_week == 5:
        run_days = [0, 2, 3, 5, 6]  # Mon, Wed, Thu, Sat, Sun
    else:  # 6
        run_days = [0, 1, 2, 4, 5, 6]  # Mon, Tue, Wed, Fri, Sat, Sun

    # Add strength training days
    strength_days = []
    if strength_sessions > 0:
        # Prioritize days without running or easy run days
        available_days = [i for i in range(7) if i not in run_days or structure[run_days.index(i)] == 'easy_short']

        if strength_sessions == 1:
            strength_days = [0] if 0 not in run_days else [3]
        elif strength_sessions == 2:
            strength_days = [0, 3] if goal == 'hybrid' else [1, 4]
        elif strength_sessions == 3:
            strength_days = [0, 2, 4]
        else:  # 4
            strength_days = [0, 1, 3, 5]

    # Build daily schedule
    for day_idx, day in enumerate(days):
        day_plan = {'day': day, 'sessions': []}

        # Add running session if scheduled
        if day_idx in run_days:
            run_idx = run_days.index(day_idx)
            template_key = structure[run_idx]
            template = session_templates[template_key]

            distance = weekly_km * template['distance_pct']
            zone_info = hr_zones.get(template['zone'][:2], hr_zones['Z2'])  # Handle Z4-Z5

            session = {
                'type': 'Run',
                'name': template['name'],
                'category': template['type'],
                'distance_km': round(distance, 1),
                'zone': template['zone'],
                'hr_range': f"{zone_info['lower']:.0f}-{zone_info['upper']:.0f} bpm",
                'description': template['description']
            }

            # Add specific workout details
            if template['type'] == 'Workout':
                if 'intervals' in template_key:
                    session['workout_details'] = "Example: 10 min warm-up + 6x(3 min hard / 2 min recovery) + 10 min cool-down"
                elif 'tempo' in template_key:
                    session['workout_details'] = f"Example: 10 min warm-up + {int(distance*0.6)} min tempo + 10 min cool-down"

            day_plan['sessions'].append(session)

        # Add strength session if scheduled
        if day_idx in strength_days:
            strength_session = {
                'type': 'Strength',
                'name': 'Strength Training',
                'category': 'Strength',
                'duration': '45-60 min',
                'description': 'Focus on compound movements, avoid leg work before hard runs'
            }

            # Add specific guidance based on proximity to runs
            if day_idx in run_days:
                run_idx = run_days.index(day_idx)
                if structure[run_idx] in ['tempo', 'intervals']:
                    strength_session['note'] = 'Light/upper body only (hard run today)'
                else:
                    strength_session['note'] = 'Run first, then strength'
            else:
                strength_session['note'] = 'Full body OK, no hard run today'

            day_plan['sessions'].append(strength_session)

        # Rest day
        if not day_plan['sessions']:
            day_plan['sessions'].append({
                'type': 'Rest',
                'name': 'Rest Day',
                'description': 'Complete rest or light stretching/mobility'
            })

        weekly_plan.append(day_plan)

    return weekly_plan


def print_weekly_plan(weekly_plan, params, hr_zones):
    """Print the weekly training plan"""
    print("\n" + "=" * 70)
    print("YOUR PERSONALIZED WEEKLY TRAINING PLAN")
    print("=" * 70)

    # Print HR zones reference
    print("\n--- Heart Rate Zones Reference ---")
    for zone_id in ['Z1', 'Z2', 'Z3', 'Z4', 'Z5']:
        zone = hr_zones[zone_id]
        print(f"{zone_id} ({zone['name']}): {zone['lower']:.0f}-{zone['upper']:.0f} bpm "
              f"({zone['intensity'][0]*100:.0f}-{zone['intensity'][1]*100:.0f}% HRR)")

    # Print weekly overview
    print(f"\n--- Weekly Overview ---")
    total_run_km = sum(
        session['distance_km']
        for day in weekly_plan
        for session in day['sessions']
        if session['type'] == 'Run'
    )
    total_runs = sum(
        1 for day in weekly_plan
        for session in day['sessions']
        if session['type'] == 'Run'
    )
    total_strength = sum(
        1 for day in weekly_plan
        for session in day['sessions']
        if session['type'] == 'Strength'
    )

    print(f"Total Running: {total_runs} sessions, {total_run_km:.1f} km")
    print(f"Strength Training: {total_strength} sessions")
    print(f"Goal: {params['goal_type'].replace('_', ' ').title()}")

    # Print daily schedule
    print(f"\n--- Daily Schedule ---")
    for day_plan in weekly_plan:
        print(f"\n{day_plan['day'].upper()}")
        for session in day_plan['sessions']:
            if session['type'] == 'Run':
                print(f"  🏃 {session['name']}: {session['distance_km']} km")
                print(f"     Zone: {session['zone']} ({session['hr_range']})")
                print(f"     {session['description']}")
                if 'workout_details' in session:
                    print(f"     {session['workout_details']}")
            elif session['type'] == 'Strength':
                print(f"  💪 {session['name']}: {session['duration']}")
                print(f"     {session['description']}")
                if 'note' in session:
                    print(f"     Note: {session['note']}")
            else:  # Rest
                print(f"  😴 {session['name']}")
                print(f"     {session['description']}")

    # Print key principles
    print(f"\n--- Key Training Principles ---")
    print("1. 80/20 Rule: Keep 80% of runs easy (Z1-Z2), 20% hard")
    print("2. Easy means EASY: You should be able to hold a conversation")
    print("3. Hard means HARD: On workout days, push the intensity")
    print("4. Recovery: Listen to your body, adjust if needed")
    print("5. Consistency: Better to do 80% of plan well than 100% poorly")

    if params['strength_sessions'] > 0:
        print("\n--- Hybrid Training Tips ---")
        print("• Schedule strength after easy runs, not before hard runs")
        print("• Avoid heavy leg work 24-48h before hard run workouts")
        print("• Focus on compound movements: squats, deadlifts, presses")
        print("• Strength helps injury prevention and running economy")

    print("\n" + "=" * 70)


def save_plan_to_file(weekly_plan, params, hr_zones):
    """Save the training plan to a JSON file"""
    plan_data = {
        'generated_date': datetime.now().isoformat(),
        'parameters': params,
        'hr_zones': {k: {**v, 'lower': int(v['lower']), 'upper': int(v['upper'])}
                     for k, v in hr_zones.items()},
        'weekly_plan': weekly_plan
    }

    filename = f"training_plan_{datetime.now().strftime('%Y%m%d')}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(plan_data, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Training plan saved to: {filename}")


def main():
    # Get parameters
    params = get_training_parameters()

    # Calculate HR zones
    hr_zones = calculate_hr_zones(params['resting_hr'], params['max_hr'], params['hrr'])

    # Generate plan
    weekly_plan = generate_weekly_plan(params, hr_zones)

    # Display plan
    print_weekly_plan(weekly_plan, params, hr_zones)

    # Save to file
    save_plan_to_file(weekly_plan, params, hr_zones)

    print("\nHappy training! 🏃💪")


if __name__ == '__main__':
    main()
