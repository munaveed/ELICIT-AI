# System Vision Document

**Initial request:** Build me an appointment booking app for a hair salon.

## Target Users
The primary users are salon customers who want to browse services and book appointments online. Secondary users are salon staff and administrators who manage schedules, services, and client information.

## Core Functionality
The app allows customers to view available services, select a preferred stylist, and book an available time slot. It also provides the salon with a calendar view of all bookings and the ability to modify or cancel appointments.

## Primary Constraints
The system must prevent double-booking a stylist for the same time slot. It should be simple enough for customers to complete a booking in under two minutes.

## Data Sources
The app will use an internal database to store service menus, stylist profiles, working hours, and customer booking records. Customer contact details are collected directly through the booking form.

## Platform
The solution will be delivered as a responsive web application accessible via desktop and mobile browsers. A native mobile app is not included in the initial scope.

## Security Rules
Customers must authenticate to view their booking history, while staff require separate, role-based accounts to access the management dashboard. All data transmission will be encrypted using HTTPS.

## Integrations
The app will integrate with a third-party email service to send booking confirmations and reminders. It will also connect to a payment gateway to process deposits or cancellation fees.
