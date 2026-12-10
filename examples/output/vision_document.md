# System Vision Document

**Initial request:** Build me an app like Uber Eats.

## Confirmed Requirements

### Target Users
Customers, restaurants, and delivery drivers use the system.

### Core Functionality
Customers browse restaurants, order food, and track orders live on a map.
Restaurants manage menus and orders.
Drivers receive assignments from an admin who assigns orders by hand.

### Primary Constraints
The project has a three-month timeline.
Two developers build the system.
The system uses no paid services.

### Platform
The system runs as a mobile app on both iPhone and Android.

### Security Rules
Users sign in with email and password.
Customers, restaurants, and drivers each have their own account type.

## Explicitly Excluded

_Topics the stakeholder clearly said are not wanted in this version._

- **Integrations**: No payment processing and no outside services in version 1

## Unresolved Requirements

_These topics were not settled. They are open questions, not exclusions._

- **Data Sources** (partly specified): Restaurants type in their own menus and prices by hand. Customer details and orders not covered.
- **Theming Preferences** (not discussed)
- **Secondary Edge Cases** (not discussed)
- **Future Features** (not discussed)
