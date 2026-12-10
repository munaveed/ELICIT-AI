# System Vision Document

**Initial request:** Build me a carpool app for university students.

## Target Users
University students who commute to campus and want to share rides with peers from their school. Drivers are students with a car and available seats, while riders are students looking for a lift to or from campus.

## Core Functionality
The app matches student drivers with student riders traveling along similar routes at similar times. Users can post a ride as a driver or search and request to join a ride as a passenger. The app handles ride requests, confirmations, and basic in-app messaging between matched users.

## Primary Constraints
The app must verify that all users are currently enrolled students at the same university. It must be free to use, with no payment processing between drivers and riders. The initial version will support only one university at a time.

## Data Sources
User profiles are created from university email addresses and student ID verification. Ride data is user-generated, including pickup and drop-off locations, departure times, and available seats. No external transit or mapping data is required for the core matching feature.

## Platform
The app will be delivered as a mobile application for iOS and Android, with a responsive web version for browsing and account management. The mobile app is the primary interface for posting and joining rides.

## Security Rules
All users must authenticate with their official university email address and verify their student status before accessing any ride listings. Personal contact information is hidden until a ride request is accepted by the driver. All communication between users must occur within the app.

## Integrations
The app integrates with the university's single sign-on system for authentication and student status verification. It also uses a third-party push notification service for ride request and confirmation alerts. No external payment or mapping APIs are required for the first release.
