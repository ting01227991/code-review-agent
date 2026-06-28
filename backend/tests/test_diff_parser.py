from app.services.diff_parser import parse_unified_diff


SAMPLE_DIFF = """diff --git a/app/main.py b/app/main.py
index 1111111..2222222 100644
--- a/app/main.py
+++ b/app/main.py
@@ -1,4 +1,6 @@
 import os
 
-print("debug")
+password = "secret"
+eval(user_input)
+logger.info("ready")
 return True
diff --git a/src/api.ts b/src/api.ts
--- a/src/api.ts
+++ b/src/api.ts
@@ -10,3 +10,4 @@ export function callApi() {
   const url = "/api/users"
+  return fetch(url)
 }
"""


def test_parse_unified_diff_extracts_files_hunks_lines_and_languages():
    files = parse_unified_diff(SAMPLE_DIFF)

    assert [file.filename for file in files] == ["app/main.py", "src/api.ts"]
    assert files[0].language == "python"
    assert files[0].additions == 3
    assert files[0].deletions == 1
    assert files[0].hunks[0].new_start == 1
    added_lines = [line for line in files[0].hunks[0].changed_lines if line.change_type == "added"]
    assert added_lines[0].line_number == 3
    assert added_lines[0].content == 'password = "secret"'
    assert files[1].language == "typescript"
    assert files[1].hunks[0].changed_lines[-2].line_number == 11
    assert files[1].hunks[0].changed_lines[-2].change_type == "added"


def test_parse_unified_diff_handles_new_file_headers():
    diff = """diff --git a/dev/null b/new.sql
--- /dev/null
+++ b/new.sql
@@ -0,0 +1,2 @@
+SELECT * FROM users WHERE id = {user_id}
+COMMIT;
"""

    files = parse_unified_diff(diff)

    assert len(files) == 1
    assert files[0].filename == "new.sql"
    assert files[0].language == "sql"
    assert files[0].additions == 2
    assert files[0].deletions == 0
    assert files[0].hunks[0].changed_lines[0].line_number == 1
