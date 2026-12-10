# System Vision Document

**Initial request:** Build me a note-taking app that syncs across devices.

## Target Users
General consumers and professionals who need to capture, organize, and retrieve personal notes from multiple devices. Users are assumed to be non-technical and expect a simple, reliable experience similar to mainstream note apps.

## Core Functionality
The app allows users to create, edit, delete, and organize text-based notes. All notes automatically sync in near real-time across the user’s logged-in devices. Basic organization features include notebooks or tags, plus search across note titles and content.

## Primary Constraints
The app must work offline and queue changes locally until a connection is restored. Sync conflicts must be resolved automatically without data loss, favoring the most recent edit. The initial release will support text and simple checklists only, not rich media or handwriting.

## Data Sources
The only data source is user-generated note content entered directly into the app. No external import or scraping of third-party content is included in the first version.

## Platform
The app will be delivered as a native mobile app for iOS and Android, plus a responsive web app for desktop browsers. A single backend service will handle authentication, storage, and sync for all clients.

## Security Rules
All note content is encrypted in transit using TLS and encrypted at rest in the backend database. Users must authenticate with an email and password or a supported third-party identity provider. Notes are private by default, and no sharing or collaboration features are included in this version.

## Integrations
The app will integrate with a third-party authentication provider such as Google or Apple Sign-In. No other external integrations, such as calendar, email, or cloud storage services, are planned for the initial release.
