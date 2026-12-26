# Shared branch warnings in Claude Code

## Problem Statement

Developers working on a feature branch can miss commits that have landed on a shared branch. They may discover the gap only when it blocks a merge. [Q1]

## Target Customer

Harold and other developers working on feature branches need an early warning when a local shared branch falls behind. [Q1]

## Success Metrics

- Harold sees the same warning three times, once at startup and once on each of two resumes. [Q2]
- Clean checks and failed checks each produce zero warnings. [Q2]
- Record the delay for each check so Harold can decide whether the wait is acceptable. [Q2] [Q3]

## Initiative Trigger

A blocked merge exposed the cost of discovering shared branch changes late. [Q1]

## Initial Scope Signal

Workflow-selected scope (workflow-selected) is `poc`. [scope]

Test warning delivery first with a fixed message and then with real Git checks. Exclude automatic updates, conflict prediction, feature branch comparisons, packaging and other agents. [Q4]

## Assumptions & Open Questions

None.
