from __future__ import print_function

import os.path
from datetime import datetime, timedelta
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar']


def main():
    """Schedules a Google Meet meeting for a future date/time and adds it to calendar.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        # Build the Calendar API service
        service = build('calendar', 'v3', credentials=creds)
        
        # Example date and time - Meeting scheduled for tomorrow at 2:00 PM
        # You can modify these values as needed
        example_date = datetime.now() + timedelta(days=1)  # Tomorrow
        example_time = example_date.replace(hour=14, minute=0, second=0, microsecond=0)  # 2:00 PM
        
        # Format dates for Google Calendar API (RFC3339 format)
        start_time = example_time.isoformat()
        end_time = (example_time + timedelta(hours=1)).isoformat()  # 1 hour meeting
        
        # Create the event with open meeting settings
        event = {
            'summary': 'Scheduled Google Meet Meeting',
            'description': 'This is a scheduled meeting created via API',
            'start': {
                'dateTime': "2025-11-25T02:00:00+06:00",
                'timeZone': 'America/New_York',  # Change to your timezone
            },
            'end': {
                'dateTime': "2025-11-25T03:00:00+06:00",
                'timeZone': 'America/New_York',  # Change to your timezone
            },
            'conferenceData': {
                'createRequest': {
                    'requestId': f'meet-{example_time.strftime("%Y%m%d%H%M%S")}',
                    'conferenceSolutionKey': {
                        'type': 'hangoutsMeet'
                    }
                }
            },
            # Open meeting settings - anyone with the link can join
            'guestsCanInviteOthers': True,
            'guestsCanModify': False,
            'guestsCanSeeOtherGuests': True,
            'visibility': 'public',  # Make the event publicly visible
            'attendees': [
                # You can add email addresses here if needed
                # {'email': 'attendee@example.com'},
            ],
        }
        
        # Insert the event with Google Meet link
        event = service.events().insert(
            calendarId='primary',
            body=event,
            conferenceDataVersion=1
        ).execute()
        
        # Extract the Meet link
        meet_link = event.get('hangoutLink', 'No Meet link generated')
        
        print('Meeting scheduled successfully!')
        print(f'Event ID: {event.get("id")}')
        print(f'Meeting Title: {event.get("summary")}')
        print(f'Start Time: {event["start"].get("dateTime")}')
        print(f'End Time: {event["end"].get("dateTime")}')
        print(f'Google Meet Link: {meet_link}')
        print(f'\nThe meeting has been added to your calendar!')
        
    except HttpError as error:
        print(f'An error occurred: {error}')


if __name__ == '__main__':
    main()