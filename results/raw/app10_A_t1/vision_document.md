# System Vision Document

**Initial request:** Build me an app for lending tools to neighbours.

## Target Users
Homeowners and renters who want to borrow or lend tools within their local neighborhood. Users will create profiles tied to their home address to verify they live in the same area.

## Core Functionality
Users can list tools they own with photos, descriptions, and availability dates. Borrowers can search for nearby tools, request to borrow them, and coordinate pickup and return through in-app messaging. The app tracks lending history and allows users to rate each other after each transaction.

## Primary Constraints
The app must be simple enough for non-technical users to list and borrow tools in under two minutes. It must work reliably on both iOS and Android devices with minimal data usage.

## Data Sources
Tool listings, user profiles, and transaction records are stored in a cloud database. Location data comes from user-entered addresses, and optional photos are uploaded by users.

## Platform
The app will be a mobile-first web application accessible through any modern browser, with the option to package it as a native app for iOS and Android later.

## Security Rules
Users must verify their email address and provide a valid street address before borrowing or lending. Only users within a configurable radius (default 5 km) can see each other's listings. All messages and personal contact information are visible only to the two parties involved in a transaction.

## Integrations
The app will integrate with a map service like Google Maps or Mapbox to display tool locations and calculate distances. Email notifications will be sent through a service like SendGrid or Amazon SES for booking confirmations and reminders.
