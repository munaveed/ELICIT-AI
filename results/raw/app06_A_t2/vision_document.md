# System Vision Document

**Initial request:** Build me an appointment booking app for a hair salon.

## Target Users
The primary users are salon customers who want to browse services and book appointments online. Secondary users are salon staff and administrators who manage schedules, services, and client information.

## Core Functionality
The app allows customers to view available services, select a preferred stylist, and book an available time slot. It also provides the salon with a calendar view of all bookings and the ability to confirm, modify, or cancel appointments.

## Primary Constraints
The system must prevent double-booking a stylist for the same time slot. It should be simple enough for non-technical users to complete a booking in under two minutes.

## Data Sources
The app will store data in a central database containing service menus, stylist profiles, working hours, and customer booking records. Customer contact details are collected at the time of booking.

## Platform
The solution will be delivered as a responsive web application accessible from both desktop and mobile browsers. A native mobile app is not required for the initial release.

## Security Rules
Customers must authenticate to view and manage their own bookings, while staff require separate, elevated permissions to access the full schedule. All data transmission will be encrypted using HTTPS.

## Integrations
The app will integrate with a third-party email or SMS service to send automated booking confirmations and reminders. It will also connect to a payment gateway to collect deposits or prepayments if required.
