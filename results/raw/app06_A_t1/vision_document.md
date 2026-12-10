# System Vision Document

**Initial request:** Build me an appointment booking app for a hair salon.

## Target Users
The primary users are salon customers who want to browse services and book appointments online. Secondary users are salon staff and administrators who manage schedules, services, and client information.

## Core Functionality
The app allows customers to view available services, select a preferred stylist, and book an available time slot. Salon staff can manage the appointment calendar, block off unavailable times, and view daily schedules. Automated email or SMS reminders are sent to customers before their appointments.

## Primary Constraints
The app must prevent double-booking of the same stylist or time slot. It should be simple enough for non-technical users to complete a booking in under two minutes. The system must handle time zone differences if the salon offers online booking from different locations.

## Data Sources
The app stores customer profiles, appointment records, service menus, and stylist schedules in a central database. It may also pull in salon business hours and holiday closures from an administrative settings panel.

## Platform
The app will be delivered as a responsive web application accessible from desktop and mobile browsers. A native mobile app is not required for the initial release.

## Security Rules
Customers must authenticate to view their own appointment history and personal details. Only authorized staff can view or modify the full appointment calendar and customer records. All data transmission will use HTTPS encryption, and passwords will be stored using secure hashing.

## Integrations
The app will integrate with a third-party email and SMS provider for appointment reminders and confirmations. It will also support calendar export to Google Calendar or Apple Calendar for customers. Payment processing is out of scope for the initial version.
