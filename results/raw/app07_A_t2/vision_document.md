# System Vision Document

**Initial request:** Build me a note-taking app that syncs across devices.

## Target Users
The app is for individual users who need to capture, organize, and retrieve personal notes from multiple devices, such as a phone, tablet, and laptop. It is not intended for team collaboration or shared workspaces.

## Core Functionality
Users can create, edit, delete, and search plain-text notes. All notes are automatically synchronized across every device where the user is signed in, with conflict resolution favoring the most recent edit.

## Primary Constraints
The app must work offline and queue changes locally until a connection is available. Sync operations should be fast and must not block the user from creating or editing notes.

## Data Sources
The only data source is user-generated note content entered directly into the app. No external feeds, imports, or attachments are required for the initial version.

## Platform
The app will be delivered as a native mobile app for iOS and Android, plus a web application accessible from modern desktop browsers. All three clients share the same backend sync service.

## Security Rules
Users must authenticate with an email and password or a third-party sign-in provider. Notes are private to each account, and all data is encrypted in transit and at rest.

## Integrations
The initial release has no third-party integrations. A public API for future import/export or automation tools is planned but out of scope for the first version.
