# System Vision Document

**Initial request:** Build me a carpool app for university students.

## Target Users
University students who commute to campus and want to share rides with peers attending the same school. Drivers are students with personal vehicles looking to offset fuel and parking costs. Passengers are students without cars or those who prefer not to drive alone.

## Core Functionality
The app matches students traveling along similar routes and schedules for recurring or one-time trips to and from campus. Users can create or join a carpool, view driver and passenger profiles, and coordinate pickup points and times. A simple in-app messaging feature allows riders and drivers to confirm details before each trip.

## Primary Constraints
The app must be free or very low-cost for students, as most have limited budgets. It must work reliably on both iOS and Android devices commonly owned by students. The system should handle high usage spikes at the start and end of each academic term.

## Data Sources
User-provided profile information includes name, university email address, major, and a short bio. Trip data includes origin, destination, preferred departure times, and recurrence pattern. University campus maps or public map APIs provide location and routing information.

## Platform
The app will be developed as a native mobile application for iOS and Android, with a lightweight web portal for account management and trip history. A cloud-based backend will handle matching, messaging, and notifications.

## Security Rules
All users must verify their university email address before accessing the app. Only verified students from the same university can see each other's full profiles and trip details. Users can block or report others, and repeated reports lead to account suspension.

## Integrations
The app will integrate with a mapping and routing service such as Google Maps or Mapbox for route display and estimated travel times. It will connect to a push notification service for trip reminders and new match alerts. An optional integration with university single sign-on systems can streamline account verification.
