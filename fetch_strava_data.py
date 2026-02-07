"""
Main script to fetch and process Strava training data
"""
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data_fetchers import StravaClient


def load_config(config_path: str = 'config/config.json') -> dict:
    """Load configuration from JSON file"""
    with open(config_path, 'r') as f:
        return json.load(f)


def save_daily_summary(activities: list, date: str, output_dir: str) -> None:
    """
    Save processed activities grouped by date

    Args:
        activities: List of processed activities for the day
        date: Date string (YYYY-MM-DD)
        output_dir: Output directory path
    """
    os.makedirs(output_dir, exist_ok=True)

    daily_data = {
        'date': date,
        'activities': activities,
        'daily_summary': {
            'total_duration_seconds': sum(a['duration_seconds'] for a in activities),
            'total_distance_meters': sum(a['distance_meters'] for a in activities),
            'activity_count': len(activities),
            'activity_types': list(set(a['type'] for a in activities))
        }
    }

    filepath = os.path.join(output_dir, f"{date}.json")
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(daily_data, f, indent=2, ensure_ascii=False)

    print(f"✓ Saved daily summary: {filepath}")


def main():
    """Main execution function"""
    # Load configuration
    config = load_config()
    strava_config = config['strava']
    paths = config['data_paths']
    settings = config['fetch_settings']

    # Validate configuration
    if strava_config['client_id'] == 'YOUR_CLIENT_ID':
        print("Error: Please update config/config.json with your Strava API credentials")
        print("\nTo get credentials:")
        print("1. Go to https://www.strava.com/settings/api")
        print("2. Create an application")
        print("3. Copy Client ID and Client Secret")
        print("4. Get a refresh token (use OAuth flow or API playground)")
        return

    # Initialize Strava client
    print("Initializing Strava client...")
    client = StravaClient(
        client_id=strava_config['client_id'],
        client_secret=strava_config['client_secret'],
        refresh_token=strava_config['refresh_token']
    )

    # Calculate date range
    days_back = settings.get('days_back', 30)
    after_date = datetime.now() - timedelta(days=days_back)
    print(f"Fetching activities from the last {days_back} days (since {after_date.date()})...")

    # Fetch activities
    try:
        activities = client.get_activities(
            after=after_date,
            per_page=settings.get('activities_per_page', 50)
        )
        print(f"✓ Found {len(activities)} activities")
    except Exception as e:
        print(f"Error fetching activities: {e}")
        return

    if not activities:
        print("No activities found in the specified time range")
        return

    # Process and save activities
    print("\nProcessing activities...")
    activities_by_date = {}

    for activity in activities:
        try:
            # Save raw data
            raw_path = client.save_raw_activity(activity, paths['raw_strava'])
            print(f"✓ Saved raw: {activity['name']} ({activity['type']}) - {activity['start_date'][:10]}")

            # Fetch detailed data with streams for more complete analysis
            activity_id = activity['id']
            detailed_activity = client.get_activity_details(activity_id)

            # Try to fetch streams (may not be available for all activities)
            streams = None
            if activity.get('has_heartrate') or activity['type'] in ['Run', 'Ride', 'Swim']:
                try:
                    streams = client.get_activity_streams(activity_id)
                except Exception as e:
                    print(f"  Note: Could not fetch streams for activity {activity_id}: {e}")

            # Process for AI
            processed = client.process_activity_for_ai(detailed_activity, streams)

            # Group by date
            activity_date = activity['start_date'][:10]
            if activity_date not in activities_by_date:
                activities_by_date[activity_date] = []
            activities_by_date[activity_date].append(processed)

        except Exception as e:
            print(f"✗ Error processing activity {activity.get('id', 'unknown')}: {e}")
            continue

    # Save daily summaries
    print("\nSaving daily summaries...")
    for date, day_activities in sorted(activities_by_date.items()):
        save_daily_summary(day_activities, date, paths['processed_training'])

    print(f"\n✓ Complete! Processed {len(activities)} activities across {len(activities_by_date)} days")
    print(f"  Raw data: {paths['raw_strava']}")
    print(f"  Processed data: {paths['processed_training']}")


if __name__ == '__main__':
    main()
