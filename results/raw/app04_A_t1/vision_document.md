# System Vision Document

**Initial request:** Build me a task app for a small team.

## Target Users
The app is for members of a small team (roughly 2–15 people) who need a shared place to track work, assign owners, and see what is done or pending. Users are assumed to be non-technical and will access the app primarily from desktop browsers during work hours.

## Core Functionality
Users can create tasks, assign them to teammates, set due dates, and mark tasks as complete. The app provides a shared list or board view so the team can quickly see open work, who is responsible, and what is overdue. Basic filtering by assignee, status, and due date is included.

## Primary Constraints
The app must be simple enough that a new team can start using it without training or setup beyond creating an account. It should remain fast and usable for a small team and does not need to support complex project-management features like Gantt charts, time tracking, or advanced permissions.

## Data Sources
The app stores all task data entered by users in its own database. No external data sources are required for the initial version.

## Platform
The initial release is a responsive web application accessible from modern desktop and mobile browsers. Native mobile apps are not included in the first version.

## Security Rules
Users must sign in with an email and password to access the team workspace. A user can only view or modify tasks within a workspace they have been invited to join. All communication between the browser and server is encrypted using HTTPS.

## Integrations
The first version includes no third-party integrations. The system is designed so that calendar or chat integrations could be added later without changing the core task model.
