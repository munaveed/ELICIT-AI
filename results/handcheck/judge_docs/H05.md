# System Vision Document

**Initial request:** Build me an app for booking study rooms in a university library.

## Target Users
University students who need to reserve private or group study spaces, as well as library staff who manage room availability and resolve booking conflicts. The system will also allow faculty to book rooms for small seminars or office hours.

## Core Functionality
The app allows users to browse available study rooms by time, date, capacity, and equipment (e.g., whiteboards, monitors), and instantly book them for a defined time slot. It also provides a dashboard for users to view, modify, or cancel their upcoming reservations and a check-in feature to confirm room occupancy.

## Primary Constraints
Bookings must be limited to a maximum of two hours per user per day to ensure fair access, and users must check in within 15 minutes of their start time or the room is automatically released. The system must prevent double-booking and enforce a limit on how far in advance (e.g., two weeks) a room can be reserved.

## Data Sources
The system relies on a relational database storing user profiles (synced with the university’s single sign-on directory), room inventory with attributes, and a real-time booking ledger. It also consumes a university academic calendar feed to block out holidays and maintenance periods.

## Platform
The application will be delivered as a responsive web app accessible via modern desktop and mobile browsers, with a companion native mobile app for iOS and Android to support push notifications for check-in reminders.

## Security Rules
All users must authenticate through the university’s centralized SSO (e.g., Shibboleth or OAuth2) to verify active enrollment or employment status. Role-based access control will restrict administrative functions—such as overriding bookings or marking rooms unavailable—to library staff only.

## Integrations
The app will integrate with the university’s identity provider for authentication and with campus calendar systems (e.g., Office 365 or Google Workspace) to allow users to add bookings to their personal calendars. It will also connect to digital signage APIs to display real-time room availability outside each study room.
