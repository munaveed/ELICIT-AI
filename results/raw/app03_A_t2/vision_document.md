# System Vision Document

**Initial request:** Build me an app for booking study rooms in a university library.

## Target Users
University students who need to reserve private or group study spaces. Library staff who manage room availability, resolve booking conflicts, and oversee usage policies. University faculty and teaching assistants who occasionally book rooms for review sessions or office hours.

## Core Functionality
The app allows users to browse available study rooms by date, time, capacity, and equipment (e.g., whiteboards, projectors). Users can create, modify, or cancel reservations linked to their university account. The system prevents double-booking and enforces time limits and advance-booking windows.

## Primary Constraints
The app must handle high traffic at the start of each semester and during exam periods without significant slowdowns. It must be accessible on both desktop and mobile browsers. The system must integrate with the university’s single sign-on (SSO) for authentication.

## Data Sources
Room inventory, including capacity, location, and available equipment, is sourced from the library’s facilities database. User identity and affiliation are verified through the university’s central directory service. Booking history and usage analytics are stored in the app’s own database.

## Platform
The application is delivered as a responsive web app, so no installation is required. It is optimized for modern browsers on laptops, tablets, and smartphones. A native mobile app is not required for the initial release.

## Security Rules
Only currently enrolled students and employed staff with valid university credentials can log in and book rooms. Users can only cancel or modify their own reservations, while library staff have elevated permissions to override or cancel any booking. All data is encrypted in transit, and the system logs all booking actions for audit purposes.

## Integrations
The app integrates with the university’s SSO (e.g., Shibboleth or Microsoft Entra ID) for login. It connects to the campus calendar system so bookings appear in users’ personal calendars. Email or push notifications are sent through the university’s existing messaging service for confirmations and reminders.
