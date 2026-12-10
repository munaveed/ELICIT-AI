# System Vision Document

**Initial request:** Build me a note-taking app that syncs across devices.

## Target Users
The app is for students, professionals, and general users who need to capture and access personal notes from multiple devices. It assumes a single user per account, not shared team workspaces.

## Core Functionality
Users can create, edit, organize, and delete text-based notes. All changes are automatically saved and synced to the user's other devices in near real time.

## Primary Constraints
The app must work offline and resolve conflicts when the same note is edited on two devices before syncing. It should be lightweight and fast, with a simple interface that does not overwhelm the user.

## Data Sources
The primary data source is user-generated text entered directly into the app. No external content imports or web clipping are included in the initial version.

## Platform
The app is available as a native mobile app for iOS and Android, plus a web application accessible from any modern desktop browser.

## Security Rules
All note content is encrypted in transit using TLS and at rest on the server. Users must authenticate with an email and password, and a note is only visible to its owner.

## Integrations
The initial release includes no third-party integrations. A public API for exporting notes is planned but not part of the first version.
