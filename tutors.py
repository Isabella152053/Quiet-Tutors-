
import pandas as pd 
from datetime import timedelta

# --------------------------------------------------
# Configuration
# --------------------------------------------------

TODAY = pd.Timestamp("2026-05-29")
QUIET_THRESHOLD_DAYS = 21

# --------------------------------------------------
# Load data
# --------------------------------------------------

# sessions = pd.read_csv("sessions.csv")
# tutors = pd.read_csv("tutors.csv")

sessions = pd.read_csv(r"C:\Users\Stacey\Desktop\tutor\files\sessions.csv")
tutors = pd.read_csv(r"C:\Users\Stacey\Desktop\tutor\files\tutors.csv")

sessions["date"] = pd.to_datetime(sessions["date"])

# --------------------------------------------------
# Calculate last session for each tutor name found
# in the session export
# --------------------------------------------------

last_sessions = (
    sessions.groupby("tutor_name")["date"]
    .max()
    .reset_index()
    .rename(columns={"date": "last_session"})
)

# --------------------------------------------------
# Match roster tutors with session history
# --------------------------------------------------

report = tutors.merge(
    last_sessions,
    left_on="name",
    right_on="tutor_name",
    how="left"
)

# --------------------------------------------------
# Calculate inactivity
# --------------------------------------------------

report["days_since_last_session"] = (
    TODAY - report["last_session"]
).dt.days

quiet_mask = (
    report["last_session"].isna()
    | (report["days_since_last_session"] >= QUIET_THRESHOLD_DAYS)
)

quiet_tutors = report.loc[quiet_mask].copy()

# --------------------------------------------------
# Create action-oriented status
# --------------------------------------------------

quiet_tutors["status"] = quiet_tutors["last_session"].apply(
    lambda x: "NO SESSIONS FOUND" if pd.isna(x) else "QUIET"
)

quiet_tutors = quiet_tutors[
    [
        "tutor_id",
        "name",
        "subject",
        "phone",
        "email",
        "last_session",
        "days_since_last_session",
        "status",
    ]
].sort_values(
    by=["days_since_last_session"],
    ascending=False,
    na_position="first"
)

# --------------------------------------------------
# Find session names that do not match the roster
# --------------------------------------------------

unmatched_session_names = sorted(
    set(last_sessions["tutor_name"]) - set(tutors["name"])
)

# --------------------------------------------------
# Output
# --------------------------------------------------

print("\n" + "=" * 70)
print("QUIET TUTOR REPORT")
print("=" * 70)
print(f"Reference date: {TODAY.date()}")
print(f"Quiet threshold: {QUIET_THRESHOLD_DAYS} days")
print(f"Quiet tutors found: {len(quiet_tutors)}")
print()

if len(quiet_tutors) > 0:
    print(
        quiet_tutors.to_string(
            index=False,
            justify="left"
        )
    )
else:
    print("No quiet tutors found.")

print("\n" + "=" * 70)
print("POSSIBLE NAME MISMATCHES")
print("=" * 70)

if unmatched_session_names:
    for name in unmatched_session_names:
        print(f"- {name}")
else:
    print("None")

# --------------------------------------------------
# Save report for operations team
# --------------------------------------------------

quiet_tutors.to_csv("quiet_tutors_report.csv", index=False)

print("\nSaved: quiet_tutors_report.csv")

