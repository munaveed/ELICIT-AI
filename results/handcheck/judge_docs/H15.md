# System Vision Document

**Initial request:** Build me an app for a pet shelter's adoptions.

## Confirmed Requirements

### Target Users
Shelter staff use the app for most tasks.
Adopters use the app only to view animals and submit applications.

### Core Functionality
Staff post animal profiles with photos.
Staff review applications from adopters.
Marking an animal adopted hides its profile.

### Primary Constraints
The app is built within ten weeks.
A team of two students builds the app.
The app runs on a free hosting plan only.

### Data Sources
Staff type animal details and upload photos.
Adopters type their own application details.
No existing database is used.

### Security Rules
Staff log in with a username and password.
Adopters do not have accounts.
Adopters apply using only an email address.

## Explicitly Excluded

_Topics the stakeholder clearly said are not wanted in this version._

- **Integrations**: No outside services in version 1—no payment of adoption fees, no maps, and no email sending.

## Unresolved Requirements

_These topics were not settled. They are open questions, not exclusions._

- **Platform** (partly specified): I haven't decided between a website and a phone app yet.
- **Theming Preferences** (not discussed)
- **Secondary Edge Cases** (not discussed)
- **Future Features** (not discussed)
