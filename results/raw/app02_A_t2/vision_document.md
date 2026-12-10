# System Vision Document

**Initial request:** Build me an app to track my workouts.

## Target Users
The primary user is an individual who regularly exercises and wants a simple, personal record of their training sessions. It is designed for a single user, not for coaches or teams.

## Core Functionality
The app allows the user to log individual exercises, including the weight lifted, number of sets, and repetitions. It provides a chronological history of past workouts and shows progress over time for specific lifts.

## Primary Constraints
The app must be quick and easy to use during a rest period between sets, requiring minimal taps to log a set. It should function reliably on a mobile device, even without an active internet connection.

## Data Sources
All data is manually entered by the user during or immediately after their workout. The app does not need to pull data from external fitness databases or wearable devices.

## Platform
The initial version will be a mobile web application, making it accessible from any modern smartphone browser without requiring an app store download.

## Security Rules
The user's workout data is private and must be protected with a simple account login. Data will be encrypted in transit and at rest, and no workout information will be shared with third parties.

## Integrations
The app will not integrate with external services in its first version. A future consideration is the ability to export workout data to a spreadsheet file like CSV.
