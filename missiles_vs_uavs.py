import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings

# Απόκρυψη warnings
warnings.filterwarnings('ignore')

# 1. Φόρτωση Δεδομένων
df_models = pd.read_csv('missiles_and_uavs.csv', encoding='utf-8', encoding_errors='replace')
df_daily = pd.read_csv('missile_attacks_daily.csv', encoding='utf-8', encoding_errors='replace')


# 2. Καθαρισμός και προετοιμασία δεδομένων κόστους
def clean_cost(cost_val):
    if pd.isna(cost_val):
        return np.nan
    clean_str = str(cost_val).replace('$', '').replace(',', '').replace(' ', '').strip()
    try:
        return float(clean_str)
    except ValueError:
        return np.nan


df_models['unit_cost_min_clean'] = df_models['unit_cost_min'].apply(clean_cost)
df_models['unit_cost_max_clean'] = df_models['unit_cost_max'].apply(clean_cost)
df_models['unit_cost_avg'] = df_models[['unit_cost_min_clean', 'unit_cost_max_clean']].mean(axis=1)

model_cost_dict = dict(zip(df_models['model'], df_models['unit_cost_avg']))
model_category_dict = dict(zip(df_models['model'], df_models['category']))


# 3. Διαχείριση Συνδυαστικών Χτυπημάτων & "Unknown" Drones
def parse_combined_models(model_string):
    if pd.isna(model_string):
        return pd.Series({'broad_category': 'Unknown', 'avg_unit_cost': np.nan})

    sub_models = [m.strip() for m in str(model_string).split(' and ')]
    costs = []
    categories = []

    for m in sub_models:
        matched_cost = model_cost_dict.get(m, np.nan)
        cat = model_category_dict.get(m)

        # Αν δεν υπάρχει κατηγορία στο αρχείο, την "μαντεύουμε" από το όνομα
        if pd.isna(cat):
            m_lower = m.lower()
            if 'uav' in m_lower or 'drone' in m_lower or 'shahed' in m_lower or 'lancet' in m_lower:
                matched_cat = 'UAV'
            else:
                matched_cat = 'Missile'
        else:
            matched_cat = 'UAV' if cat == 'UAV' else 'Missile'

        if pd.notna(matched_cost):
            costs.append(matched_cost)
        categories.append(matched_cat)

    avg_cost = np.nanmean(costs) if costs else np.nan

    if all(c == 'UAV' for c in categories):
        broad_cat = 'UAV Strike'
    elif all(c == 'Missile' for c in categories):
        broad_cat = 'Missile Strike'
    else:
        broad_cat = 'Mixed Strike'

    return pd.Series({'broad_category': broad_cat, 'avg_unit_cost': avg_cost})


df_daily[['broad_category', 'avg_unit_cost']] = df_daily['model'].apply(parse_combined_models)
df_daily['total_strike_cost'] = df_daily['launched'] * df_daily['avg_unit_cost']

# 4. Χρονική Ανάλυση & Ποσοστό Αναχαίτισης (Interception Rate)
df_daily['time_start'] = pd.to_datetime(df_daily['time_start'], format='mixed', dayfirst=True)
df_daily['year_month'] = df_daily['time_start'].dt.to_period('M')

# Εξασφαλίζουμε ότι οι στήλες launched/destroyed είναι αριθμητικές
df_daily['launched'] = pd.to_numeric(df_daily['launched'], errors='coerce').fillna(0)
df_daily['destroyed'] = pd.to_numeric(df_daily['destroyed'], errors='coerce').fillna(0)

monthly_stats = df_daily.groupby(['year_month', 'broad_category']).agg(
    total_launched=('launched', 'sum'),
    total_destroyed=('destroyed', 'sum'),
    total_cost=('total_strike_cost', 'sum')
).reset_index()

# Υπολογισμός % αναχαίτισης
monthly_stats['interception_rate'] = (monthly_stats['total_destroyed'] / monthly_stats['total_launched']) * 100
monthly_stats['interception_rate'] = monthly_stats['interception_rate'].fillna(0)

monthly_stats['year_month'] = monthly_stats['year_month'].dt.to_timestamp()
monthly_stats = monthly_stats[monthly_stats['broad_category'] != 'Unknown']


# 5. Συνάρτηση Δημιουργίας Γραφημάτων
def create_comprehensive_plots(df, language='EN'):
    plot_df = df.copy()

    if language == 'EL':
        titles = [
            '1. Συχνότητα Επιθέσεων: Μαζική Χρήση Φθηνών UAVs',
            '2. Οικονομικό Κόστος ανά Μήνα: Η Ασυμμετρία των Πυραύλων',
            '3. Δείκτης Αναχαίτισης: Πόσο αποτελεσματική είναι η Αεράμυνα;'
        ]
        y_labels = ['Αριθμός Εκτοξεύσεων (Κομμάτια)', 'Συνολικό Κόστος (USD)', 'Ποσοστό Αναχαίτισης (%)']
        x_label = 'Μήνας'
        legend_title = 'Κατηγορία Πλήγματος'
        category_map = {
            'Missile Strike': 'Πυραυλικό Πλήγμα',
            'UAV Strike': 'Πλήγμα UAV',
            'Mixed Strike': 'Μικτό Πλήγμα'
        }
        filename = 'ukraine_full_analysis_EL.png'
    else:
        titles = [
            '1. Attack Frequency: The Mass Use of Cheap UAVs',
            '2. Economic Cost per Month: The Missile Asymmetry',
            '3. Interception Rate: Air Defense Effectiveness'
        ]
        y_labels = ['Number of Launches', 'Total Cost (USD)', 'Interception Rate (%)']
        x_label = 'Month'
        legend_title = 'Strike Category'
        category_map = {
            'Missile Strike': 'Missile Strike',
            'UAV Strike': 'UAV Strike',
            'Mixed Strike': 'Mixed Strike'
        }
        filename = 'ukraine_full_analysis_EN.png'

    plot_df['broad_category'] = plot_df['broad_category'].map(category_map)

    sns.set_theme(style="whitegrid")
    # Αυξάνουμε το ύψος του figure για να χωρέσει 3 γραφήματα
    fig, axes = plt.subplots(3, 1, figsize=(14, 18))

    # --- Διάγραμμα 1: Συχνότητα ---
    sns.lineplot(data=plot_df, x='year_month', y='total_launched', hue='broad_category',
                 marker='o', linewidth=2.5, ax=axes[0])
    axes[0].set_title(titles[0], fontsize=15, fontweight='bold')
    axes[0].set_ylabel(y_labels[0], fontsize=12)
    axes[0].set_xlabel(x_label, fontsize=12)
    axes[0].legend(title=legend_title)

    # --- Διάγραμμα 2: Κόστος ---
    sns.lineplot(data=plot_df, x='year_month', y='total_cost', hue='broad_category',
                 marker='s', linewidth=2.5, ax=axes[1])
    axes[1].set_title(titles[1], fontsize=15, fontweight='bold')
    axes[1].set_ylabel(y_labels[1], fontsize=12)
    axes[1].set_xlabel(x_label, fontsize=12)
    axes[1].legend(title=legend_title)

    def format_currency(x, pos):
        if x >= 1e9:
            return f'${x * 1e-9:.1f}B'
        elif x >= 1e6:
            return f'${x * 1e-6:.1f}M'
        return f'${x:,.0f}'

    axes[1].yaxis.set_major_formatter(plt.FuncFormatter(format_currency))

    # --- Διάγραμμα 3: Δείκτης Αναχαίτισης ---
    sns.lineplot(data=plot_df, x='year_month', y='interception_rate', hue='broad_category',
                 marker='^', linewidth=2.5, ax=axes[2])
    axes[2].set_title(titles[2], fontsize=15, fontweight='bold')
    axes[2].set_ylabel(y_labels[2], fontsize=12)
    axes[2].set_xlabel(x_label, fontsize=12)
    axes[2].set_ylim(-5, 105)  # Το ποσοστό κυμαίνεται από 0 έως 100%
    axes[2].legend(title=legend_title)

    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    print(f"Αποθηκεύτηκε: {filename}")
    plt.close()


# 6. Εκτέλεση
print("\nΔημιουργία ολοκληρωμένων γραφημάτων...")
create_comprehensive_plots(monthly_stats, language='EL')
create_comprehensive_plots(monthly_stats, language='EN')
print("Η διαδικασία ολοκληρώθηκε!")