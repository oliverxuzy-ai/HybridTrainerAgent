"""
Analyze running training trends from Strava data
"""
import json
import os
from datetime import datetime, timedelta
from collections import defaultdict
from pathlib import Path


def get_hr_parameters():
    """Get resting and max heart rate from user"""
    print("\n" + "=" * 70)
    print("HEART RATE PARAMETERS")
    print("=" * 70)
    print("\nTo calculate accurate training zones using the Karvonen Method,")
    print("please provide your heart rate parameters:")

    while True:
        try:
            resting_hr = input("\nResting Heart Rate (bpm): ").strip()
            resting_hr = float(resting_hr)
            if 30 <= resting_hr <= 100:
                break
            print("Please enter a realistic resting HR (30-100 bpm)")
        except ValueError:
            print("Please enter a valid number")

    while True:
        try:
            max_hr = input("Maximum Heart Rate (bpm): ").strip()
            max_hr = float(max_hr)
            if 150 <= max_hr <= 220:
                break
            print("Please enter a realistic max HR (150-220 bpm)")
        except ValueError:
            print("Please enter a valid number")

    # Validate
    if max_hr <= resting_hr:
        print("\nError: Max HR must be greater than resting HR!")
        return get_hr_parameters()

    # Calculate HRR
    hrr = max_hr - resting_hr

    print(f"\n✓ Resting HR: {resting_hr:.0f} bpm")
    print(f"✓ Max HR: {max_hr:.0f} bpm")
    print(f"✓ Heart Rate Reserve (HRR): {hrr:.0f} bpm")

    return resting_hr, max_hr, hrr


def calculate_hr_zones(resting_hr, max_hr, hrr):
    """
    Calculate heart rate zones using Karvonen Method (Heart Rate Reserve)

    Target HR = (HRR × %Intensity) + Resting HR

    Returns zones as dictionary with ranges
    """
    zones = {
        'Z1': {
            'name': 'Recovery',
            'description': 'Active recovery, very easy',
            'intensity': (0.50, 0.60),
            'lower': (hrr * 0.50) + resting_hr,
            'upper': (hrr * 0.60) + resting_hr
        },
        'Z2': {
            'name': 'Aerobic/Easy',
            'description': 'Easy running, base building',
            'intensity': (0.60, 0.70),
            'lower': (hrr * 0.60) + resting_hr,
            'upper': (hrr * 0.70) + resting_hr
        },
        'Z3': {
            'name': 'Tempo',
            'description': 'Moderate hard, comfortably hard',
            'intensity': (0.70, 0.80),
            'lower': (hrr * 0.70) + resting_hr,
            'upper': (hrr * 0.80) + resting_hr
        },
        'Z4': {
            'name': 'Threshold',
            'description': 'Hard, lactate threshold',
            'intensity': (0.80, 0.90),
            'lower': (hrr * 0.80) + resting_hr,
            'upper': (hrr * 0.90) + resting_hr
        },
        'Z5': {
            'name': 'VO2max',
            'description': 'Very hard, maximal effort',
            'intensity': (0.90, 1.00),
            'lower': (hrr * 0.90) + resting_hr,
            'upper': max_hr
        }
    }

    return zones


def load_training_data(data_dir='data/processed/training'):
    """Load all processed training data"""
    all_data = []

    for filename in sorted(os.listdir(data_dir)):
        if filename.endswith('.json'):
            filepath = os.path.join(data_dir, filename)
            with open(filepath, 'r') as f:
                data = json.load(f)
                all_data.append(data)

    return all_data


def extract_running_activities(all_data):
    """Extract only running activities"""
    running_data = []

    for day_data in all_data:
        date = day_data['date']
        for activity in day_data['activities']:
            if activity['type'] == 'Run':
                activity['date'] = date
                running_data.append(activity)

    return running_data


def analyze_volume_trends(running_data):
    """Analyze weekly and daily volume trends"""
    print("=" * 70)
    print("VOLUME TRENDS")
    print("=" * 70)

    # Calculate totals
    total_runs = len(running_data)
    total_distance = sum(r['distance_meters'] for r in running_data) / 1000
    total_time = sum(r['duration_seconds'] for r in running_data) / 3600

    print(f"\nOverall Statistics:")
    print(f"  Total runs: {total_runs}")
    print(f"  Total distance: {total_distance:.1f} km")
    print(f"  Total time: {total_time:.1f} hours")
    print(f"  Average per run: {total_distance/total_runs:.1f} km")

    # Weekly breakdown using ISO week (Monday as first day)
    weeks = defaultdict(lambda: {'distance': 0, 'time': 0, 'runs': 0, 'dates': []})

    for run in running_data:
        date = datetime.strptime(run['date'], '%Y-%m-%d')
        # Use ISO calendar: (ISO year, ISO week number, ISO weekday)
        iso_year, iso_week, iso_day = date.isocalendar()
        week = f"{iso_year}-W{iso_week:02d}"

        weeks[week]['distance'] += run['distance_meters'] / 1000
        weeks[week]['time'] += run['duration_seconds'] / 3600
        weeks[week]['runs'] += 1
        weeks[week]['dates'].append(run['date'])

    print(f"\nWeekly Breakdown (ISO weeks, Monday-Sunday):")
    for week in sorted(weeks.keys()):
        w = weeks[week]
        # Show date range for clarity
        dates = sorted(w['dates'])
        date_range = f"{dates[0]} to {dates[-1]}" if len(dates) > 1 else dates[0]
        print(f"  {week} ({date_range}): {w['runs']} runs, {w['distance']:.1f} km, {w['time']:.1f} hrs")

    return weeks


def analyze_intensity_distribution(running_data, hr_zones):
    """Analyze heart rate zones and intensity using Karvonen method"""
    print("\n" + "=" * 70)
    print("INTENSITY DISTRIBUTION (Karvonen Method)")
    print("=" * 70)

    runs_with_hr = [r for r in running_data if r.get('average_heartrate')]

    if not runs_with_hr:
        print("\nNo heart rate data available")
        return

    print(f"\nRuns with HR data: {len(runs_with_hr)}/{len(running_data)}")

    # Calculate average HR statistics
    avg_hrs = [r['average_heartrate'] for r in runs_with_hr]
    max_hrs = [r['max_heartrate'] for r in runs_with_hr if r.get('max_heartrate')]

    avg_hr_mean = sum(avg_hrs) / len(avg_hrs)

    print(f"\nHeart Rate Statistics:")
    print(f"  Average HR (mean across all runs): {avg_hr_mean:.1f} bpm")
    print(f"  Average HR range: {min(avg_hrs):.0f} - {max(avg_hrs):.0f} bpm")
    if max_hrs:
        print(f"  Max HR (highest recorded): {max(max_hrs):.0f} bpm")

    # Display zones
    print(f"\nTraining Zones (Heart Rate Reserve Method):")
    for zone_id in ['Z1', 'Z2', 'Z3', 'Z4', 'Z5']:
        zone = hr_zones[zone_id]
        print(f"  {zone_id} ({zone['name']}): {zone['lower']:.0f} - {zone['upper']:.0f} bpm")
        print(f"      {zone['description']} ({zone['intensity'][0]*100:.0f}-{zone['intensity'][1]*100:.0f}% HRR)")

    # Classify runs by intensity
    zone_runs = defaultdict(list)
    for run in runs_with_hr:
        avg_hr = run['average_heartrate']

        # Determine which zone this HR falls into
        classified = False
        for zone_id in ['Z1', 'Z2', 'Z3', 'Z4', 'Z5']:
            zone = hr_zones[zone_id]
            if zone['lower'] <= avg_hr <= zone['upper']:
                zone_runs[zone_id].append(run)
                classified = True
                break

        # Handle edge cases (HR above Z5 or below Z1)
        if not classified:
            if avg_hr < hr_zones['Z1']['lower']:
                zone_runs['Z1'].append(run)
            else:
                zone_runs['Z5'].append(run)

    print(f"\nRun Distribution by Zone:")
    total_runs_classified = sum(len(runs) for runs in zone_runs.values())
    for zone_id in ['Z1', 'Z2', 'Z3', 'Z4', 'Z5']:
        zone = hr_zones[zone_id]
        count = len(zone_runs[zone_id])
        if count > 0:
            pct = count / total_runs_classified * 100
            print(f"  {zone_id} ({zone['name']}): {count} runs ({pct:.1f}%)")
        else:
            print(f"  {zone_id} ({zone['name']}): 0 runs (0.0%)")

    # Calculate 80/20 compliance
    easy_runs = len(zone_runs['Z1']) + len(zone_runs['Z2'])
    hard_runs = len(zone_runs['Z3']) + len(zone_runs['Z4']) + len(zone_runs['Z5'])
    easy_pct = (easy_runs / total_runs_classified * 100) if total_runs_classified > 0 else 0
    hard_pct = (hard_runs / total_runs_classified * 100) if total_runs_classified > 0 else 0

    print(f"\n80/20 Polarized Training Analysis:")
    print(f"  Easy (Z1-Z2): {easy_runs} runs ({easy_pct:.1f}%) - Target: 80%")
    print(f"  Hard (Z3-Z5): {hard_runs} runs ({hard_pct:.1f}%) - Target: 20%")

    if easy_pct < 70:
        print(f"  ⚠️  WARNING: Too much high-intensity training!")
        print(f"      You're doing {hard_pct:.0f}% hard runs, should be ~20%")
    elif easy_pct >= 75 and easy_pct <= 85:
        print(f"  ✓ Good intensity distribution!")

    return zone_runs


def analyze_pace_trends(running_data):
    """Analyze pace improvements over time"""
    print("\n" + "=" * 70)
    print("PACE TRENDS")
    print("=" * 70)

    runs_with_pace = [r for r in running_data if r.get('average_pace_per_km')]

    if not runs_with_pace:
        print("\nNo pace data available")
        return

    # Convert pace (seconds per km) to min:sec format
    def format_pace(seconds_per_km):
        minutes = int(seconds_per_km // 60)
        seconds = int(seconds_per_km % 60)
        return f"{minutes}:{seconds:02d}"

    paces = [r['average_pace_per_km'] for r in runs_with_pace]
    avg_pace = sum(paces) / len(paces)

    print(f"\nPace Statistics:")
    print(f"  Average pace: {format_pace(avg_pace)} /km")
    print(f"  Fastest pace: {format_pace(min(paces))} /km")
    print(f"  Slowest pace: {format_pace(max(paces))} /km")

    # Analyze pace by run type (based on name)
    run_types = defaultdict(list)
    for run in runs_with_pace:
        name = run['name'].lower()
        if 'easy' in name or 'recovery' in name:
            run_types['Easy/Recovery'].append(run)
        elif 'tempo' in name:
            run_types['Tempo'].append(run)
        elif 'interval' in name:
            run_types['Interval'].append(run)
        elif 'long' in name or 'lsd' in name:
            run_types['Long Run'].append(run)
        else:
            run_types['Other'].append(run)

    print(f"\nAverage Pace by Run Type:")
    for run_type, runs in sorted(run_types.items()):
        avg = sum(r['average_pace_per_km'] for r in runs) / len(runs)
        print(f"  {run_type}: {format_pace(avg)} /km ({len(runs)} runs)")


def analyze_training_load(running_data):
    """Analyze training load and suffer scores"""
    print("\n" + "=" * 70)
    print("TRAINING LOAD")
    print("=" * 70)

    runs_with_load = [r for r in running_data if r.get('suffer_score')]

    if not runs_with_load:
        print("\nNo training load data available")
        return

    suffer_scores = [r['suffer_score'] for r in runs_with_load]
    total_load = sum(suffer_scores)
    avg_load = total_load / len(suffer_scores)

    print(f"\nTraining Load (Strava Suffer Score):")
    print(f"  Total suffer score: {total_load:.0f}")
    print(f"  Average per run: {avg_load:.1f}")
    print(f"  Highest single run: {max(suffer_scores):.0f}")

    # Calculate weekly load using ISO week
    weeks_load = defaultdict(float)
    for run in runs_with_load:
        date = datetime.strptime(run['date'], '%Y-%m-%d')
        iso_year, iso_week, iso_day = date.isocalendar()
        week = f"{iso_year}-W{iso_week:02d}"
        weeks_load[week] += run['suffer_score']

    print(f"\nWeekly Training Load:")
    for week in sorted(weeks_load.keys()):
        print(f"  {week}: {weeks_load[week]:.0f}")


def show_recent_runs(running_data, n=5):
    """Show details of most recent runs"""
    print("\n" + "=" * 70)
    print(f"RECENT RUNS (Last {n})")
    print("=" * 70)

    # Sort by date
    sorted_runs = sorted(running_data, key=lambda x: x['date'], reverse=True)

    def format_pace(seconds_per_km):
        minutes = int(seconds_per_km // 60)
        seconds = int(seconds_per_km % 60)
        return f"{minutes}:{seconds:02d}"

    for i, run in enumerate(sorted_runs[:n], 1):
        print(f"\n{i}. {run['name']}")
        print(f"   Date: {run['date']}")
        print(f"   Distance: {run['distance_meters']/1000:.2f} km")
        print(f"   Duration: {run['duration_seconds']//60:.0f} min")
        if run.get('average_pace_per_km'):
            print(f"   Pace: {format_pace(run['average_pace_per_km'])} /km")
        if run.get('average_heartrate'):
            print(f"   Avg HR: {run['average_heartrate']:.0f} bpm")
        if run.get('suffer_score'):
            print(f"   Suffer Score: {run['suffer_score']:.0f}")


def main():
    print("\n" + "=" * 70)
    print("RUNNING TRAINING ANALYSIS")
    print("=" * 70)

    # Get HR parameters from user
    resting_hr, max_hr, hrr = get_hr_parameters()

    # Calculate training zones
    hr_zones = calculate_hr_zones(resting_hr, max_hr, hrr)

    # Load data
    print("\n" + "=" * 70)
    print("LOADING DATA")
    print("=" * 70)
    print("\nLoading training data...")
    all_data = load_training_data()
    running_data = extract_running_activities(all_data)

    if not running_data:
        print("No running data found!")
        return

    print(f"Loaded {len(running_data)} running activities")

    # Date range
    dates = [r['date'] for r in running_data]
    print(f"Date range: {min(dates)} to {max(dates)}")

    # Run analyses
    analyze_volume_trends(running_data)
    analyze_intensity_distribution(running_data, hr_zones)
    analyze_pace_trends(running_data)
    analyze_training_load(running_data)
    show_recent_runs(running_data)

    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)


if __name__ == '__main__':
    main()
