"""
Test script for StravaClient data processing
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data_fetchers import StravaClient


def test_process_activity_for_ai():
    """Test activity processing for AI analysis"""

    # Mock activity data (similar to Strava API response)
    mock_activity = {
        'id': 12345678,
        'type': 'Run',
        'sport_type': 'Run',
        'name': 'Morning Run',
        'start_date': '2024-02-06T07:30:00Z',
        'elapsed_time': 3600,
        'moving_time': 3500,
        'distance': 10000,
        'total_elevation_gain': 150,
        'has_heartrate': True,
        'average_heartrate': 145,
        'max_heartrate': 175,
        'calories': 650,
        'suffer_score': 85,
        'splits_metric': [
            {'distance': 1000, 'elapsed_time': 360, 'moving_time': 360},
            {'distance': 1000, 'elapsed_time': 355, 'moving_time': 355}
        ]
    }

    # Mock streams data
    mock_streams = {
        'heartrate': {'data': [120, 125, 130, 135, 140, 145]},
        'time': {'data': [0, 600, 1200, 1800, 2400, 3000]}
    }

    # Create client instance (won't make API calls)
    client = StravaClient(
        client_id='test',
        client_secret='test',
        refresh_token='test'
    )

    # Test processing
    processed = client.process_activity_for_ai(mock_activity, mock_streams)

    # Verify processed data structure
    print("Testing data processing...")
    print("\n✓ Processed activity structure:")
    print(f"  ID: {processed['id']}")
    print(f"  Type: {processed['type']}")
    print(f"  Duration: {processed['duration_seconds']}s")
    print(f"  Distance: {processed['distance_meters']}m")
    print(f"  Average HR: {processed['average_heartrate']} bpm")
    print(f"  Average pace: {processed['average_pace_per_km']:.1f} s/km")
    print(f"  Suffer score: {processed['suffer_score']}")
    print(f"  Has streams: {len(processed.get('streams', {}))} stream types")

    # Verify critical fields
    assert processed['id'] == 12345678
    assert processed['type'] == 'Run'
    assert processed['distance_meters'] == 10000
    assert processed['average_heartrate'] == 145
    assert 'average_pace_per_km' in processed
    assert 'streams' in processed
    assert len(processed['streams']) == 2

    print("\n✓ All data processing tests passed!")


def test_cycling_activity():
    """Test cycling activity with power data"""

    mock_cycling = {
        'id': 87654321,
        'type': 'Ride',
        'sport_type': 'VirtualRide',
        'name': 'Zwift Workout',
        'start_date': '2024-02-06T18:00:00Z',
        'elapsed_time': 3600,
        'moving_time': 3600,
        'distance': 30000,
        'total_elevation_gain': 200,
        'has_heartrate': True,
        'average_heartrate': 155,
        'max_heartrate': 185,
        'device_watts': True,
        'average_watts': 220,
        'max_watts': 450,
        'weighted_average_watts': 235,
        'calories': 800,
        'suffer_score': 120
    }

    client = StravaClient('test', 'test', 'test')
    processed = client.process_activity_for_ai(mock_cycling)

    print("\nTesting cycling activity with power data...")
    print(f"  Type: {processed['type']}")
    print(f"  Average watts: {processed['average_watts']}W")
    print(f"  Max watts: {processed['max_watts']}W")
    print(f"  Weighted average: {processed['weighted_average_watts']}W")

    assert processed['average_watts'] == 220
    assert processed['max_watts'] == 450
    assert 'average_pace_per_km' not in processed  # Cycling shouldn't have pace

    print("✓ Cycling activity test passed!")


if __name__ == '__main__':
    print("=" * 60)
    print("Running StravaClient Tests")
    print("=" * 60)

    try:
        test_process_activity_for_ai()
        test_cycling_activity()
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
    except Exception as e:
        print(f"\n✗ Error: {e}")
