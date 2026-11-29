# Student Halaqa Grades

## Overview

**StudentHalaqaGrades** records grades or progress for a student in a halaqa. It requires tenant authentication and the appropriate tenant claims.

The former **StudentRevisionSettings** and **StudentDailyRevisionLimits** APIs were removed with the daily revision system (2026-11-27); revision submissions are described in `docs/technical-docs/revision-submissions.md`.

## Base route

- `/API/V01/StudentHalaqaGrades`

## Main operations

Standard CRUD pattern: `GET List`, `POST List`, `GET {id}`, `POST create`, `PUT {id}`, `DELETE {id}` (exact routes follow `CustomRouter.BaseRouting`). Use it to record or read grade/progress for a student in a specific halaqa.

## Controller

`Alforqan.Api/Controllers/StudentHalaqaGrades/StudentHalaqaGradesController.cs`
