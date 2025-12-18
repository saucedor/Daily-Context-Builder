"""
Google Calendar Integration Module
Fetches today's events from Google Calendar.
"""

import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

from config import Config


# Google Calendar API scope - read-only access to calendar events
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']


class CalendarIntegration:
    """Handles Google Calendar API interactions to fetch events."""
    
    def __init__(self):
        """Initialize Google Calendar client."""
        if not Config.GOOGLE_CALENDAR_ENABLED:
            self.service = None
            return
            
        if not GOOGLE_AVAILABLE:
            print("⚠️  Warning: Google Calendar libraries not installed")
            print("   Install with: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
            self.service = None
            return
        
        self.service = self._authenticate()
    
    def _authenticate(self):
        """
        Authenticate with Google Calendar API using OAuth2.
        
        Returns:
            Google Calendar service object or None if authentication fails
        """
        creds = None
        
        # Check if we have a saved token
        if Config.GOOGLE_TOKEN_FILE.exists():
            try:
                creds = Credentials.from_authorized_user_file(
                    str(Config.GOOGLE_TOKEN_FILE), SCOPES
                )
            except Exception as e:
                print(f"⚠️  Warning: Could not load saved credentials: {e}")
        
        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    print("✓ Refreshed Google Calendar credentials")
                except Exception as e:
                    print(f"⚠️  Warning: Could not refresh credentials: {e}")
                    creds = None
            
            # Need new authentication
            if not creds:
                if not Config.GOOGLE_CREDENTIALS_FILE.exists():
                    print(f"❌ Error: credentials.json not found at {Config.GOOGLE_CREDENTIALS_FILE}")
                    print("   Download it from Google Cloud Console:")
                    print("   https://console.cloud.google.com/apis/credentials")
                    return None
                
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(Config.GOOGLE_CREDENTIALS_FILE), SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                    print("✓ Authenticated with Google Calendar")
                except Exception as e:
                    print(f"❌ Error during Google authentication: {e}")
                    return None
            
            # Save credentials for next time
            try:
                with open(Config.GOOGLE_TOKEN_FILE, 'w') as token:
                    token.write(creds.to_json())
            except Exception as e:
                print(f"⚠️  Warning: Could not save credentials: {e}")
        
        try:
            service = build('calendar', 'v3', credentials=creds)
            return service
        except Exception as e:
            print(f"❌ Error building Calendar service: {e}")
            return None
    
    def get_today_events(self) -> List[Dict]:
        """
        Fetch all events for today from the primary calendar.
        
        Returns:
            List of dictionaries containing event information:
            - summary: Event title
            - start_time: Event start time
            - end_time: Event end time
            - duration_minutes: Duration in minutes
            - attendees: Number of attendees
            - location: Event location (if any)
            - description: Event description (if any)
        """
        if not self.service:
            # Return mock data if Calendar is not available
            return self._get_mock_events()
        
        try:
            # Get start and end of today (in UTC)
            now = datetime.utcnow()
            start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = start_of_day + timedelta(days=1)
            
            # Format for Google Calendar API
            time_min = start_of_day.isoformat() + 'Z'
            time_max = end_of_day.isoformat() + 'Z'
            
            print(f"🔍 Fetching events for today ({start_of_day.strftime('%Y-%m-%d')})...")
            
            # Call the Calendar API
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            events_data = []
            
            for event in events:
                # Get start and end times
                start = event['start'].get('dateTime', event['start'].get('date'))
                end = event['end'].get('dateTime', event['end'].get('date'))
                
                # Calculate duration
                if 'T' in start:  # DateTime event
                    start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                    end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
                    duration_minutes = int((end_dt - start_dt).total_seconds() / 60)
                    start_formatted = start_dt.strftime('%H:%M')
                    end_formatted = end_dt.strftime('%H:%M')
                else:  # All-day event
                    duration_minutes = 1440  # Full day
                    start_formatted = 'All day'
                    end_formatted = 'All day'
                
                event_info = {
                    'summary': event.get('summary', 'No title'),
                    'start_time': start_formatted,
                    'end_time': end_formatted,
                    'duration_minutes': duration_minutes,
                    'attendees': len(event.get('attendees', [])),
                    'location': event.get('location', ''),
                    'description': event.get('description', ''),
                    'status': event.get('status', 'confirmed')
                }
                
                events_data.append(event_info)
            
            print(f"✓ Found {len(events_data)} event(s) for today\n")
            return events_data
            
        except HttpError as error:
            print(f"❌ Google Calendar API error: {error}")
            return []
        except Exception as e:
            print(f"❌ Error fetching calendar events: {e}")
            return []
    
    def _get_mock_events(self) -> List[Dict]:
        """
        Return mock calendar events for testing when Google Calendar is not configured.
        
        Returns:
            List of mock event dictionaries
        """
        print("⚠️  Google Calendar not configured - using mock data")
        return [
            {
                'summary': 'Daily Standup',
                'start_time': '09:00',
                'end_time': '09:15',
                'duration_minutes': 15,
                'attendees': 5,
                'location': 'Zoom',
                'description': 'Daily team sync',
                'status': 'confirmed'
            },
            {
                'summary': 'Sprint Planning',
                'start_time': '14:00',
                'end_time': '15:30',
                'duration_minutes': 90,
                'attendees': 8,
                'location': 'Conference Room A',
                'description': 'Planning for next sprint',
                'status': 'confirmed'
            }
        ]
    
    def format_events_summary(self, events: List[Dict]) -> str:
        """
        Format events into a human-readable summary.
        
        Args:
            events: List of event dictionaries
            
        Returns:
            Formatted string summary of events
        """
        if not events:
            return "No events scheduled for today."
        
        summary = f"📅 Calendar: {len(events)} event(s) today\n\n"
        
        for event in events:
            summary += f"• {event['start_time']}-{event['end_time']}: {event['summary']}\n"
            if event['attendees'] > 0:
                summary += f"  👥 {event['attendees']} attendee(s)"
            if event['location']:
                summary += f" | 📍 {event['location']}"
            summary += f" | ⏱️  {event['duration_minutes']}min\n"
            if event['description']:
                summary += f"  💬 {event['description'][:100]}...\n"
            summary += "\n"
        
        return summary


def main():
    """Test function for standalone execution."""
    print("🚀 Testing Calendar Integration...\n")
    
    try:
        calendar_client = CalendarIntegration()
        events = calendar_client.get_today_events()
        
        if events:
            print(calendar_client.format_events_summary(events))
        else:
            print("✓ No events found for today.")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
