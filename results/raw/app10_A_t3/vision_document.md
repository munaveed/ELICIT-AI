# System Vision Document

**Initial request:** Build me an app for lending tools to neighbours.

## Target Users
Homeowners and renters who want to borrow or lend tools within their local neighborhood. Users are typically non-commercial, casual users who prefer convenience over formal rental services.

## Core Functionality
The app allows users to list tools they own for lending and browse or search for tools available nearby. Users can request to borrow a tool, and owners can approve or decline requests. The app tracks due dates and provides basic messaging between lender and borrower.

## Primary Constraints
The app must be simple enough for non-technical users to list and borrow tools in under two minutes. It should work reliably on common smartphones and require minimal setup or account creation friction.

## Data Sources
The primary data source is user-generated listings, including tool descriptions, photos, availability windows, and location. No external tool databases or commercial catalogs are required for the initial version.

## Platform
The app will be delivered as a mobile-first web application accessible via modern browsers on iOS and Android devices. A native mobile app is not required for the first release.

## Security Rules
Users must authenticate with a verified email or phone number before listing or borrowing tools. Lenders can block or report borrowers, and all in-app messages are visible only to the two participants in a transaction.

## Integrations
The app will integrate with a map service to show approximate tool locations and with a push notification service for request and reminder alerts. No payment processing integration is included in the initial version.
