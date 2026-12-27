# -*- coding: utf-8 -*-
"""# CCDS-431 Social Web Analytics - Project.ipynb

# CCDS-431 Social Web Analytics - Project
 Multi-Layered Social Media Analysis for Business Value Creation
: Dataset: Social_Media_Advertising.csv

Layers Analyzed:
  Layer 1 - Apps / Platforms Layer
  Layer 2 - Actions Layer
  Layer 3 - Location Layer
  Layer 4 - Text Layer
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import warnings

warnings.filterwarnings('ignore')

"""LOAD & CLEAN DATA"""

# Load the dataset from CSV file
df = pd.read_csv('Social_Media_Advertising.csv')

# Remove dollar signs and commas from Acquisition_Cost, then convert to float
df['Acquisition_Cost'] = (
    df['Acquisition_Cost']
    .replace(r'[$,]', '', regex=True)
    .astype(float)
)

# Convert Date column from string to datetime format
df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

print("=" * 60)
print("DATASET OVERVIEW")
print("=" * 60)
print(f"Total records : {len(df):,}")
print(f"Total columns : {len(df.columns)}")
print(f"Columns       : {df.columns.tolist()}")
print("\nMissing values per column:")
print(df.isnull().sum())
print("\n")

"""# LAYER 1: APPS / PLATFORMS LAYER

Business Question:
  Which social media platform shows the highest performance
   of advertising campaigns?
"""

print("=" * 60)
print("LAYER 1: APPS / PLATFORMS LAYER")
print("=" * 60)

# Group campaigns by platform and compute average metrics
apps_summary = df.groupby('Channel_Used').agg(
    Total_Campaigns      = ('Campaign_ID',      'count'),
    Avg_ROI              = ('ROI',              'mean'),
    Avg_Conversion_Rate  = ('Conversion_Rate',  'mean'),
    Avg_Clicks           = ('Clicks',           'mean'),
    Avg_Impressions      = ('Impressions',      'mean'),
    Avg_Engagement       = ('Engagement_Score', 'mean'),
    Avg_Acquisition_Cost = ('Acquisition_Cost', 'mean')
).round(3)

# Sort platforms from best to worst by average ROI
apps_summary = apps_summary.sort_values('Avg_ROI', ascending=False)

print("Platform Performance Summary (sorted by ROI):")
print(apps_summary.to_string())
print("\n")

# ── Plot: Apps Layer ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle('Apps / Platforms Layer: Platform Performance Comparison',
             fontsize=14, fontweight='bold')

# Bar chart: Average ROI per platform
axes[0].bar(apps_summary.index, apps_summary['Avg_ROI'])
axes[0].set_title('Average ROI by Platform')
axes[0].set_xlabel('Platform')
axes[0].set_ylabel('Average ROI')
# Add value labels on top of each bar
for i, v in enumerate(apps_summary['Avg_ROI']):
    axes[0].text(i, v + 0.03, f'{v:.2f}', ha='center', fontsize=9)

# Bar chart: Average Conversion Rate per platform
axes[1].bar(apps_summary.index, apps_summary['Avg_Conversion_Rate'])
axes[1].set_title('Average Conversion Rate by Platform')
axes[1].set_xlabel('Platform')
axes[1].set_ylabel('Average Conversion Rate')
# Add value labels on top of each bar
for i, v in enumerate(apps_summary['Avg_Conversion_Rate']):
    axes[1].text(i, v + 0.002, f'{v:.3f}', ha='center', fontsize=9)

plt.tight_layout()
plt.savefig('01_apps_platforms_layer.png', dpi=150, bbox_inches='tight')
plt.show()
print("[Chart saved: '01_apps_platforms_layer.png']")
print("\n")

"""# LAYER 2: ACTIONS LAYER
*   Business Questions:  Which target audience or customer segment receives high clicks but has a low conversion rate?

*   How does acquisition cost relate to ROI, and what budget range appears to achieve the best return?



"""

print("=" * 60)
print("LAYER 2: ACTIONS LAYER")
print("=" * 60)

# Compute overall action metrics across all campaigns
actions_summary = df.agg(
    Total_Clicks        = ('Clicks',           'sum'),
    Total_Impressions   = ('Impressions',      'sum'),
    Avg_Clicks          = ('Clicks',           'mean'),
    Avg_Impressions     = ('Impressions',      'mean'),
    Avg_Engagement      = ('Engagement_Score', 'mean'),
    Avg_Conversion_Rate = ('Conversion_Rate',  'mean'),
    Avg_ROI             = ('ROI',              'mean')
).round(3)

print("Overall Actions Summary:")
print(actions_summary.to_string())
print("\n")

# --- Click-to-Convert Gap by Target Audience and Customer Segment ---
# Group by audience and segment to compare clicks vs conversion rate
audience_summary = df.groupby(
    ['Target_Audience', 'Customer_Segment']
).agg(
    Total_Campaigns      = ('Campaign_ID',      'count'),
    Avg_Clicks           = ('Clicks',           'mean'),
    Avg_Conversion_Rate  = ('Conversion_Rate',  'mean'),
    Avg_Engagement       = ('Engagement_Score', 'mean'),
    Avg_ROI              = ('ROI',              'mean'),
    Avg_Acquisition_Cost = ('Acquisition_Cost', 'mean')
).round(3)

# Normalize clicks and conversion rate to 0-1 scale
# then subtract to get the gap: positive = high clicks but low conversion
audience_summary['Click_Convert_Gap'] = (
    audience_summary['Avg_Clicks'] / audience_summary['Avg_Clicks'].max()
    - audience_summary['Avg_Conversion_Rate'] / audience_summary['Avg_Conversion_Rate'].max()
).round(3)

# Sort by gap descending: top = clicks most but converts least
audience_gap = audience_summary.sort_values('Click_Convert_Gap', ascending=False)

print("Top 10 Segments: High Clicks but Low Conversion:")
print(audience_gap.head(10).to_string())
print("\n")

# --- ROI vs Acquisition Cost (Diminishing Returns) ---
# Divide Acquisition_Cost into 10 equal-width buckets
df['Cost_Bucket'] = pd.cut(
    df['Acquisition_Cost'],
    bins=10,
    precision=0
)

# Calculate average ROI per cost bucket to find the peak ROI range
roi_by_cost = df.groupby('Cost_Bucket', observed=True).agg(
    Avg_Acquisition_Cost = ('Acquisition_Cost', 'mean'),
    Avg_ROI              = ('ROI',              'mean'),
    Avg_Conversion_Rate  = ('Conversion_Rate',  'mean'),
    Total_Campaigns      = ('Campaign_ID',      'count')
).round(3).dropna()

print("ROI by Acquisition Cost Buckets:")
print(roi_by_cost.to_string())
print("\n")

# Find the cost bucket where ROI reaches its peak
peak_idx  = roi_by_cost['Avg_ROI'].idxmax()
peak_cost = roi_by_cost.loc[peak_idx, 'Avg_Acquisition_Cost']
peak_roi  = roi_by_cost.loc[peak_idx, 'Avg_ROI']

print(f"Peak ROI: ${peak_cost:,.2f} average cost → ROI = {peak_roi:.3f}")
print("\n")

# ── Plot: Actions Layer ──────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.suptitle('Actions Layer: Click Behavior and ROI vs Acquisition Cost',
             fontsize=14, fontweight='bold')

# Prepare top 10 gap segments for chart
gap_plot = audience_gap.head(10).reset_index()
gap_plot['Segment_Label'] = (
    gap_plot['Target_Audience'] + " | " + gap_plot['Customer_Segment']
)

# Horizontal bar chart: High clicks but low conversion segments
axes[0].barh(gap_plot['Segment_Label'], gap_plot['Click_Convert_Gap'])
axes[0].set_title('High Clicks but Low Conversion Segments')
axes[0].set_xlabel('Click-to-Convert Gap (higher = clicks more, converts less)')
axes[0].set_ylabel('Target Audience | Customer Segment')
axes[0].invert_yaxis()  # Highest gap at the top
for i, v in enumerate(gap_plot['Click_Convert_Gap']):
    axes[0].text(v + 0.001, i, f'{v:.3f}', va='center', fontsize=9)

# Line chart: Average ROI across acquisition cost ranges
axes[1].plot(
    roi_by_cost['Avg_Acquisition_Cost'],
    roi_by_cost['Avg_ROI'],
    marker='o', linewidth=2
)
axes[1].set_title('Average ROI by Acquisition Cost Range')
axes[1].set_xlabel('Average Acquisition Cost ($)')
axes[1].set_ylabel('Average ROI')
axes[1].xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f'${int(x):,}'))
# Annotate the peak ROI point
axes[1].annotate(
    f'Peak ROI\n${peak_cost:,.0f}',
    xy=(peak_cost, peak_roi),
    xytext=(peak_cost + 1000, peak_roi - 0.05),
    arrowprops=dict(arrowstyle='->'),
    fontsize=9
)

plt.tight_layout()
plt.savefig('02_actions_layer.png', dpi=150, bbox_inches='tight')
plt.show()
print("[Chart saved: '02_actions_layer.png']")
print("\n")

"""# LAYER 3: LOCATION LAYER
Business Question:  
Which cities show the strongest advertising performance
in terms of ROI, engagement, and conversion rate?

"""

print("=" * 60)
print("LAYER 3: LOCATION LAYER")
print("=" * 60)

# Group campaigns by city and compute average performance metrics
location_summary = df.groupby('Location').agg(
    Total_Campaigns      = ('Campaign_ID',      'count'),
    Avg_ROI              = ('ROI',              'mean'),
    Avg_Conversion_Rate  = ('Conversion_Rate',  'mean'),
    Avg_Clicks           = ('Clicks',           'mean'),
    Avg_Impressions      = ('Impressions',      'mean'),
    Avg_Engagement       = ('Engagement_Score', 'mean'),
    Avg_Acquisition_Cost = ('Acquisition_Cost', 'mean')
).round(3)

# Sort cities from best to worst by average ROI
location_summary = location_summary.sort_values('Avg_ROI', ascending=False)

print("Location Performance Summary (sorted by ROI):")
print(location_summary.to_string())
print("\n")

# ── Plot: Location Layer ─────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle('Location Layer: Geographic Campaign Performance',
             fontsize=14, fontweight='bold')

# Bar chart: Average ROI per city
axes[0].bar(location_summary.index, location_summary['Avg_ROI'])
axes[0].set_title('Average ROI by Location')
axes[0].set_xlabel('Location')
axes[0].set_ylabel('Average ROI')
axes[0].tick_params(axis='x', rotation=20)
for i, v in enumerate(location_summary['Avg_ROI']):
    axes[0].text(i, v + 0.03, f'{v:.2f}', ha='center', fontsize=9)

# Bar chart: Average Engagement Score per city
axes[1].bar(location_summary.index, location_summary['Avg_Engagement'])
axes[1].set_title('Average Engagement Score by Location')
axes[1].set_xlabel('Location')
axes[1].set_ylabel('Average Engagement Score')
axes[1].tick_params(axis='x', rotation=20)
for i, v in enumerate(location_summary['Avg_Engagement']):
    axes[1].text(i, v + 0.02, f'{v:.2f}', ha='center', fontsize=9)

plt.tight_layout()
plt.savefig('03_location_layer.png', dpi=150, bbox_inches='tight')
plt.show()
print("[Chart saved: '03_location_layer.png']")
print("\n")

"""# LAYER 4: TEXT LAYER
Business Question:
How do textual campaign attributes such as language,
campaign goal, and customer segment relate to
 campaign performance (ROI, engagement, conversion rate)?

"""

print("=" * 60)
print("LAYER 4: TEXT LAYER")
print("=" * 60)

# --- Analysis 1: Performance by Language ---
# Group by language to see which language campaigns perform best
language_summary = df.groupby('Language').agg(
    Total_Campaigns      = ('Campaign_ID',      'count'),
    Avg_ROI              = ('ROI',              'mean'),
    Avg_Conversion_Rate  = ('Conversion_Rate',  'mean'),
    Avg_Clicks           = ('Clicks',           'mean'),
    Avg_Engagement       = ('Engagement_Score', 'mean'),
    Avg_Acquisition_Cost = ('Acquisition_Cost', 'mean')
).round(3)

# Sort by ROI to see best-performing language first
language_summary = language_summary.sort_values('Avg_ROI', ascending=False)
print("Performance by Language (sorted by ROI):")
print(language_summary.to_string())
print("\n")

# --- Analysis 2: Performance by Campaign Goal ---
# Group by campaign goal to identify which objective drives best ROI
goal_summary = df.groupby('Campaign_Goal').agg(
    Total_Campaigns      = ('Campaign_ID',      'count'),
    Avg_ROI              = ('ROI',              'mean'),
    Avg_Conversion_Rate  = ('Conversion_Rate',  'mean'),
    Avg_Clicks           = ('Clicks',           'mean'),
    Avg_Engagement       = ('Engagement_Score', 'mean'),
    Avg_Acquisition_Cost = ('Acquisition_Cost', 'mean')
).round(3)

# Sort by ROI to see best-performing goal first
goal_summary = goal_summary.sort_values('Avg_ROI', ascending=False)
print("Performance by Campaign Goal (sorted by ROI):")
print(goal_summary.to_string())
print("\n")

# --- Analysis 3: Performance by Customer Segment ---
# Group by customer segment to identify which interest category performs best
segment_summary = df.groupby('Customer_Segment').agg(
    Total_Campaigns      = ('Campaign_ID',      'count'),
    Avg_ROI              = ('ROI',              'mean'),
    Avg_Conversion_Rate  = ('Conversion_Rate',  'mean'),
    Avg_Clicks           = ('Clicks',           'mean'),
    Avg_Engagement       = ('Engagement_Score', 'mean'),
    Avg_Acquisition_Cost = ('Acquisition_Cost', 'mean')
).round(3)

# Sort by ROI to see best-performing segment first
segment_summary = segment_summary.sort_values('Avg_ROI', ascending=False)
print("Performance by Customer Segment (sorted by ROI):")
print(segment_summary.to_string())
print("\n")

# ── Plot: Text Layer ─────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.suptitle('Text Layer: Performance by Language, Campaign Goal, and Customer Segment',
             fontsize=13, fontweight='bold')

# Bar chart: Average ROI by Language
axes[0].bar(language_summary.index, language_summary['Avg_ROI'])
axes[0].set_title('Average ROI by Language')
axes[0].set_xlabel('Language')
axes[0].set_ylabel('Average ROI')
for i, v in enumerate(language_summary['Avg_ROI']):
    axes[0].text(i, v + 0.03, f'{v:.2f}', ha='center', fontsize=9)

# Bar chart: Average ROI by Campaign Goal
axes[1].bar(goal_summary.index, goal_summary['Avg_ROI'])
axes[1].set_title('Average ROI by Campaign Goal')
axes[1].set_xlabel('Campaign Goal')
axes[1].set_ylabel('Average ROI')
axes[1].tick_params(axis='x', rotation=15)
for i, v in enumerate(goal_summary['Avg_ROI']):
    axes[1].text(i, v + 0.03, f'{v:.2f}', ha='center', fontsize=9)

# Bar chart: Average ROI by Customer Segment
axes[2].bar(segment_summary.index, segment_summary['Avg_ROI'])
axes[2].set_title('Average ROI by Customer Segment')
axes[2].set_xlabel('Customer Segment')
axes[2].set_ylabel('Average ROI')
axes[2].tick_params(axis='x', rotation=15)
for i, v in enumerate(segment_summary['Avg_ROI']):
    axes[2].text(i, v + 0.03, f'{v:.2f}', ha='center', fontsize=9)

plt.tight_layout()
plt.savefig('04_text_layer.png', dpi=150, bbox_inches='tight')
plt.show()
print("[Chart saved: '04_text_layer.png']")
print("\n")

"""# CORRELATION ANALYSIS
Purpose:
   Examine the statistical relationships between all
   numeric campaign performance metrics.
   Strong positive correlation means metrics move together;
 negative means they move in opposite directions.
"""

print("=" * 60)
print("CORRELATION ANALYSIS")
print("=" * 60)

# Select only numeric columns relevant to campaign performance
numeric_cols = [
    'Clicks', 'Impressions', 'Engagement_Score',
    'Conversion_Rate', 'Acquisition_Cost', 'ROI'
]

# Compute pairwise Pearson correlation between all selected metrics
correlation_matrix = df[numeric_cols].corr().round(3)

print("Correlation Matrix:")
print(correlation_matrix.to_string())
print("\n")

# ── Plot: Correlation Heatmap ────────────────────────────────
plt.figure(figsize=(8, 6))

# Display correlation matrix as a color-coded heatmap
im = plt.imshow(correlation_matrix, vmin=-1, vmax=1)
plt.colorbar(im, label='Correlation Coefficient')

plt.xticks(range(len(numeric_cols)), numeric_cols, rotation=45, ha='right')
plt.yticks(range(len(numeric_cols)), numeric_cols)
plt.title('Correlation Matrix of Campaign Performance Metrics')

# Annotate each cell with its correlation value
for i in range(len(numeric_cols)):
    for j in range(len(numeric_cols)):
        plt.text(
            j, i,
            str(correlation_matrix.iloc[i, j]),
            ha='center', va='center', fontsize=9
        )

plt.tight_layout()
plt.savefig('05_correlation_matrix.png', dpi=150, bbox_inches='tight')
plt.show()
print("[Chart saved: '05_correlation_matrix.png']")
print("\n")

"""# INTEGRATED MULTI-LAYER ANALYSIS

 Purpose:
  Combine all four layers (Apps, Actions, Location, Text)
  into a single unified Performance Score per combination.
  This helps identify the best platform, location, and
  campaign setup to maximize ROI and engagement.
"""

print("=" * 60)
print("INTEGRATED MULTI-LAYER ANALYSIS")
print("=" * 60)

# Group by platform, location, campaign goal, and language (all four layers)
integration = df.groupby(
    ['Channel_Used', 'Location', 'Campaign_Goal', 'Language']
).agg(
    Total_Campaigns      = ('Campaign_ID',      'count'),
    Avg_ROI              = ('ROI',              'mean'),
    Avg_Conversion_Rate  = ('Conversion_Rate',  'mean'),
    Avg_Clicks           = ('Clicks',           'mean'),
    Avg_Impressions      = ('Impressions',      'mean'),
    Avg_Engagement       = ('Engagement_Score', 'mean'),
    Avg_Acquisition_Cost = ('Acquisition_Cost', 'mean')
).round(3)

# Normalize each metric to 0-1 scale so they can be averaged fairly
metrics_to_normalize = [
    'Avg_ROI', 'Avg_Conversion_Rate', 'Avg_Clicks', 'Avg_Engagement'
]

for col in metrics_to_normalize:
    col_min = integration[col].min()
    col_max = integration[col].max()
    # Min-max normalization: (value - min) / (max - min)
    integration[col + '_Norm'] = (
        (integration[col] - col_min) / (col_max - col_min)
    ).round(3)

# Performance Score = average of all four normalized metrics
# Higher score means better overall campaign performance
integration['Performance_Score'] = (
    integration[[
        'Avg_ROI_Norm', 'Avg_Conversion_Rate_Norm',
        'Avg_Clicks_Norm', 'Avg_Engagement_Norm'
    ]].mean(axis=1)
).round(3)

# Sort to show best-performing combinations at the top
integration = integration.sort_values('Performance_Score', ascending=False)

print("Top 10 Integrated Combinations (Platform × Location × Goal × Language):")
print(
    integration[[
        'Total_Campaigns', 'Avg_ROI', 'Avg_Conversion_Rate',
        'Avg_Clicks', 'Avg_Engagement', 'Performance_Score'
    ]].head(10).to_string()
)
print("\n")

# Save full integrated results to CSV for use in the report appendix
integration.to_csv('integrated_multi_layer_results.csv')
print("[Integrated results saved: 'integrated_multi_layer_results.csv']")
print("\n")

"""# INTEGRATION HEATMAP: PLATFORM × LOCATION
Purpose:Visualize which platform performs best in each city using a color-coded Performance Score heatmap.
"""

# Compute performance score at the Platform × Location level
platform_location = df.groupby(['Channel_Used', 'Location']).agg(
    Avg_ROI             = ('ROI',              'mean'),
    Avg_Conversion_Rate = ('Conversion_Rate',  'mean'),
    Avg_Clicks          = ('Clicks',           'mean'),
    Avg_Engagement      = ('Engagement_Score', 'mean')
).round(3)

# Normalize each metric to 0-1 scale
for col in ['Avg_ROI', 'Avg_Conversion_Rate', 'Avg_Clicks', 'Avg_Engagement']:
    col_min = platform_location[col].min()
    col_max = platform_location[col].max()
    platform_location[col + '_Norm'] = (
        (platform_location[col] - col_min) / (col_max - col_min)
    ).round(3)

# Combined Performance Score per platform-location pair
platform_location['Performance_Score'] = (
    platform_location[[
        'Avg_ROI_Norm', 'Avg_Conversion_Rate_Norm',
        'Avg_Clicks_Norm', 'Avg_Engagement_Norm'
    ]].mean(axis=1)
).round(3)

# Reshape to matrix: rows = platforms, columns = cities
pivot = platform_location['Performance_Score'].unstack(level='Location')

fig, ax = plt.subplots(figsize=(10, 5))
fig.suptitle('Integrated Performance Score Heatmap: Platform × Location',
             fontsize=13, fontweight='bold')

# Draw heatmap using a color scale
im = ax.imshow(pivot.values, aspect='auto', vmin=0, vmax=1)

ax.set_xticks(range(len(pivot.columns)))
ax.set_xticklabels(pivot.columns, rotation=25, ha='right')
ax.set_yticks(range(len(pivot.index)))
ax.set_yticklabels(pivot.index)

# Annotate each cell with its score value
for i in range(len(pivot.index)):
    for j in range(len(pivot.columns)):
        value = pivot.values[i][j]
        if not pd.isna(value):
            ax.text(
                j, i, f'{value:.2f}',
                ha='center', va='center',
                fontsize=10, fontweight='bold'
            )

plt.colorbar(im, ax=ax, label='Performance Score (0 = lowest, 1 = highest)')
plt.tight_layout()
plt.savefig('06_integrated_heatmap_platform_location.png', dpi=150, bbox_inches='tight')
plt.show()
print("[Chart saved: '06_integrated_heatmap_platform_location.png']")
print("\n")

"""# FINAL BUSINESS INSIGHTS SUMMARY

Purpose:Print a concise summary of the key findings
from all four layers and the integrated analysis.
"""

print("=" * 60)
print("FINAL BUSINESS INSIGHTS SUMMARY")
print("=" * 60)

# Extract top result from each layer
best_platform       = apps_summary.index[0]
best_platform_roi   = apps_summary.iloc[0]['Avg_ROI']

best_location       = location_summary.index[0]
best_location_roi   = location_summary.iloc[0]['Avg_ROI']

best_language       = language_summary.index[0]
best_language_roi   = language_summary.iloc[0]['Avg_ROI']

best_goal           = goal_summary.index[0]
best_goal_roi       = goal_summary.iloc[0]['Avg_ROI']

best_segment        = segment_summary.index[0]
best_segment_roi    = segment_summary.iloc[0]['Avg_ROI']

highest_gap         = audience_gap.index[0]
highest_gap_value   = audience_gap.iloc[0]['Click_Convert_Gap']

best_integration       = integration.index[0]
best_integration_score = integration.iloc[0]['Performance_Score']

print(f"1. Best platform by ROI          : {best_platform} → ROI = {best_platform_roi:.3f}")
print(f"2. Best location by ROI          : {best_location} → ROI = {best_location_roi:.3f}")
print(f"3. Best language by ROI          : {best_language} → ROI = {best_language_roi:.3f}")
print(f"4. Best campaign goal by ROI     : {best_goal} → ROI = {best_goal_roi:.3f}")
print(f"5. Best customer segment by ROI  : {best_segment} → ROI = {best_segment_roi:.3f}")
print(f"6. High clicks / low conversion  : {highest_gap} → Gap = {highest_gap_value:.3f}")
print(f"7. Peak ROI acquisition cost     : ~${peak_cost:,.2f}")
print(f"8. Best integrated combination   : {best_integration}")
print(f"   Performance Score             : {best_integration_score:.3f}")

print("\n")
print("=" * 60)
print("ANALYSIS COMPLETE")
print("All charts and results saved successfully.")
print("=" * 60)