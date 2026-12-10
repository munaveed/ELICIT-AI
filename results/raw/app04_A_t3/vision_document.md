# System Vision Document

**Initial request:** Build me a task app for a small team.

## Target Users
The app is for members of a small team, typically 2 to 15 people, who need to coordinate work without the overhead of enterprise project management software. Users will include both individual contributors who complete tasks and a team lead or manager who assigns and monitors them.

## Core Functionality
The app allows users to create, assign, and track tasks through a simple status workflow such as "To Do," "In Progress," and "Done." Team members can comment on tasks, set due dates, and filter the task list by assignee or status. The primary view is a shared team board or list that gives everyone a quick overview of current work.

## Primary Constraints
The app must be simple enough for a non-technical team to adopt immediately, avoiding complex configuration or permissions models. It should be fast and responsive, with a focus on quick task entry and status updates rather than detailed reporting or resource management.

## Data Sources
The primary data source is user-generated content entered directly into the app, including task titles, descriptions, comments, and status changes. No external data import is required for the initial version, though the system will store all task history and user activity in its own database.

## Platform
The app will be delivered as a responsive web application accessible from desktop and mobile browsers. This avoids the need for separate native iOS and Android apps while ensuring the team can update tasks from any device.

## Security Rules
All users must authenticate with an email and password or a single sign-on provider to access the team workspace. A user can only view and modify tasks within their own team; there is no cross-team visibility. Only the task creator or a designated team admin can delete a task, while any team member can update its status or add comments.

## Integrations
The initial version will include email notifications for task assignments and due date reminders. A future integration with a calendar service, such as Google Calendar, is assumed to be desirable but is not part of the first release.
