# System Vision Document

**Initial request:** Build me an app to track my workouts.

## Target Users
The primary user is an individual who wants to log strength training and cardio sessions. The app is designed for a single-user experience, not for coaches or teams.

## Core Functionality
The app allows the user to create and save workout routines, then log completed sets, reps, and weights for each exercise. It will also provide a simple history view to review past performance and track progress over time.

## Primary Constraints
The app must be quick to use during a workout, requiring minimal taps to log a set. It should function reliably on a mobile device, even with a poor or intermittent internet connection.

## Data Sources
The primary data source is manual user input entered during or immediately after a workout. The app will maintain its own local database of exercises, routines, and workout history.

## Platform
The app will be developed as a mobile application for both iOS and Android devices. This assumes the user wants to log workouts at the gym using their phone.

## Security Rules
User data is private and will be protected with standard device-level security, such as biometric or passcode authentication to open the app. All data will be encrypted when backed up to the cloud.

## Integrations
The initial version will not integrate with external services. A future version could integrate with Apple Health or Google Fit to share workout duration and calories burned.
