# BMP UI Revamp — Sprint 17 & 18 Release

## Overview

This release introduces comprehensive **templating and campaign management** functionalities to the BMP platform. The new Template and Campaign modules enable businesses to create, manage, and deploy WhatsApp message templates while executing both broadcast and targeted marketing campaigns.

---

## Table of Contents

- [Background](#background)
- [Objectives](#objectives)
- [Repositories & Pull Requests](#repositories--pull-requests)
- [Environment & Database Changes](#environment--database-changes)
- [Feature Changes](#feature-changes)
  - [Campaign Management UI](#campaign-management-ui)
  - [Campaign Approval UI](#campaign-approval-ui)
  - [Schedule Broadcast Module](#schedule-broadcast-module)
  - [Targeted Broadcast UI](#targeted-broadcast-ui)
  - [WhatsApp Template Management UI](#whatsapp-template-management-ui)
  - [Unified Inbox Enhancements](#unified-inbox-enhancements)
- [API Reference](#api-reference)
- [Security Considerations](#security-considerations)
- [Deployment Guide](#deployment-guide)

---

## Background

This release delivers a major frontend revamp to the BMP platform, introducing:

- End-to-end campaign creation and approval workflows
- Full template lifecycle management
- Enhanced navigation and real-time user feedback

These changes support complex marketing operations while maintaining clarity, consistency, and a responsive UI.

---

## Objectives

### Main Focus Areas

- Strengthening the platform with template and campaign management engines
- Introducing a comprehensive **Template Module** for WhatsApp messaging
- Introducing a **Campaign Module** for broadcast and targeted marketing initiatives
- Enabling metadata tracking and usage analytics for template performance monitoring

### New Capabilities

| Capability                   | Description                                                                           |
| ---------------------------- | ------------------------------------------------------------------------------------- |
| WhatsApp Template Management | Full lifecycle management including creation, approval tracking, and usage monitoring |
| Broadcast Campaign Engine    | Mass communications to customer segments                                              |
| Targeted Broadcast Module    | Intelligent campaign targeting based on contact categories and user-defined segments  |

### Improvements & Enhancements

- Enhanced contact category management with user attribution tracking
- Advanced template search and filtering (by status, language, date ranges)
- Integration with Campaign Manager service for orchestrated campaign execution

---

## Repositories & Pull Requests

### Frontend

| Repo     | Branch        | PR                                                                                                                              |
| -------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `bmp-ui` | `onecode-sit` | [#640 Feat: Campaign Management Module, WhatsApp Template Builder & Quick Reply Payload UI](https://bitbucket.org) — **MERGED** |

### Backend

| Repo                   | Branch        | PR                                                                                                                       |
| ---------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `bmp-usermgt`          | `onecode-sit` | [#2003 Feat: Campaign Engine Support, Template Metadata & Quick Reply Payload Logic](https://bitbucket.org) — **MERGED** |
| `bmp-campaign-manager` | `onecode`     | [Pull Request #43](https://bitbucket.org/ada-asia/bmp-campaign-manager/pull-requests/43/diff)                            |

---

## Environment & Database Changes

### Frontend — Feature Flag

A new feature flag `FEATURE_CAMPAIGNS` has been introduced and must be added to the Unleash service.

```js
featureFlags: {
  FEATURE_CHANNELS: "FEATURE_CHANNELS",
  FEATURE_CAMPAIGNS: "FEATURE_CAMPAIGNS",   // NEW
  FEATURE_WHATSAPP: "FEATURE_WHATSAPP",
  FEATURE_INSTAGRAM: "FEATURE_INSTAGRAM",
  FEATURE_FACEBOOK: "FEATURE_FACEBOOK",
  FEATURE_LINE: "FEATURE_LINE",
}
```

**Unleash import payload:**

```json
{
  "features": [
    {
      "name": "FEATURE_CAMPAIGNS",
      "description": null,
      "type": "release",
      "project": "default",
      "stale": false,
      "impressionData": false,
      "archived": false
    }
  ],
  "featureEnvironments": [
    {
      "enabled": false,
      "featureName": "FEATURE_CAMPAIGNS",
      "environment": "production",
      "variants": [],
      "name": "FEATURE_CAMPAIGNS"
    }
  ]
}
```

### Database Migrations

#### a. Contact Categories Table Enhancement

Adds user attribution tracking to contact categories:

```sql
ALTER TABLE public.contact_categories ADD user_id TEXT;
```

**Purpose:** Enables audit trails and user-specific campaign management.

#### b. Template Metadata Table

New table `template_metadata` introduced for enhanced template management and analytics:

```sql
CREATE TABLE public.template_meta_data (
  id          uuid DEFAULT gen_random_uuid() NOT NULL,
  created_at  timestamptz NULL,
  updated_at  timestamptz NULL,
  deleted_at  timestamptz NULL,
  category_type  varchar(255) NULL,
  buttons     jsonb NULL,
  template_type  varchar(255) NULL,
  message_type   varchar(255) NULL,
  CONSTRAINT template_meta_data_pkey PRIMARY KEY (id)
);

CREATE INDEX idx_template_meta_data_category_type
  ON public.template_meta_data USING btree (category_type);
```

> **Note:** The table will be created via auto-migrate. Verify table structure post-deployment.

#### c. Topics Table Enhancements

```sql
ALTER TABLE public.topics ADD description varchar(1000) DEFAULT '' NOT NULL;
ALTER TABLE public.topics ALTER COLUMN description SET STORAGE EXTENDED;

ALTER TABLE public.topics ADD is_default bool DEFAULT false NOT NULL;
ALTER TABLE public.topics ALTER COLUMN is_default SET STORAGE PLAIN;
```

#### d. New Menu Items

New sub-menus must be added under **Campaign** in the navigation sidebar.

---

## Feature Changes

### Campaign Management UI

#### Campaign Creation Flow

A new **multi-step campaign creation** experience with the following steps:

**Step 1 — Campaign Information**

- Campaign Name
- Channel selection (WhatsApp, LINE)
- Account Number
- Message Type: Text, Media (Image, Video, Location), Template, Catalogue
- Required-field validations with inline error messaging

**Step 2 — Contact Category Selection**

- Tabular view of predefined contact categories
- Displays: Category Name, Created By, Contact Count
- Supports multi-select; at least one category must be selected

**Step 3 — Delivery Option**

| Option             | Behavior                                                          |
| ------------------ | ----------------------------------------------------------------- |
| Broadcast Now      | Sends immediately after approval                                  |
| Schedule Broadcast | Requires Start Date + Start Time; future-date validation enforced |

Campaign statuses: `Awaiting Approval` → `Scheduled` → `Expired` (auto-applied if approval not granted in time)

**Step 4 — Summary Page**

- Full read-only overview of all campaign configurations
- Message preview reflects selected message type and template configuration

#### Real-Time Campaign Message Preview

A live WhatsApp message preview is embedded directly within campaign creation and targeted broadcast flows:

- Real-time updates for Header (text/image/video), Body, Footer, and Buttons/CTAs
- WhatsApp-native message layout with scrollable preview container
- Optional mobile device frame for UX consistency
- No manual refresh required
- Templates with more than two buttons display a **"See all options"** link in the preview

---

### Campaign Approval UI

#### Access Control

Approval screens are accessible only to **Owner/Approver** roles. Unauthorized users do not see approval menus and are blocked from accessing approval URLs.

#### Approval List View

Table listing all campaigns with `Awaiting Approval` status with columns: Account Name, Broadcast Name, Broadcast Type, Created Date, Created By, Action View.

Supports: sorting (all columns), search by Broadcast Name / Account Name, and filtering by Account and Channel.

#### Broadcast Summary View

Detailed campaign overview including:

- Campaign details, schedule information, recipients, and owner
- Full WhatsApp template preview simulation
- Warning displayed if campaign is already approved/rejected
- Approve / Reject actions update state in real time

---

### Schedule Broadcast Module

#### Navigation & Menu

- New **Campaigns** top-level sidebar menu (visible to Owner role only)
- Default landing page: Schedule Broadcast
- Menu state remains highlighted across subpages

#### Campaign List View

Displays all campaigns with status indicators:

`Drafted` | `Awaiting Approval` | `Scheduled` | `In Progress` | `Completed` | `Failed` | `Paused` | `Cancelled` | `Rejected`

**Columns:** Campaign Name & ID, Account Name, Status, Category, Template, Recipients, Created Date & By, Actions

#### Row Actions

| Action         | Availability                           |
| -------------- | -------------------------------------- |
| Edit           | Drafted only                           |
| Pause / Resume | In Progress only                       |
| Duplicate      | All statuses                           |
| Delete         | Drafted only (with confirmation modal) |

---

### Targeted Broadcast UI

A dedicated Targeted Broadcast flow featuring:

- CSV uploader for recipient-level scheduling
- Channel selection (WhatsApp, LINE)
- Template selection with Static Parameter toggle
- Real-time message preview (same simulation engine as campaigns)
- Recipient-level schedule visibility: Total Recipients, Sent / Delivered / Seen / Failed, Recipient Name & Number, Status, Scheduled Date

---

### WhatsApp Template Management UI

#### Template Creation

Supports: **Authentication**, **Marketing**, **Utility**, **Catalogue** templates.

- Button configuration rules enforced in UI (max buttons, type limits, ordering)
- Dynamic dropdown adjustments
- Instant validation feedback
- Live real-time WhatsApp message simulation (header, body, footer, media, buttons)

#### Template Listing

Structured table with: Template ID, Name, WABA ID, Language, Status, Created Date.

**Search:** by Template ID or Name

**Filters:** Created Date (default: Today), WABA ID, Status, Language

**Actions:** Edit (Draft only), View, Delete (with usage validation)

#### Empty States

Clear empty-state messaging with call-to-action buttons for first-time users.

---

### Unified Inbox Enhancements

- **Sender display format:** `[Account Name] – [Account Number]`
- **Recipient display format:** `[Customer Name] – [Customer Number]`
- Applied across all channels and message types
- Template quick reply buttons now support **payload input**, matching legacy UI behavior

---

## API Reference

### Frontend API Enhancements

- `/campaigns/filterOptions` extended with `source` parameter: `campaign` (default) or `targetBroadcast`
- Shared dropdown filters reused across Campaign and Schedule Broadcast screens
- All filters are client-scoped, exclude deleted records, and are backward compatible

### New Backend APIs

#### 1. Template Usage API

Retrieves usage statistics and analytics for a specific template.

```
GET /template/{templateId}/usage
```

```bash
curl --location 'https://bmpapistgjkt.cl.bmp.adaasia.my/template/{templateId}/usage' \
  --header 'Authorization: Bearer {JWT_TOKEN}'
```

#### 2. Template Metadata API

Retrieves aggregated metadata including available templates, categories, and approval statuses.

```
GET /template/metaData
```

```bash
curl --location 'https://bmpapistgjkt.cl.bmp.adaasia.my/template/metaData' \
  --header 'Authorization: Bearer {JWT_TOKEN}'
```

#### 3. Enhanced Template Search API

```
GET /template
```

**Query Parameters:**

| Parameter   | Description                                                         |
| ----------- | ------------------------------------------------------------------- |
| `status`    | Filter by template status (e.g., `DRAFTED`, `APPROVED`, `REJECTED`) |
| `lang`      | Filter by language code (e.g., `en`, `id`, `ms`)                    |
| `startDate` | Filter templates created/modified after this date                   |
| `endDate`   | Filter templates created/modified before this date                  |
| `type`      | Template type filter                                                |
| `pageNo`    | Pagination page number                                              |
| `pageSize`  | Results per page                                                    |

```bash
curl --location 'https://bmpapistgjkt.cl.bmp.adaasia.my/template?type=template&pageNo=1&pageSize=10&status=DRAFTED&lang=en' \
  --header 'Authorization: Bearer {JWT_TOKEN}'
```

---

## Security Considerations

- All template and campaign APIs are protected by **JWT-based authentication**
- Template access controlled through **Role-Based Access Control (RBAC)**
- User attribution tracking ensures accountability for all operations
- API endpoints require valid authorization tokens with appropriate permissions
- Sensitive campaign data (contact lists, targeting criteria) protected through access controls
- Template metadata access restricted to authorized users only

---

## Deployment Guide

### 1. Deploy Backend Services

Deploy in the following order:

**`bmp-usermgt`**

- Contains template metadata table migrations
- Includes `contact_categories` table enhancements
- Updated template search and filtering APIs

**`bmp-campaign-manager`**

- New campaign orchestration service
- Campaign targeting and execution logic
- Integration with template management APIs

### 2. Run Database Migrations (in sequence)

```sql
-- Step 1: Contact Categories Enhancement
ALTER TABLE public.contact_categories ADD user_id TEXT;

-- Step 2: Template Metadata Table
-- Created via auto-migrate. Verify table structure post-deployment.
```

### 3. Configuration Updates

- Verify API endpoint configurations for template and campaign services
- Ensure database connection strings are properly configured for new tables
- Validate authentication token configurations for new APIs

### 4. Add Feature Flag

Add `FEATURE_CAMPAIGNS` flag to the Unleash service (see [Environment Changes](#environment--database-changes)).

### 5. Post-Deployment Validation Checklist

#### Template Module

- [ ] Verify template creation and management workflows
- [ ] Test Template Usage API for existing templates
- [ ] Validate template metadata retrieval
- [ ] Confirm template search filtering works with all parameters (status, lang, date ranges)
- [ ] Verify template approval workflows

#### Campaign Module

- [ ] Test broadcast campaign creation and execution
- [ ] Verify targeted campaign functionality with contact categories
- [ ] Validate user attribution is correctly captured for new contact categories
- [ ] Confirm campaign manager integration is functioning
- [ ] Test end-to-end campaign flow from creation to execution

#### API Validation

- [ ] Test all new API endpoints with valid authentication
- [ ] Verify response formats and data accuracy
- [ ] Confirm error handling for invalid requests
- [ ] Validate pagination in template search API
- [ ] Test filter combinations in template search

#### Database Validation

- [ ] Verify `template_metadata` table structure
- [ ] Confirm `contact_categories.user_id` column exists
- [ ] Validate data integrity for existing records
- [ ] Test database constraints and indexes

#### Integration Testing

- [ ] Verify integration between template and campaign modules
- [ ] Test complete workflow: template creation → campaign creation → campaign execution
- [ ] Validate reporting and analytics data flow

### Pre-Release Actions (Staging)

1. Execute `ALTER TABLE` for `contact_categories` in staging environment
2. Validate auto-migrate for `template_metadata` table
3. Back up existing `contact_categories` data before migration
4. Deploy and validate `bmp-campaign-manager` in staging
5. Test integration between `bmp-usermgt` and Campaign Manager
6. If needed, backfill `user_id` for existing `contact_categories` records
7. Complete end-to-end testing and performance testing for template search with large datasets

---

## Document Control

| Field            | Value                                          |
| ---------------- | ---------------------------------------------- |
| Document Version | 1.0                                            |
| Prepared By      | Engineering Team                               |
| Document Owner   | ADA Engineering Team                           |
| Issued By        | ADA Business Messaging Platform - Product Team |
