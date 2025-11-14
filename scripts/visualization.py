"""
Simple Visualization Script for Analytics
Part 3: Optional Visualization/Dashboard
"""

import psycopg2
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys
import warnings

# Suppress warnings
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=FutureWarning)

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


def get_db_connection():
    """Get database connection"""
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5433'),
        database=os.getenv('DB_NAME', 'efiche'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres')
    )


def plot_encounters_per_month(conn):
    """Plot encounters per month"""
    query = """
        SELECT 
            dt.year,
            dt.month,
            dt.month_name,
            COUNT(DISTINCT fe.encounter_id) AS encounter_count
        FROM fact_encounters fe
        INNER JOIN dim_time dt ON fe.date_key = dt.date_key
        GROUP BY dt.year, dt.month, dt.month_name
        ORDER BY dt.year, dt.month
    """
    
    df = pd.read_sql_query(query, conn)
    df['date_label'] = df['month_name'].str[:3] + ' ' + df['year'].astype(str)
    
    plt.figure(figsize=(14, 6))
    plt.plot(df['date_label'], df['encounter_count'], marker='o', linewidth=2, markersize=6)
    plt.title('Number of Encounters per Month', fontsize=16, fontweight='bold')
    plt.xlabel('Month', fontsize=12)
    plt.ylabel('Number of Encounters', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('visualizations/encounters_per_month.png', dpi=300, bbox_inches='tight')
    print("Saved: visualizations/encounters_per_month.png")
    plt.close()


def plot_diagnoses_by_age_group(conn):
    """Plot most frequent diagnoses by age group"""
    query = """
        SELECT 
            dp.age_group,
            ddi.description AS diagnosis_description,
            COUNT(DISTINCT fe.encounter_id) AS encounter_count
        FROM fact_encounters fe
        INNER JOIN dim_patient dp ON fe.patient_key = dp.patient_key
        INNER JOIN dim_diagnosis ddi ON fe.diagnosis_key = ddi.diagnosis_key
        WHERE dp.age_group IS NOT NULL
        GROUP BY dp.age_group, ddi.description
        HAVING COUNT(DISTINCT fe.encounter_id) > 10
        ORDER BY dp.age_group, encounter_count DESC
    """
    
    df = pd.read_sql_query(query, conn)
    
    # Get top 5 diagnoses per age group
    top_diagnoses = df.groupby('age_group', group_keys=False).apply(
        lambda x: x.nlargest(5, 'encounter_count')
    )
    
    # Pivot for visualization
    pivot_df = top_diagnoses.pivot_table(
        index='age_group',
        columns='diagnosis_description',
        values='encounter_count',
        fill_value=0
    )
    
    plt.figure(figsize=(14, 8))
    pivot_df.plot(kind='bar', stacked=False, width=0.8)
    plt.title('Top Diagnoses by Age Group', fontsize=16, fontweight='bold')
    plt.xlabel('Age Group', fontsize=12)
    plt.ylabel('Number of Encounters', fontsize=12)
    plt.legend(title='Diagnosis', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.xticks(rotation=0)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig('visualizations/diagnoses_by_age_group.png', dpi=300, bbox_inches='tight')
    print("Saved: visualizations/diagnoses_by_age_group.png")
    plt.close()


def plot_modality_distribution(conn):
    """Plot procedure modality distribution"""
    query = """
        SELECT 
            dpr.modality,
            COUNT(DISTINCT fe.encounter_id) AS encounter_count
        FROM fact_encounters fe
        INNER JOIN dim_procedure dpr ON fe.procedure_key = dpr.procedure_key
        WHERE dpr.modality IS NOT NULL
        GROUP BY dpr.modality
        ORDER BY encounter_count DESC
    """
    
    df = pd.read_sql_query(query, conn)
    
    plt.figure(figsize=(10, 6))
    plt.barh(df['modality'], df['encounter_count'], color=sns.color_palette("husl", len(df)))
    plt.title('Procedure Modality Distribution', fontsize=16, fontweight='bold')
    plt.xlabel('Number of Encounters', fontsize=12)
    plt.ylabel('Modality', fontsize=12)
    plt.grid(True, alpha=0.3, axis='x')
    plt.tight_layout()
    plt.savefig('visualizations/modality_distribution.png', dpi=300, bbox_inches='tight')
    print("Saved: visualizations/modality_distribution.png")
    plt.close()


def plot_patient_encounter_stats(conn):
    """Plot patient encounter statistics"""
    query = """
        SELECT 
            COUNT(DISTINCT fe.encounter_id) * 1.0 / NULLIF(COUNT(DISTINCT fe.patient_key), 0) AS avg_encounters_per_patient,
            SUM(fe.procedure_count) * 1.0 / NULLIF(COUNT(DISTINCT fe.patient_key), 0) AS avg_procedures_per_patient,
            SUM(fe.report_count) * 1.0 / NULLIF(COUNT(DISTINCT fe.patient_key), 0) AS avg_reports_per_patient
        FROM fact_encounters fe
    """
    
    df = pd.read_sql_query(query, conn)
    
    metrics = ['avg_encounters_per_patient', 'avg_procedures_per_patient', 'avg_reports_per_patient']
    values = [df[metric].iloc[0] for metric in metrics]
    labels = ['Avg Encounters\nper Patient', 'Avg Procedures\nper Patient', 'Avg Reports\nper Patient']
    
    plt.figure(figsize=(10, 6))
    bars = plt.bar(labels, values, color=['#3498db', '#2ecc71', '#e74c3c'])
    plt.title('Average Studies per Patient', fontsize=16, fontweight='bold')
    plt.ylabel('Average Count', fontsize=12)
    plt.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bar, value in zip(bars, values):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.2f}',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('visualizations/patient_stats.png', dpi=300, bbox_inches='tight')
    print("Saved: visualizations/patient_stats.png")
    plt.close()


def main():
    """Generate all visualizations"""
    print("=" * 60)
    print("Generating Visualizations")
    print("=" * 60)
    
    # Create visualizations directory
    os.makedirs('visualizations', exist_ok=True)
    
    try:
        conn = get_db_connection()
        print("Connected to database")
        
        plot_encounters_per_month(conn)
        plot_diagnoses_by_age_group(conn)
        plot_modality_distribution(conn)
        plot_patient_encounter_stats(conn)
        
        conn.close()
        print("\n" + "=" * 60)
        print("All visualizations generated successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

