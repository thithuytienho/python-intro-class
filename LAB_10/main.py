############################################
# Survival Analysis Lab # LAB.10, 2026 (C) #
# -------------11/1/2026----------------- #
# Thi Thuy Tien Ho # thithuytienho@usf.edu #
# ---------------------------------------- #
# For research and educational use         #
# only, not for clinical decisions.        #
############################################

# Imports
import matplotlib.pyplot as plt
import pandas as pd
from lifelines import KaplanMeierFitter, CoxPHFitter
from lifelines.statistics import logrank_test

# Specify data file path
km_csv_file_path = "km_logrank_readmission.csv"
cox_csv_file_path = "cox_ph_heart_failure_survival.csv"

# Specify Kaplan-Meier column roles and names
km_time_column = "time_days"
km_event_column = "readmitted"
km_group_column = "treatment_group"

# Specify Cox Model column roles and names
cox_time_column = "time_months"
cox_event_column = "death"

numeric_covariates = [
    "age",
    "bmi",
    "systolic_bp",
    "ejection_fraction",
    "nyha_class"
]

binary_covariates = [
    "diabetes",
    "smoker",
    "chronic_kidney_disease",
    "beta_blocker"
]

# Load data
km_df = pd.read_csv(km_csv_file_path)

# Examine dataset structure
print("/n---Readmission Dataset---")
km_df.info()
print(km_df.head())

# Check Required Columns
required_km_columns = [
    km_time_column,
    km_event_column,
    km_group_column
]

missing_km_columns = [column for column in required_km_columns if column not in km_df.columns]

if missing_km_columns:
    raise ValueError(f"Missing readmission columns: {missing_km_columns}")

# Initialize Kaplan-Meier Fitter
kmf = KaplanMeierFitter()
fig, ax = plt.subplots(figsize=(10, 6))

# Separate Treatment Groups
standard_care = km_df[km_df[km_group_column] == "Standard care"]
telehealth = km_df[km_df[km_group_column] == "Telehealth follow-up"]

# Check both treatment groups
if standard_care.empty or telehealth.empty:
    raise ValueError("Both treatment groups must be present in the dataset.")

# Plot Kaplan-Meier Curves
for group_name, group_df in [("Standard care", standard_care),("Telehealth follow-up", telehealth)]:
    kmf.fit(
        durations=group_df[km_time_column],
        event_observed=group_df[km_event_column],
        label=f"Group: {group_name}",
    )
    # show_censors=True adds tick marks where data points were censored
    kmf.plot_survival_function(ax=ax, show_censors=True)

# Perform Log-Rank Test
logrank_result = logrank_test(
        durations_A=standard_care[km_time_column],
        durations_B=telehealth[km_time_column],
        event_observed_A=standard_care[km_event_column],
        event_observed_B=telehealth[km_event_column]
    )
print("Log-rank test: Standard Care vs. Telehealth")
print(f" n (Standard care) = {len(standard_care)}")
print(f" n (Telehealth) = {len(telehealth)}")
print (f"test statistic (chi-square) = {logrank_result.test_statistic:.4f}")
print (f"p-value = {logrank_result.p_value:.4g}")

# Log_rank P value
p = logrank_result.p_value
p_text = "p < 0.001" if p < 0.001 else f"p = {p:.3f}"
ax.text(
    0.97, 0.97,
    f"Log-rank test/n{p_text}",
    transform = ax.transAxes,
    ha = "right",
    va = "top",
    fontsize = 11,
    bbox = dict(boxstyle = "round", facecolor = "white", alpha = 0.8),
    )

# Format Kaplan-Meier Figure
ax.set_title("Kaplan-Meier: Time to Hospital Readmission",fontsize=14)
ax.set_xlabel("Days after discharge", fontsize=12)
ax.set_ylabel("Readmission-Free Survival Probability", fontsize=12)
ax.set_xlim(0, 180)
ax.set_ylim(0, 1.05)
ax.grid(True, linestyle="--", alpha=0.6)
ax.legend(loc="lower left")
plt.tight_layout()
plt.savefig("kaplan_meier_logrank.png", dpi=300)
plt.show()

# Load Heart Failure Survival Data
cox_df = pd.read_csv(cox_csv_file_path)

# Examine Dataset Structure
print("/n--- Heart Failure Survival Dataset ---")
cox_df.info()
print(cox_df.head())

# Convert Sex to a Binary Variable: Female = 0, Male = 1
sex_values = cox_df["sex"].astype(str).str.strip().str.lower()

if not set(sex_values.dropna().unique()).issubset({"male", "female"}):
    raise ValueError("The sex column must contain 'Male' and 'Female' values.")

cox_df["male"] = (sex_values == "male").astype(int)

# Prepare Cox Model Data
model_columns = ([cox_time_column, cox_event_column, "male"] + numeric_covariates + binary_covariates)
model_df = cox_df[model_columns].apply(pd.to_numeric, errors="coerce").dropna()

# Fit Cox Proportional Hazards Model
cph = CoxPHFitter()
cph.fit(model_df, duration_col=cox_time_column, event_col=cox_event_column)

# Results
print("/n--- Cox Proportional Hazards Results ---")
cph.print_summary(decimals=3)
print(f"/nConcordance index: {cph.concordance_index_:.3f}")

# Check Proportional Hazards Assumption
print("/n--- Proportional Hazards Assumption Check ---")
cph.check_assumptions(model_df,p_value_threshold=0.05,show_plots=False)

# Plot 1: Hazard Ratios (Forest Plot)
fig, ax = plt.subplots(figsize=(9,6))
cph.plot(hazard_ratios=True, ax=ax)
ax.axvline(1, color="gray", linestyle="--")
ax.set_title("Cox PH model: Hazard Ratios (95% CI)", fontsize=14)
ax.set_ylabel("Covariates", fontsize=12)
ax.set_xlabel("Hazard Ratio", fontsize=12)
plt.tight_layout()
plt.savefig("cox_hazard_ratios.png", dpi=300)
plt.show()

# Plot Adjusted Predicted Survival by Sex
# Use median values of other covariates as reference.
reference_profile = model_df[
    ["male"] + numeric_covariates + binary_covariates
].median().to_frame().T

female_profile = reference_profile.copy()
male_profile = reference_profile.copy()

female_profile["male"] = 0
male_profile["male"] = 1

sex_profiles = pd.concat(
    [female_profile, male_profile],
    ignore_index=True
)

sex_profiles.index = ["Female", "Male"]

fig, ax = plt.subplots(figsize=(10, 6))
cph.predict_survival_function(sex_profiles).plot(ax=ax)

ax.set_title("Adjusted Predicted Survival by Sex", fontsize=14)
ax.set_xlabel("Months after heart failure diagnosis", fontsize=12)
ax.set_ylabel("Survival Probability", fontsize=12)
ax.set_xlim(0, 36)
ax.set_ylim(0, 1.05)
ax.grid(True, linestyle="--", alpha=0.6)
plt.tight_layout()
plt.savefig("cox_predicted_survival_by_sex.png", dpi=300)
plt.show()