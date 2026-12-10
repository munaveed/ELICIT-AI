# System Vision Document

**Initial request:** Build me a task app for a small team.

## Target Users
The app is for a small team of up to 15 members who need to coordinate daily work, such as a startup, a department, or a project squad. Users will have basic technical skills and will access the app primarily from desktop and mobile devices.

## Core Functionality
Users can create, assign, and track tasks within shared team projects or lists. Each task supports a title, description, due date, priority, assignee, and status (e.g., to-do, in progress, done). The app provides a simple dashboard showing overdue, upcoming, and recently completed tasks for the current user and the whole team.

## Primary Constraints
The app must be lightweight and fast, with a simple interface that requires little to no training. It should be affordable for a small team, so a single shared workspace is sufficient rather than complex multi-tenant administration. The initial version can assume a stable internet connection, with no offline-first requirement.

## Data Sources
The primary data source is user-generated task and project information entered directly into the app. No external data import is required for the first version, though the system may later allow CSV import of existing task lists.

## Platform
The app will be delivered as a responsive web application accessible from modern desktop and mobile browsers. A native mobile app is not required initially, but the web app must be usable on small screens.

## Security Rules
Each user must sign in with a unique account, and access is limited to the single team workspace they are invited to. Only an assigned team admin can add or remove members, while regular members can create and edit tasks but cannot delete projects or change workspace settings. All data is transmitted over HTTPS.

## Integrations
The initial version will not include third-party integrations. A future version may add email notifications for task assignments and due-date reminders, and optionally a calendar feed export (e.g., iCal) for viewing tasks in external calendar apps.
