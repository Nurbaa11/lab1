#!/usr/bin/env bash
# Reproduces baseline defects of phonebook.py against a THROWAWAY PostgreSQL.
# Usage (from repo root, Git Bash):
#   docker run -d --name pb-a05-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=pp2 \
#       -p 5432:5432 postgres:17-alpine
#   bash scripts/repro_baseline.sh [git-ref]   # default ref: baseline
# Never point this at a real database: scenario R4 deletes every row.
set -u
REF="${1:-baseline}"
PY="${PY:-.venv/Scripts/python}"
WORK="$(mktemp -d)"
git show "$REF:phonebook.py" > "$WORK/phonebook.py"
printf 'name,surname,phone\n' > "$WORK/header_only.csv"
cp phonebook.csv "$WORK/phonebook.csv" 2>/dev/null || true

psql_() { docker exec -i pb-a05-pg psql -U postgres -d pp2 -qtA -c "$1"; }
reset() {
  psql_ "DROP TABLE IF EXISTS phonebook;" >/dev/null
  if [ "${1:-}" = seed ]; then
    psql_ "CREATE TABLE phonebook (user_id SERIAL PRIMARY KEY, name VARCHAR(255) NOT NULL, surname VARCHAR(255) NOT NULL, phone VARCHAR(255) NOT NULL);
           INSERT INTO phonebook (name, surname, phone) VALUES
           ('Aigerim','Sadykova','+77010000001'),('Bolat','Nurlanov','+77010000002'),('Dana','Serikova','+77010000003');" >/dev/null
  fi
}
run() {  # $1 = id/title, $2 = stdin
  echo "=================================================================="
  echo "### $1"
  echo "stdin: $(printf '%q' "$2")"
  echo "------------------------------------------------------------------"
  local root; root="$(pwd)"
  (cd "$WORK" && printf '%b' "$2" | "$root/$PY" phonebook.py > "$WORK/out.txt" 2>&1; echo $? > "$WORK/rc")
  grep -vE '^\s*$|List of the commands|Type "' "$WORK/out.txt" | tail -n 12
  echo "[exit code: $(cat "$WORK/rc")]"
  echo "rows in table after run: $(psql_ 'SELECT count(*) FROM phonebook;' 2>&1)"
}

# UTF-8 output so the table borders print on Windows; R0b re-runs without it.
export PYTHONIOENCODING=utf-8
echo "# Baseline reproduction, ref=$REF ($(git rev-parse --short "$REF")), $(date '+%Y-%m-%d %H:%M')"

reset seed; run "R0 happy path: show all rows (s)" 's\nf\n'
reset seed; PYTHONIOENCODING= run "R0b show all rows with the default Windows console encoding (cp1251)" 's
f
'
reset seed; run "R0c console insert then exit (f) commits: expect 4 rows" 'i
con
Erlan
Test
+77019999999
f
'
reset seed; run "R1 search by name prefix works (8 -> name -> 'Ai')" '8\nname\nAi\nf\n'
reset seed; run "R2 search by surname crashes (8 -> surname)" '8\nsurname\nSad\nf\n'
reset seed; run "R3 search by number crashes: column 'number' does not exist" '8\nphone\n+7701\nf\n'
reset seed; run "R4 SQL injection in name search: dumps all rows" "8\nname\nzzz' OR 1=1 --\nf\n"
reset seed; run "R5 SQL injection in name search: deletes all rows, committed on exit" "8\nname\nx'; DELETE FROM phonebook; SELECT 1 --\nf\n"
reset seed; run "R6 SQL injection via column name in query (q)" 'q\n1=1 OR name\nnobody\nf\n'
reset seed; run "R7 console insert is lost if the session later crashes: expect 3 rows, not 4" 'i\ncon\nErlan\nTest\n+77019999999\n8\nphone\n1\n'
reset seed; run "R8 CSV import of the repo's own empty phonebook.csv crashes" 'i\ncsv\nphonebook.csv\nf\n'
reset seed; run "R9 CSV import, header-only file (valid) works" 'i\ncsv\nheader_only.csv\nf\n'
reset seed; run "R10 pagination with page 0 crashes (negative OFFSET)" 'p\n2\n0\nf\n'
reset seed; run "R11 pagination with non-number is handled" 'p\nabc\nf\n'
reset seed; run "R12 bulk insert with non-number count crashes (9)" '9\ntwo\nf\n'
reset seed; run "R13 delete is parameterized: injection string deletes nothing" "d\n' OR 1=1 --\nf\n"
rm -rf "$WORK"
