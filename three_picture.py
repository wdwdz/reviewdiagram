import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os

# ==========================================
# 1. Basic Configuration
# ==========================================
knowledge_order = ['Factual', 'Conceptual', 'Procedural', 'Metacognitive']
process_order = ['remembering', 'understanding', 'applying', 'analyzing', 'evaluating', 'creating']
icap_order = ['P', 'A', 'C', 'I'] 
icap_labels = {'P': 'Passive', 'A': 'Active', 'C': 'Constructive', 'I': 'Interactive'}

# ==========================================
# 2. Read and Clean Data
# ==========================================
file_name = 'Copy of Code Papers.csv'

if not os.path.exists(file_name):
    print(f"Error: File '{file_name}' not found")
    df = pd.DataFrame()
else:
    print(f"Reading: {file_name}")
    try:
        df = pd.read_csv(file_name)
    except UnicodeDecodeError:
        df = pd.read_csv(file_name, encoding='ISO-8859-1')
if not df.empty:
    df.columns = df.columns.str.strip()

def parse_rbt_column(col_name):
    if not col_name.startswith('RBT'): return None, None
    content = col_name[3:] 
    found_knowledge = next((k for k in knowledge_order if content.startswith(k)), None)
    if not found_knowledge: return None, None
    remainder = content[len(found_knowledge):]
    return (found_knowledge, remainder) if remainder in process_order else (None, None)

def is_cell_true(val):
    s = str(val).strip().upper()
    return s == 'TRUE' or s == '1' or val is True

plot_data = []
if not df.empty:
    for idx, row in df.iterrows():
        # Get unique paper identifier
        p_id = row.get('Paper Number', idx) 
        icap = row.get('ICAP framework', 'Unknown')
        
        for col in df.columns:
            k, p = parse_rbt_column(col)
            if k and p and is_cell_true(row[col]):
                plot_data.append({
                    'Paper_ID': p_id,
                    'ICAP': icap,
                    'Knowledge': k,
                    'Process': p
                })

df_plot = pd.DataFrame(plot_data)

if df_plot.empty:
    print("Error: No valid data extracted.")
    exit()

# ==========================================
# 3. Drawing Functions
# ==========================================
def calculate_radius(count, max_count, min_radius=0.15, max_radius=0.45):
    """Calculate circle radius based on count"""
    if max_count <= 1:
        return min_radius
    return min_radius + (count / max_count) * (max_radius - min_radius)

def draw_matrix_view(data, x_col, y_col, x_order, y_order, x_label, y_label, title, filename):
    """
    Draw circle chart with size proportional to count
    """
    agg = data.groupby([x_col, y_col])['Paper_ID'].nunique().reset_index(name='count')
    max_count = agg['count'].max() if not agg.empty else 1
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 6))
    
    nx = len(x_order)
    ny = len(y_order)
    
    ax.set_xlim(-0.5, nx - 0.5)
    ax.set_ylim(-0.5, ny - 0.5)
    ax.set_aspect('equal') 
    
    x_tick_labels = [icap_labels.get(x, x).title() for x in x_order]
    y_tick_labels = [icap_labels.get(y, y).title() for y in y_order]
    
    ax.set_xticks(range(nx))
    ax.set_xticklabels(x_tick_labels, rotation=30, ha='right', fontsize=11)
    
    ax.set_yticks(range(ny))
    ax.set_yticklabels(y_tick_labels, fontsize=11)
    
    ax.invert_yaxis()
    ax.grid(True, linestyle='--', color='gray', alpha=0.3, zorder=0)
    
    for y_idx, y_val in enumerate(y_order):
        for x_idx, x_val in enumerate(x_order):
            match = agg[(agg[x_col] == x_val) & (agg[y_col] == y_val)]
            count = match['count'].values[0] if not match.empty else 0
            
            if count > 0:
                radius = calculate_radius(count, max_count)
                circle = mpatches.Circle((x_idx, y_idx), radius=radius, 
                                       facecolor='white', edgecolor='black', linewidth=1.5, zorder=2)
                ax.add_patch(circle)
                ax.text(x_idx, y_idx, str(count), 
                        ha='center', va='center', 
                        fontsize=12, fontweight='bold', color='black', zorder=3)
    
    ax.set_xlabel(x_label, fontsize=12, fontweight='bold', labelpad=10)
    ax.set_ylabel(y_label, fontsize=12, fontweight='bold', labelpad=10)
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    print(f"Generated: {filename}")
    plt.close()

# ==========================================
# 4. Generate Three Views
# ==========================================

print("Generating deduplicated statistical charts...")

# 1. Top View (RBT Process vs Knowledge)
draw_matrix_view(
    df_plot, 
    x_col='Process', y_col='Knowledge', 
    x_order=process_order, y_order=knowledge_order,
    x_label='RBT Cognitive Processes', y_label='RBT Knowledge Dimensions',
    title='RBT Cognitive Processes vs RBT Knowledge',
    filename='View_1_Top_RBT_Matrix.png'
)

# 2. Front View (ICAP vs Process)
draw_matrix_view(
    df_plot, 
    x_col='Process', y_col='ICAP', 
    x_order=process_order, y_order=icap_order,
    x_label='RBT Cognitive Processes', y_label='ICAP Engagement Levels',
    title='ICAP vs RBT Cognitive Processes',
    filename='View_2_Front_ICAP_vs_Process.png'
)

# 3. Side View (ICAP vs Knowledge)
draw_matrix_view(
    df_plot, 
    x_col='Knowledge', y_col='ICAP', 
    x_order=knowledge_order, y_order=icap_order,
    x_label='RBT Knowledge Dimensions', y_label='ICAP Engagement Levels',
    title='ICAP vs RBT Knowledge',
    filename='View_3_Side_ICAP_vs_Knowledge.png'
)