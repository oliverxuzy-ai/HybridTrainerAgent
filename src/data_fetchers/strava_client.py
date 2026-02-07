"""
Strava API Client for fetching activity data
"""
import requests
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time


class StravaClient:
    """Client for interacting with Strava API v3"""

    BASE_URL = "https://www.strava.com/api/v3"
    TOKEN_URL = "https://www.strava.com/oauth/token"

    def __init__(self, client_id: str, client_secret: str, refresh_token: str):
        """
        Initialize Strava client

        Args:
            client_id: Strava application client ID
            client_secret: Strava application client secret
            refresh_token: Refresh token for OAuth2 authentication
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self.access_token = None
        self.token_expires_at = 0

    def _refresh_access_token(self) -> None:
        """Refresh the access token using the refresh token"""
        payload = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'grant_type': 'refresh_token',
            'refresh_token': self.refresh_token
        }

        response = requests.post(self.TOKEN_URL, data=payload)
        response.raise_for_status()

        token_data = response.json()
        self.access_token = token_data['access_token']
        self.token_expires_at = token_data['expires_at']

        # Update refresh token if a new one is provided
        if 'refresh_token' in token_data:
            self.refresh_token = token_data['refresh_token']

    def _get_valid_token(self) -> str:
        """Get a valid access token, refreshing if necessary"""
        current_time = time.time()

        # Refresh if token doesn't exist or expires in less than 5 minutes
        if not self.access_token or current_time >= (self.token_expires_at - 300):
            self._refresh_access_token()

        return self.access_token

    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Make authenticated request to Strava API

        Args:
            endpoint: API endpoint (e.g., '/athlete/activities')
            params: Query parameters

        Returns:
            JSON response as dictionary
        """
        token = self._get_valid_token()
        headers = {'Authorization': f'Bearer {token}'}

        url = f"{self.BASE_URL}{endpoint}"
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()

        return response.json()

    def get_activities(self, after: Optional[datetime] = None,
                       before: Optional[datetime] = None,
                       per_page: int = 50) -> List[Dict]:
        """
        Fetch activities from Strava

        Args:
            after: Only fetch activities after this date
            before: Only fetch activities before this date
            per_page: Number of activities per page (max 200)

        Returns:
            List of activity dictionaries
        """
        params = {'per_page': min(per_page, 200)}

        if after:
            params['after'] = int(after.timestamp())
        if before:
            params['before'] = int(before.timestamp())

        all_activities = []
        page = 1

        while True:
            params['page'] = page
            activities = self._make_request('/athlete/activities', params)

            if not activities:
                break

            all_activities.extend(activities)

            # If we got fewer activities than per_page, we've reached the end
            if len(activities) < per_page:
                break

            page += 1
            time.sleep(0.5)  # Rate limiting: be nice to Strava API

        return all_activities

    def get_activity_details(self, activity_id: int) -> Dict:
        """
        Fetch detailed information for a specific activity

        Args:
            activity_id: Strava activity ID

        Returns:
            Detailed activity dictionary
        """
        return self._make_request(f'/activities/{activity_id}')

    def get_activity_streams(self, activity_id: int,
                            stream_types: List[str] = None) -> Dict:
        """
        Fetch time-series data streams for an activity

        Args:
            activity_id: Strava activity ID
            stream_types: List of stream types to fetch
                         (e.g., ['time', 'heartrate', 'watts', 'cadence'])

        Returns:
            Dictionary of stream data
        """
        if stream_types is None:
            stream_types = ['time', 'distance', 'altitude', 'heartrate',
                           'watts', 'cadence', 'velocity_smooth']

        streams_str = ','.join(stream_types)
        endpoint = f'/activities/{activity_id}/streams'
        params = {'keys': streams_str, 'key_by_type': True}

        return self._make_request(endpoint, params)

    def save_raw_activity(self, activity: Dict, save_dir: str) -> str:
        """
        Save raw activity data to JSON file

        Args:
            activity: Activity dictionary from Strava API
            save_dir: Directory to save the file

        Returns:
            Path to saved file
        """
        os.makedirs(save_dir, exist_ok=True)

        activity_id = activity['id']
        start_date = activity['start_date'][:10]  # YYYY-MM-DD
        filename = f"{activity_id}_{start_date}.json"
        filepath = os.path.join(save_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(activity, f, indent=2, ensure_ascii=False)

        return filepath

    def process_activity_for_ai(self, activity: Dict,
                                streams: Optional[Dict] = None) -> Dict:
        """
        Extract and structure key data for AI analysis

        Args:
            activity: Full activity data from Strava
            streams: Optional time-series stream data

        Returns:
            Processed activity dictionary
        """
        processed = {
            'id': activity['id'],
            'type': activity['type'],
            'sport_type': activity.get('sport_type', activity['type']),
            'start_time': activity['start_date'],
            'name': activity['name'],
            'duration_seconds': activity['elapsed_time'],
            'moving_time_seconds': activity['moving_time'],
            'distance_meters': activity['distance'],
            'elevation_gain_meters': activity['total_elevation_gain'],
            'calories': activity.get('calories', 0),
        }

        # Heart rate data
        if activity.get('has_heartrate'):
            processed['average_heartrate'] = activity.get('average_heartrate')
            processed['max_heartrate'] = activity.get('max_heartrate')

        # Speed/Pace
        if activity['distance'] > 0 and activity['moving_time'] > 0:
            avg_speed_ms = activity['distance'] / activity['moving_time']
            processed['average_speed_ms'] = avg_speed_ms

            # For running/walking, include pace (seconds per km)
            if activity['type'] in ['Run', 'Walk']:
                processed['average_pace_per_km'] = 1000 / avg_speed_ms if avg_speed_ms > 0 else 0

        # Power data (cycling)
        if activity.get('device_watts'):
            processed['average_watts'] = activity.get('average_watts')
            processed['max_watts'] = activity.get('max_watts')
            processed['weighted_average_watts'] = activity.get('weighted_average_watts')

        # Training load / effort
        processed['suffer_score'] = activity.get('suffer_score')  # Strava's relative effort
        processed['perceived_exertion'] = activity.get('perceived_exertion')

        # Splits
        if 'splits_metric' in activity:
            processed['splits_km'] = activity['splits_metric']

        # Add streams if provided
        if streams:
            processed['streams'] = {}
            for stream_type, stream_data in streams.items():
                if 'data' in stream_data:
                    processed['streams'][stream_type] = stream_data['data']

        return processed
