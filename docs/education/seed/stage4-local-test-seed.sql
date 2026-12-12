-- LOCAL TEST DATA ONLY. Fake curriculum + fake assignments for the TEST accounts.
-- Never run this on a shared or production database. Run with: sqlcmd -S . -E -C -f 65001 -d <local tenant db> -i stage4-local-test-seed.sql
SET QUOTED_IDENTIFIER ON; SET NOCOUNT ON;
DECLARE @lvl uniqueidentifier = NEWID();
INSERT INTO EducationLevels (Id, Title, Description, [Order], IsPublished, CreatedAt)
VALUES (@lvl, N'TEST المستوى الأول: الحروف', N'مستوى تجريبي للاختبار فقط', 1, 1, SYSUTCDATETIME());

DECLARE @l1 uniqueidentifier = NEWID(), @l2 uniqueidentifier = NEWID(), @l3 uniqueidentifier = NEWID(), @draft uniqueidentifier = NEWID();
INSERT INTO EducationLessons (Id, LevelId, Title, [Type], [Text], [Order], IsPublished, CreatedAt) VALUES
 (@l1, @lvl, N'حرف الألف', 1, N'تعرّف على حرف الألف', 1, 1, SYSUTCDATETIME()),
 (@l2, @lvl, N'حرف الباء', 1, N'تعرّف على حرف الباء', 2, 1, SYSUTCDATETIME()),
 (@l3, @lvl, N'حرف التاء', 1, N'تعرّف على حرف التاء', 3, 1, SYSUTCDATETIME()),
 (@draft, @lvl, N'درس غير منشور', 1, NULL, 4, 0, SYSUTCDATETIME());

INSERT INTO EducationCards (Id, LessonId, Kind, [Text], MediaUrl, Caption, [Order]) VALUES
 (NEWID(), @l1, 1, N'أ', NULL, N'أَرْنَب', 1),
 (NEWID(), @l2, 1, N'ب', NULL, N'بَطَّة', 1),
 (NEWID(), @l3, 1, N'ت', NULL, N'تُفّاحَة', 1);

INSERT INTO EducationExercises (Id, LessonId, Question, ImageUrl, OptionsJson, CorrectIndex, [Order]) VALUES
 (NEWID(), @l1, N'أي حرف هذا: أ ؟', NULL, N'["الألف","الباء","التاء"]', 0, 1),
 (NEWID(), @l1, N'أي كلمة تبدأ بحرف الألف؟', NULL, N'["بَطَّة","أَرْنَب"]', 1, 2),
 (NEWID(), @l2, N'أي حرف هذا: ب ؟', NULL, N'["الباء","الثاء","الألف"]', 0, 1),
 (NEWID(), @l3, N'أي حرف هذا: ت ؟', NULL, N'["الباء","التاء"]', 1, 1);

-- Assign the whole level to the two foundation TEST students (matched by their fake names).
INSERT INTO EducationAssignments (Id, StudentId, LevelId, LessonId, StartDate, Status, CreatedAt, CreatedByUserId)
SELECT NEWID(), s.Id, @lvl, NULL, NULL, 1, SYSUTCDATETIME(), N'seed'
FROM Students s WHERE s.FullName IN (N'Foundation TEST', N'Both TEST');
PRINT 'seeded';
