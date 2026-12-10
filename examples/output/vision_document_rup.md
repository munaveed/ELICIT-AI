# System Vision Document

_Layout of the IBM Rational Unified Process Vision template (small-project variant, plus its Constraints and Precedence and Priority sections). Rearranged by code from elicitation run 20261128_170203. Every item carries its status; sections the client was never asked about say so, and nothing is invented._

## 1. Introduction

### 1.1 Purpose

The system described here was requested as: "Build me an app like Uber Eats."

### 1.2 Scope

In scope: the confirmed features in section 5.

Explicitly excluded by the client: Integrations.

Still open (not settled): Data Sources, Theming Preferences, Secondary Edge Cases, Future Features.

## 2. Positioning

### 2.1 Problem Statement

_Not elicited in this session: the client was not asked about this, so nothing is written here._

### 2.2 Product Position Statement

_Not elicited in this session: the client was not asked about this, so nothing is written here._

## 3. Stakeholder and User Descriptions

### 3.1 User Summary

- **Target Users** (confirmed): Customers, restaurants, and delivery drivers use the system.

### 3.2 User Environment

- **Platform** (confirmed): The system runs as a mobile app on both iPhone and Android.

## 4. Product Overview

### 4.1 Assumptions and Dependencies

- **Data Sources** (open, partly specified): Restaurants type in their own menus and prices by hand. Customer details and orders not covered.
- **Integrations** (explicitly excluded by the client): No payment processing and no outside services in version 1

## 5. Product Features

- **Core Functionality** (confirmed): Customers browse restaurants, order food, and track orders live on a map. Restaurants manage menus and orders. Drivers receive assignments from an admin who assigns orders by hand.

## 6. Constraints

- **Primary Constraints** (confirmed): The project has a three-month timeline. Two developers build the system. The system uses no paid services.

## 7. Other Product Requirements

- **Security Rules** (confirmed): Users sign in with email and password. Customers, restaurants, and drivers each have their own account type.
- **Theming Preferences** (open, not discussed)
- **Secondary Edge Cases** (open, not discussed)
- **Future Features** (open, not discussed)

## 8. Precedence and Priority

_Not elicited in this session: the client was not asked about this, so nothing is written here._
