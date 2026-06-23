# TrackExpense — Agent Guide

This document describes the **idea**, **vision**, and **foundational truths** of TrackExpense. It is the authoritative reference for what the application is meant to be, who it is for, and how its core concepts behave. It does **not** prescribe implementation details, technology choices, file layouts, or development plans.

---

## Table of Contents

1. [Overview](#overview)
2. [Purpose and Problem Statement](#purpose-and-problem-statement)
3. [Vision](#vision)
4. [Target User and Usage Context](#target-user-and-usage-context)
5. [Core Capabilities](#core-capabilities)
6. [General Knowledge](#general-knowledge)
7. [Domain Model (Conceptual)](#domain-model-conceptual)
8. [User Experience Principles](#user-experience-principles)
9. [Data Integrity and Historical Record](#data-integrity-and-historical-record)
10. [Summaries and Graphs](#summaries-and-graphs)
11. [Persistence and Continuity](#persistence-and-continuity)
12. [Scope Boundaries](#scope-boundaries)
13. [Quality Bar and Success Criteria](#quality-bar-and-success-criteria)
14. [Terminology](#terminology)

---

## Overview

**TrackExpense** is a desktop application for personal expense tracking. It helps a single user record day-to-day spending, review what they have spent over time, filter records by category, and understand spending patterns through summaries and graphs.

The application is **local-first**: it runs on the user's personal computer, stores data persistently between sessions, and is designed for private, individual use rather than collaboration, cloud sync, or multi-user administration.

TrackExpense is not a budgeting engine, accounting system, bank connector, or tax tool. It is a **personal ledger with insight**—a trustworthy record of expenses the user chooses to enter, paired with clear views that make past and current spending easier to understand.

---

## Purpose and Problem Statement

People often lose track of where their money goes. Receipts disappear, mental notes fade, and informal lists fail to answer simple questions such as:

- How much did I spend this month?
- Which category dominates my spending?
- Am I spending more or less than last month?
- What did I buy on a specific date?

TrackExpense exists to give the user a **durable, structured, and readable history** of their expenses. The user should be able to add an expense in moments, find it later, compare months, and see patterns without needing spreadsheets or external services.

The product succeeds when the user trusts the record: what they entered stays as they entered it, summaries reflect that record accurately, and reopening the app tomorrow or next month feels continuous—not like starting over.

---

## Vision

TrackExpense should feel like a **calm, dependable notebook for money**—one that also draws helpful pictures from what is written in it.

### Long-term product character

- **Personal**: Built for one person on one machine. No accounts, teams, or shared workspaces.
- **Honest**: Numbers and charts come directly from stored expenses. Nothing is invented, adjusted, or rewritten behind the scenes.
- **Respectful of history**: Past records remain stable. The app does not silently change yesterday's data when today’s views are opened.
- **Easy to use daily**: Adding an expense should be frictionless enough to do at the point of purchase or soon after.
- **Insightful over time**: The value compounds as months of data accumulate—filters, lists, and graphs turn raw entries into understanding.
- **Offline and private**: The user's financial notes stay on their computer, available whenever the app runs, without depending on network access.

### What the user should feel

When using TrackExpense, the user should feel **in control**. They decide what to record, when to record it, and which category fits. The application organizes and presents that input; it does not second-guess or automate changes to historical facts.

When reviewing summaries, the user should feel **clarity**—a direct line from individual expenses to totals and charts, with no mystery about where numbers came from.

When returning after days or weeks away, the user should feel **continuity**—the same expenses, categories, and history they left behind.

---

## Target User and Usage Context

### Who it is for

TrackExpense is intended for **a single user** running the application on **their personal computer**. Typical usage includes:

- Recording purchases, bills, and other out-of-pocket spending
- Reviewing spending by category or time period
- Comparing current-month totals with previous months
- Building a personal archive of expense history over months and years

### Who it is not for

TrackExpense is not designed for:

- Households or teams sharing one ledger with permissions and roles
- Business expense management with approval workflows
- Automatic import from banks, cards, or receipt scanners (unless added explicitly in a future scope change)
- Investment tracking, income tracking, or full double-entry bookkeeping

### Environment

The application is a **desktop application**. It is meant to be installed or run locally, launched from the user's machine, and used in ordinary personal computing sessions—at a desk, with a laptop, or whenever the user chooses to update their records.

---

## Core Capabilities

TrackExpense provides five interconnected capabilities. Together they form the complete product experience described in this document.

### 1. Add expenses

The user can create new expense records. Each record captures what was spent, how much, under which category, when it occurred, and optional descriptive detail. Adding expenses is a primary, frequent action and should remain straightforward.

### 2. View all expenses

The user can browse the full collection of recorded expenses. This view supports awareness and verification: the user can confirm what was logged, scan recent activity, and locate specific entries. Viewing is not limited to the current month—the user can access expenses from **previous months** as part of their historical record.

### 3. Filter expenses by category

The user can narrow the expense list to one category at a time (for example, only **Food** or only **Transport**). Filtering helps answer category-specific questions without distraction from unrelated spending. An expense belongs to exactly one category, so filtering by category is always unambiguous.

### 4. Generate spending summaries

The user can see aggregated views of spending—totals and breakdowns derived from recorded expenses. Summaries support comparison between **the current month** and **past months**, helping the user notice trends, spikes, and shifts in behavior over time.

Summaries are **calculated from recorded expenses**. They are interpretations of the ledger, not a separate source of truth.

### 5. Store data persistently between runs

All expense records and their associated data survive application restarts, system reboots, and future sessions. Persistence is essential: without it, the product cannot serve as a personal history or support meaningful month-over-month analysis.

---

## General Knowledge

The following statements are **fixed truths** of the TrackExpense domain. Any feature, screen, calculation, or agent working on this project must respect them.

### Expense structure

Every expense must have:

- **Name** — A short label identifying the expense (for example, "Groceries", "Bus ticket", "Netflix").
- **Description** — Additional detail about the expense. May elaborate on the name; can be empty only if the product explicitly allows optional descriptions in the UI, but the field exists as part of the expense model.
- **Amount** — The monetary value of the expense.
- **Category** — Exactly one category from the application's category set.
- **Date selected by the user** — The calendar date the user assigns to the expense (when the spending occurred or when they want it recorded), not necessarily the date the entry was created in the app.

### Amounts

- Amounts are stored as **positive decimal values**.
- Expenses represent money spent; they are not signed debits/credits in an accounting sense within this product's core model.
- Precision must be sufficient for everyday currency (fractional units such as cents).

### Categories

- Expenses belong to **exactly one category**.
- Categories initially include:
  - **Food**
  - **Transport**
  - **Entertainment**
  - **Shopping**
  - **Bills**
  - **Health**
  - **Other**
- Every expense must be assigned one of these categories (or categories defined later if the product scope expands—initially, this fixed set is the baseline).
- **Other** exists for spending that does not fit cleanly elsewhere; it is not a discard bucket for invalid data.

### Time and history

- The user can **view expenses from previous months**.
- Historical expense records must **never be modified automatically**.
  - No background job, summary refresh, month rollover, category rename, or migration may silently change the stored name, description, amount, category, or user-selected date of an existing expense.
  - Corrections happen only through explicit user actions (for example, the user edits or deletes an entry)—never through automatic rewriting of history.
- The user-selected **date** determines which month an expense belongs to for listing and summary purposes.

### Summaries and graphs

- **Spending summaries are calculated from recorded expenses.**
  - Totals, subtotals, and comparisons are derived by aggregating stored expense amounts according to date and category rules.
  - Summaries do not introduce parallel stored totals that could drift from the ledger unless those totals are clearly computed caches that are always reconcilable to expenses.
- **Graphs are visual representations of stored expense data.**
  - Charts display what is in the record—they do not estimate, forecast, or fabricate values.
  - Graphs for "this month" and "past months" reflect expenses grouped by the user's selected dates.

### User and deployment model

- The application is intended for **a single user** running the application on **their personal computer**.
- There is no implicit multi-user tenancy, server-side session, or shared database in the base vision.

---

## Domain Model (Conceptual)

This section names the main concepts and how they relate. It describes **meaning**, not storage schema.

### Expense

A single spending event (or line item) the user records. It is the atomic unit of the entire system. All lists, filters, summaries, and graphs ultimately trace back to individual expenses.

**Key properties:** name, description, amount, category, user-selected date.

### Category

A label that classifies an expense. Categories enable filtering and category breakdowns in summaries. Each expense references exactly one category.

**Initial set:** Food, Transport, Entertainment, Shopping, Bills, Health, Other.

### Month (logical grouping)

Not necessarily a stored entity. Months are **views** over expenses defined by calendar month and year of the user-selected date. The user compares "this month" vs "past months" by aggregating expenses whose dates fall in those calendar periods.

### Summary

A computed aggregation over a set of expenses—typically scoped by month and optionally by category. Summaries answer "how much?" and "where did it go?" They are always downstream of expenses.

### Graph

A visual encoding of summary or expense-derived data—bars, lines, pie segments, or similar—so the user can grasp patterns quickly. The graph is a lens on stored data, not a new data source.

---

## User Experience Principles

These principles guide how TrackExpense should behave and feel. They inform design decisions without dictating specific screens or widgets.

### Clarity over cleverness

Labels, totals, and charts should be self-explanatory. The user should always understand what they are looking at and which time period it covers.

### Explicit time context

When showing expenses or summaries, the application should make clear **which month or range** is active. Month boundaries follow the user-selected expense dates.

### Non-destructive history

Past months remain readable forever (unless the user explicitly removes data). Opening an old month should feel like opening a sealed ledger page—not a recomputed guess.

### Filter as focus, not deletion

Filtering by category hides unrelated expenses from the current view; it does not delete or alter them.

### Add-first workflow

The most common path is: open app → add expense → optionally review. That path should remain short and obvious.

### Trustworthy numbers

Any total shown next to a list or chart must be reconcilable to the underlying expenses the user can inspect.

### Desktop-appropriate depth

As a desktop app, TrackExpense can present dense lists, sortable tables, and rich charts without treating the interface like a minimal mobile widget. Still, density should serve comprehension, not overwhelm.

---

## Data Integrity and Historical Record

TrackExpense's value depends on the integrity of its historical record.

### Immutable by automation

**Historical expense records must never be modified automatically.** This is a core promise:

- Month changes on the calendar do not rewrite expenses.
- Generating summaries or graphs does not update expense rows.
- Category lists changing in a future version must not retroactively remap old expenses without explicit user consent and clear action.

### User-initiated change only

If an expense changes after creation, it is because the **user chose** to edit or delete it. The application may offer edit and delete actions; it must not apply silent corrections (for example, "normalizing" amounts or inferring a different date).

### Deletion is explicit

If the product allows deleting expenses, deletion is a deliberate user action with clear effect on lists and summaries. Deleted expenses no longer contribute to totals or graphs.

### Single source of truth

Recorded **expenses** are the source of truth. Summaries and graphs are **views** computed from that truth.

---

## Summaries and Graphs

### Role of summaries

Spending summaries turn many individual expenses into understandable totals. Typical questions summaries answer:

- How much did I spend in total this month?
- How much went to each category?
- How does this month compare to last month or earlier months?

Summaries **always** derive from recorded expenses grouped by the user-selected date and category.

### This month and past months

The product vision includes comparing **current-month spending** with **past months**. That implies:

- The user can navigate to prior calendar months.
- Totals for those months reflect only expenses dated within them.
- Trends across months are meaningful because historical expenses remain stable.

### Role of graphs

**Graphs are visual representations of stored expense data.** They exist to complement tables and totals—not replace the underlying detail.

Graphs might show, for example:

- Total spending per month over several months
- Category share of spending in a selected month
- Side-by-side comparison of two months

Whatever the visual form, the rule holds: **every point, bar, or segment traces to stored expenses**.

### No synthetic analytics in the base vision

The base product does not require forecasting, anomaly detection, or AI-generated financial advice. Insight comes from accurate aggregation and clear visualization of what the user recorded.

---

## Persistence and Continuity

TrackExpense must **store data persistently between runs**.

### What persistence means for the user

- Expenses added today are still present tomorrow.
- Categories and historical months remain available after closing and reopening the app.
- Summaries and graphs can be regenerated because the underlying data endures.

### Local personal data

Data lives with the application on the user's personal computer. The vision is private, offline-capable personal tracking—not a cloud-dependent service.

### Continuity as a feature

Persistence enables the product's long-term value. Month-over-month comparison only matters if earlier months were saved reliably. The user should never wonder whether their ledger will survive a restart.

---

## Scope Boundaries

To prevent scope creep and conflicting assumptions, the following are **out of scope** for the base vision described in this document unless explicitly expanded later:

| In scope | Out of scope (base vision) |
|----------|----------------------------|
| Manual expense entry | Bank/card sync |
| Viewing and filtering expenses | Multi-user accounts |
| Category-based summaries | Income tracking |
| Month-over-month graphs | Tax reporting |
| Local persistent storage | Cloud backup as a requirement |
| Single-user desktop use | Mobile-first or web-only delivery |
| Fixed initial category set | Dynamic user-created categories (not in initial vision) |
| User-selected expense dates | Automatic date inference from system clock only |

Boundaries can change in future versions, but agents and contributors should treat this document as the current contract for intent.

---

## Quality Bar and Success Criteria

TrackExpense meets its vision when:

1. **Completeness** — The user can add, view, and filter expenses across current and past months.
2. **Correctness** — Summaries and graphs match the expenses they are derived from; amounts are positive decimals; each expense has one category.
3. **Stability** — Historical records are never altered automatically; persistence survives restarts.
4. **Clarity** — The user understands which month and category context they are viewing.
5. **Fit** — The application feels appropriate for one person on one computer—private, local, and focused on spending tracking.

Failure modes to avoid:

- Totals that do not match visible expenses
- Charts showing data that cannot be traced to records
- Silent changes to past expenses when a new month begins
- Loss of data between sessions
- Ambiguity about which date defines "this month"

---

## Terminology

| Term | Definition |
|------|------------|
| **Expense** | A user-recorded spending entry with name, description, amount, category, and user-selected date. |
| **Amount** | Positive decimal value representing how much was spent. |
| **Category** | One of the fixed classifiers (Food, Transport, Entertainment, Shopping, Bills, Health, Other) assigned to exactly one expense. |
| **User-selected date** | The date the user assigns to the expense for record-keeping and monthly grouping. |
| **Historical record** | Expenses from previous months, preserved as entered. |
| **Summary** | Aggregated spending figures computed from expenses. |
| **Graph** | Chart or visual plot derived from stored expense data. |
| **This month** | The calendar month currently in focus, usually the present month unless the user navigates elsewhere. |
| **Past months** | Earlier calendar months containing stored expenses the user can view and include in comparisons. |
| **Persistence** | Data remains saved across application runs on the user's computer. |

---

## Document Maintenance

This file describes **intent and vision**, not implementation. When product decisions change (new categories, optional features, platform specifics), update this document so agents and contributors share the same understanding of what TrackExpense is meant to be.

When in doubt, prefer:

1. The **General Knowledge** section for non-negotiable domain rules
2. **Historical integrity** and **expense-derived summaries** over convenience shortcuts
3. **Single-user, local, personal** use as the default mental model

---

*TrackExpense — Personal Expense Tracker. A private ledger on your desktop, with clear views of where your money went.*
